"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { RotateCcw } from "lucide-react";

import { useSession } from "@/hooks/useSession";

const LINKS = [
  { href: "/", label: "Home" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/wrapped/2026", label: "Wrapped" },
  { href: "/platforms", label: "Platforms" },
];

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const { session, resetSession } = useSession();

  const isOnWrapped = pathname.startsWith("/wrapped");

  async function handleNavClick(
    event: React.MouseEvent<HTMLAnchorElement>,
    href: string,
  ) {
    if (isOnWrapped && href !== pathname) {
      event.preventDefault();
      await resetSession();
      router.push(href);
    }
  }

  async function handleReset() {
    await resetSession();
    router.push("/");
  }

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-[color:var(--line)] bg-ink-950">
      <div className="wrap flex h-[var(--nav)] items-center justify-between gap-4">
        <Link
          href="/"
          onClick={(e) => handleNavClick(e, "/")}
          className="flex shrink-0 items-center gap-3"
          aria-label="TechRap 2026 home"
        >
          <span
            aria-hidden
            className="grid h-7 w-7 place-items-center rounded-full bg-ember font-mono text-[14px] font-bold leading-none text-ink-950"
          >
            T
          </span>
          <span className="hidden whitespace-nowrap text-xl font-medium tracking-tight text-bone-50 min-[480px]:inline">
            TechRap
          </span>
        </Link>

        <nav aria-label="Primary" className="flex min-w-0 items-center gap-1 sm:gap-2">
          {LINKS.map((link) => {
            const active =
              link.href === "/"
                ? pathname === "/"
                : pathname.startsWith(link.href.split("/").slice(0, 2).join("/"));
            return (
              <Link
                key={link.href}
                href={link.href}
                onClick={(e) => handleNavClick(e, link.href)}
                aria-current={active ? "page" : undefined}
                className={`relative inline-flex h-11 items-center px-2 text-[15px] font-medium transition-colors duration-200 sm:px-3 ${
                  active ? "text-bone-50" : "text-bone-400 hover:text-bone-50"
                } ${link.href === "/" ? "hidden md:inline-flex" : ""}`}
              >
                {link.label}
                {active && (
                  <span aria-hidden className="absolute inset-x-2 bottom-1 h-0.5 bg-ember sm:inset-x-3" />
                )}
              </Link>
            );
          })}
          {session && (
            <button
              type="button"
              onClick={handleReset}
              title="Clear current anonymous session data"
              aria-label="Clear data"
              className="btn-ghost !px-3 text-[15px] sm:!px-4"
            >
              <RotateCcw className="h-4 w-4" aria-hidden />
              <span className="hidden sm:inline">Clear data</span>
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
