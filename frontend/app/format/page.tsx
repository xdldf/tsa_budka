"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { HomeButton } from "@/components/home-button";
import { api } from "@/services/api";
import { useBoothStore } from "@/store/booth";
import type { PhotoFormat } from "@/types";

const formats: Array<{ id: PhotoFormat; title: string; subtitle: string }> = [
  { id: "square", title: "Квадрат", subtitle: "10 × 10 см · 1 фото" },
  { id: "portrait", title: "Классика", subtitle: "10 × 15 см · 1 фото" },
  { id: "double_strip", title: "Две фотополоски", subtitle: "10 × 15 см · 6 фото из одного кадра" },
];

function PaperPreview({ format, imageUrl }: { format: PhotoFormat; imageUrl: string }) {
  if (format === "double_strip") return <span className="format-paper format-paper-double_strip" aria-hidden="true">
    <span className="print-strips">{[0, 1].map((strip) => <span className="print-strip" key={strip}>
      {[0, 1, 2].map((photo) => <img src={imageUrl} alt="" key={photo} />)}
    </span>)}</span>
  </span>;
  return <span className={`format-paper format-paper-${format}`} aria-hidden="true"><img src={imageUrl} alt="" /></span>;
}

export default function FormatPage() {
  const router = useRouter();
  const { style, selectFormat } = useBoothStore();
  useEffect(() => { if (!style) router.replace("/styles"); }, [router, style]);
  if (!style) return null;
  const availableFormats = formats.filter((format) => format.id !== "double_strip" || style.supports_double_strip);
  const previewName = style.preview_image || style.style_reference_image;
  const previewUrl = previewName ? api.imageUrl(`/static/style-references/${previewName}`) : "/brand/pattern-primary.png";
  const choose = (format: PhotoFormat) => { selectFormat(format); router.push("/camera"); };
  return <main className="booth-shell diamond-shell"><HomeButton /><section className="kiosk-screen format-screen flex h-[100svh] flex-col justify-center">
    <header className="text-center"><p className="event-kicker">{style.name}</p><h1 className="m-0 text-4xl font-bold">Выберите формат фотографии</h1></header>
    <div className={`format-grid format-grid-${availableFormats.length} grid min-h-0 flex-1 gap-4 ${availableFormats.length === 2 ? "grid-cols-2" : "grid-cols-3"}`}>
      {availableFormats.map(({ id, title, subtitle }) => <button key={id} onClick={() => choose(id)} className="glass format-card">
        <PaperPreview format={id} imageUrl={previewUrl} />
        <strong>{title}</strong><span>{subtitle}</span>
      </button>)}
    </div>
    <div className="kiosk-actions format-actions"><button className="action" onClick={() => router.push("/styles")}>Назад к стилям</button></div>
  </section></main>;
}
