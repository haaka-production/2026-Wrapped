import type { Metadata, Viewport } from "next";
import { Bricolage_Grotesque, Figtree, JetBrains_Mono } from "next/font/google";
import type { ReactNode } from "react";
import { Navbar } from "@/components/Navbar";
import { SessionProvider } from "@/hooks/useSession";
import "./globals.css";

const sans = Figtree({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
});

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});

const mono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "TechRap 2026: your year in code, as a story",
  description:
    "Enter a GitHub username and get a scrollable recap of your 2026 in code, with a poster to share. No sign-up. Public data only.",
};

export const viewport: Viewport = {
  themeColor: "#121212",
  colorScheme: "dark",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`dark ${sans.variable} ${display.variable} ${mono.variable}`}
    >
      <body className="min-h-svh bg-ink-950 font-sans text-bone-50 antialiased">
        <a className="skip-link" href="#top">
          Skip to content
        </a>
        <SessionProvider>
          <Navbar />
          <div id="top">{children}</div>
        </SessionProvider>
      </body>
    </html>
  );
}
