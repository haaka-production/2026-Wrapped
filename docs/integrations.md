# TechRap 2026 — Public Platform Integrations

All integrations are exposed through the centralized `FastMCP` server (`techrap.mcp.server`), enforce SSRF/host allow-lists, and never collect passwords, OAuth tokens, or private account data.

## Supported Public-Data Integrations

| Platform | Category | Historical Coverage | Status | Limitations |
| :--- | :--- | :--- | :--- | :--- |
| **GitHub** | `coding` | `event_level` (partial) | `partial` | Uses public REST (`/users/{u}`, `/repos`, `/events/public`). Public events cover ~90 days (max 300 events); full-year private contributions are unavailable without OAuth. |
| **Codeforces** | `competitive` | `event_level` | `working` | Public API (`user.info`, `user.rating`, `user.status`). Submissions fetch is capped at the latest 500 submissions per sync. |
| **LeetCode** | `competitive` | `mixed` | `working` | Problem solved counts (`total_solved`, `easy/medium/hard`) are **lifetime totals** (`lifetime_total`), not annual deltas. Annual activity uses `submissionCalendar` timestamps only. |
| **GeeksforGeeks** | `competitive` | `lifetime_only` | `partial` | No official public API. Profile linking records lifetime totals only and is marked `user-provided`. |
| **Dev.to** | `community` | `event_level` | `working` | Publicly published articles only; draft articles are excluded. |
| **Hugging Face** | `ai_ml` | `event_level` | `working` | Public models, Spaces, and datasets only. |
| **Stack Overflow** | `community` | `mixed` | `working` | Requires numeric Stack Overflow user ID. Reputation and badges are lifetime totals; answers are filtered by creation timestamp. |
| **npm** | `cloud` | `mixed` | `working` | Tracks public packages where the user is listed as maintainer. |
| **Kaggle** | `ai_ml` | `lifetime_only` | `partial` | Public profile linking only; private competition/notebook stats are not accessible. |

## Excluded Private-Only Integrations

- **Vercel**, **Render**, **GitLab**: Removed from automatic public integrations because account-specific deployment/event history requires private credentials or OAuth.
- **PyPI**: Not exposed as a working MCP tool because PyPI lacks a public user-to-packages index API.
