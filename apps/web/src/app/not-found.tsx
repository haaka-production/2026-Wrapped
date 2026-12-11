import Link from "next/link";

export default function NotFound() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center px-6 text-center">
      <h1 className="text-3xl font-bold text-white">404 — Page Not Found</h1>
      <p className="mt-2 text-sm text-slate-400">
        The requested TechRap page does not exist.
      </p>
      <Link
        href="/"
        className="mt-6 rounded-xl bg-white/10 px-4 py-2 text-xs font-medium text-white hover:bg-white/15"
      >
        Back to Home
      </Link>
    </main>
  );
}
