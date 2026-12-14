import Link from "next/link";
import type { ReactNode } from "react";

/** Full-viewport centred state: loading, empty, error, not-found. */
export function StatePanel({
  eyebrow,
  title,
  body,
  action,
  tone = "neutral",
  busy = false,
}: {
  eyebrow: string;
  title: string;
  body?: string;
  action?: { href: string; label: string } | ReactNode;
  tone?: "neutral" | "error";
  busy?: boolean;
}) {
  return (
    <main
      className="relative flex min-h-svh flex-col items-center justify-center overflow-hidden px-6 text-center"
      role={tone === "error" ? "alert" : "status"}
      aria-busy={busy}
    >
      
      <div className="relative z-10 max-w-xl">
        <p className={`t-meta ${tone === "error" ? "!text-ember" : ""}`}>
          {busy && (
            <span
              aria-hidden
              className="mr-2 inline-block h-1.5 w-1.5 animate-pulse rounded-full bg-ember align-middle"
            />
          )}
          {eyebrow}
        </p>
        <h1 className="t-display mt-5 text-display-sm text-bone-50 sm:text-display-md">
          {title}
        </h1>
        {body && <p className="mx-auto mt-5 max-w-md text-[15px] leading-relaxed text-bone-400">{body}</p>}
        {action && (
          <div className="mt-8 flex justify-center">
            {typeof action === "object" && action !== null && "href" in action ? (
              <Link href={(action as { href: string }).href} className="btn-primary">
                {(action as { label: string }).label}
              </Link>
            ) : (
              (action as ReactNode)
            )}
          </div>
        )}
      </div>
    </main>
  );
}

/** Inline error banner used inside forms and toolbars. */
export function InlineNotice({
  tone,
  children,
}: {
  tone: "error" | "info";
  children: ReactNode;
}) {
  return (
    <p
      role={tone === "error" ? "alert" : "status"}
      className={`border-l-2 py-1 pl-4 text-[13px] leading-relaxed ${
        tone === "error"
          ? "border-ember text-ember-soft"
          : "border-frost text-frost"
      }`}
    >
      {children}
    </p>
  );
}
