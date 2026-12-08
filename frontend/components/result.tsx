"use client";

import { useState } from "react";
import { LoaderCircle, Minus, Plus, Printer, QrCode, Sparkles } from "lucide-react";

type ResultProps = {
  imageUrl: string;
  imageAlt: string;
  printLabel: string;
  isPrinting: boolean;
  printMessage: string;
  isSharing: boolean;
  shareMessage: string;
  isRegenerating: boolean;
  onPrint: (copies: number) => void;
  onRegenerate: () => void;
  onShareQr: () => void;
};

export function Result({ imageUrl, imageAlt, printLabel, isPrinting, printMessage, isSharing, shareMessage, isRegenerating, onPrint, onRegenerate, onShareQr }: ResultProps) {
  const [ratio, setRatio] = useState(2 / 3);
  const [copies, setCopies] = useState(1);
  const busy = isPrinting || isSharing || isRegenerating;
  return <section className="kiosk-screen"><div className="result-layout">
    <div className="result-frame"><div className="glass result-photo" style={{ aspectRatio: ratio, width: `min(100cqw, calc(100cqh * ${ratio}))` }}><img src={imageUrl} onLoad={(event) => { const img = event.currentTarget; if (img.naturalHeight) setRatio(img.naturalWidth / img.naturalHeight); }} alt={imageAlt} /></div></div>
    <div className="result-panel">
      <div className="result-actions">
        <div className="result-print-row">
          <button className="action action-primary" disabled={busy} onClick={() => onPrint(copies)}>{isPrinting ? <LoaderCircle className="animate-spin" size={22} /> : <Printer size={22} />}{isPrinting ? "Печатаем..." : printLabel}</button>
          <div className="result-print-copies" role="group" aria-label="Количество копий">
            <button type="button" className="action" aria-label="Уменьшить количество копий" disabled={busy || copies <= 1} onClick={() => setCopies(copies - 1)}><Minus size={20} /></button>
            <output aria-label="Количество копий">{copies}</output>
            <button type="button" className="action" aria-label="Увеличить количество копий" disabled={busy || copies >= 99} onClick={() => setCopies(copies + 1)}><Plus size={20} /></button>
          </div>
        </div>
        <button className="action" disabled={busy} onClick={onRegenerate}>{isRegenerating ? <LoaderCircle className="animate-spin" size={20} /> : <Sparkles size={20} />}Ещё вариант</button>
        <button className="action" disabled={busy} onClick={onShareQr}>{isSharing ? <LoaderCircle className="animate-spin" size={20} /> : <QrCode size={20} />}Скачать по QR-коду</button>
      </div>
      {printMessage && <p className="glass result-message" role="status" aria-live="polite">{printMessage}</p>}
      {shareMessage && <p className="glass result-message" role="status" aria-live="polite">{shareMessage}</p>}
    </div>
  </div></section>;
}
