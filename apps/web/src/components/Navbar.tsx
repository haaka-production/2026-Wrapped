"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { RotateCcw, Sparkles } from "lucide-react";

import { useSession } from "@/hooks/useSession";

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
    <header className="sticky top-0 z-40 border-b border-white/10 bg-background/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3.5">
        <Link
          href="/"
          onClick={(e) => handleNavClick(e, "/")}
          className="inline-flex items-center gap-2 text-sm font-bold tracking-tight text-white"
        >
          <Sparkles className="h-4 w-4 text-violet-400" />
          <span>TechRap 2026</span>
        </Link>

        <nav className="flex flex-wrap items-center gap-5 text-xs font-medium text-slate-300">
          <Link
            href="/"
            onClick={(e) => handleNavClick(e, "/")}
            className="transition hover:text-white"
          >
            Home
          </Link>
          <Link
            href="/generate"
            onClick={(e) => handleNavClick(e, "/generate")}
            className="transition hover:text-white"
          >
            Generate TechRap
          </Link>
          <Link href="/wrapped/2026" className="transition hover:text-white">
            Wrapped
          </Link>
          <Link
            href="/platforms"
            onClick={(e) => handleNavClick(e, "/platforms")}
            className="transition hover:text-white"
          >
            Supported Platforms
          </Link>
          {session && (
            <button
              type="button"
              onClick={handleReset}
              title="Clear current anonymous session data"
              className="inline-flex items-center gap-1 rounded-lg border border-white/10 px-2.5 py-1 text-[11px] text-slate-300 transition hover:bg-white/10 hover:text-white"
            >
              <RotateCcw className="h-3 w-3" />
              Clear Data
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
