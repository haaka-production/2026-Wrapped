"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { StatePanel } from "@/components/ui/StatePanel";

export default function GenerateRedirectPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/");
  }, [router]);

  return <StatePanel busy eyebrow="One moment" title="Taking you to the generator…" />;
}
