"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useBoothStore } from "@/store/booth";

export default function HomePage() {
  const router = useRouter();
  const selectMode = useBoothStore((state) => state.selectMode);
  useEffect(() => {
    selectMode("photo");
    router.replace("/styles");
  }, [router, selectMode]);
  return <main className="booth-shell diamond-shell"><section className="kiosk-screen flex h-[100svh] items-center justify-center"><h1>Выберите стиль</h1></section></main>;
}
