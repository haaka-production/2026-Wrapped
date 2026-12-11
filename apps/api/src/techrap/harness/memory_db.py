"""In-memory async MongoDB-compatible store for the local test harness."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError


@dataclass
class InsertResult:
    """Mimics PyMongo InsertOneResult."""

    inserted_id: Any


@dataclass
class DeleteResult:
    """Mimics PyMongo DeleteResult."""

    deleted_count: int


class InMemoryCollection:
    """Async in-memory MongoDB collection supporting TechRap repository queries."""

    def __init__(self, unique_fields: tuple[str, ...] = ()) -> None:
        self.docs: list[dict[str, Any]] = []
        self._unique_fields = unique_fields

    def _matches(self, doc: dict[str, Any], query: dict[str, Any]) -> bool:
        for key, value in query.items():
            if key == "$or":
                if not any(self._matches(doc, sub) for sub in value):
                    return False
                continue
            doc_val = doc.get(key)
            if isinstance(value, dict) and "$gt" in value:
                if not isinstance(doc_val, datetime) or not (doc_val > value["$gt"]):
                    return False
            elif doc_val != value:
                return False
        return True

    async def create_index(self, *_args: Any, **_kwargs: Any) -> str:
        """No-op index creation for in-memory harness."""
        return "ok"

    async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
        """Return first matching document or None."""
        for doc in self.docs:
            if self._matches(doc, query):
                return dict(doc)
        return None

    def find(self, query: dict[str, Any]) -> Any:
        """Return an async cursor over matching documents."""
        matched = [dict(d) for d in self.docs if self._matches(d, query)]

        class _Cursor:
            def __init__(self, items: list[dict[str, Any]]) -> None:
                self._items = items
                self._idx = 0

            def __aiter__(self) -> "_Cursor":
                return self

            async def __anext__(self) -> dict[str, Any]:
                if self._idx >= len(self._items):
                    raise StopAsyncIteration
                item = self._items[self._idx]
                self._idx += 1
                return item

        return _Cursor(matched)

    async def insert_one(self, payload: dict[str, Any]) -> InsertResult:
        """Insert a document while enforcing configured unique fields."""
        doc = dict(payload)
        doc.setdefault("_id", ObjectId())
        for field in self._unique_fields:
            val = doc.get(field)
            if val is not None and any(d.get(field) == val for d in self.docs):
                raise DuplicateKeyError(f"Duplicate key on {field}")
        self.docs.append(doc)
        return InsertResult(inserted_id=doc["_id"])

    async def find_one_and_update(
        self,
        query: dict[str, Any],
        update: dict[str, Any],
        return_document: bool = False,  # noqa: ARG002
    ) -> dict[str, Any] | None:
        """Update first matching document and return it."""
        for idx, doc in enumerate(self.docs):
            if self._matches(doc, query):
                updates = update.get("$set", {})
                for field in self._unique_fields:
                    if field in updates and updates[field] is not None:
                        if any(
                            i != idx and d.get(field) == updates[field]
                            for i, d in enumerate(self.docs)
                        ):
                            raise DuplicateKeyError(f"Duplicate key on {field}")
                doc.update(updates)
                return dict(doc)
        return None

    async def update_one(self, query: dict[str, Any], update: dict[str, Any]) -> None:
        """Update first matching document."""
        for doc in self.docs:
            if self._matches(doc, query):
                doc.update(update.get("$set", {}))
                return

    async def delete_one(self, query: dict[str, Any]) -> DeleteResult:
        """Delete first matching document."""
        for idx, doc in enumerate(self.docs):
            if self._matches(doc, query):
                self.docs.pop(idx)
                return DeleteResult(deleted_count=1)
        return DeleteResult(deleted_count=0)

    async def delete_many(self, query: dict[str, Any]) -> DeleteResult:
        """Delete all matching documents."""
        before = len(self.docs)
        self.docs = [d for d in self.docs if not self._matches(d, query)]
        return DeleteResult(deleted_count=before - len(self.docs))


class InMemoryDatabase:
    """In-memory database mimicking PyMongo AsyncDatabase."""

    def __init__(self) -> None:
        self._collections: dict[str, InMemoryCollection] = {
            "users": InMemoryCollection(unique_fields=("google_id", "username")),
            "sessions": InMemoryCollection(
                unique_fields=("session_hash", "refresh_hash")
            ),
            "oauth_states": InMemoryCollection(unique_fields=("state",)),
        }

    def __getitem__(self, name: str) -> InMemoryCollection:
        if name not in self._collections:
            self._collections[name] = InMemoryCollection()
        return self._collections[name]
