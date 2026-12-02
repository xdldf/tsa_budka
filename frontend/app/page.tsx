"use client";

import { Camera, Sticker } from "lucide-react";
import { useRouter } from "next/navigation";
import { useBoothStore } from "@/store/booth";

export default function HomePage() {
  const router = useRouter();
  const selectMode = useBoothStore((state) => state.selectMode);
  const choosePhoto = () => { selectMode("photo"); router.push("/styles"); };
  const chooseStickerpack = () => { selectMode("stickerpack"); router.push("/camera"); };
  return <main className="booth-shell diamond-shell"><section className="kiosk-screen home-choice-screen flex h-[100svh] flex-col">
    <header className="text-center"><p className="event-kicker">Цифровой Алмаз · Якутск 2026</p><h1>Что создадим?</h1></header>
    <div className="home-choice-grid grid min-h-0 flex-1 grid-cols-2 gap-6 portrait:grid-cols-1 portrait:grid-rows-2 portrait:px-8 portrait:pb-8">
      <button className="glass mode-card-content flex flex-col items-center justify-center" onClick={choosePhoto}><Camera /><span>Сгенерировать фото</span><span>Выберите стиль и формат фотографии</span></button>
      <button className="glass mode-card-content flex flex-col items-center justify-center" onClick={chooseStickerpack}><Sticker /><span>Сделать индивидуальный стикерпак</span><span>Ваш портрет на фирменном листе A5</span></button>
    </div>
  </section></main>;
}
