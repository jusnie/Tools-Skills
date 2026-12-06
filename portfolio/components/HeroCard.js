"use client";
import { useEffect, useState } from "react";
import dynamic from "next/dynamic";

// The 3D lanyard pulls in three.js (~200 KB gzipped), so it is code-split and
// imported after hydration instead of shipping with the first paint.
const Lanyard3D = dynamic(() => import("./Lanyard3D"), { ssr: false });

// finish="holographicSubtle" is the component's foil shader at 18% strength:
// the laminate catches a little colour as the card turns, without turning the
// card into a rainbow.
export default function HeroCard() {
  const [narrow, setNarrow] = useState(false);
  // The lanyard drops its card in on mount. While the liquid intro owns the
  // screen that would happen unseen, so the card waits for the intro to lift
  // (and falls back to mounting anyway if the intro never reports back).
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(max-width: 720px)");
    const sync = () => setNarrow(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    if (!document.querySelector("[data-liquid-intro]")) {
      setVisible(true);
      return;
    }
    const show = () => setVisible(true);
    window.addEventListener("liquid-intro:done", show);
    const fallback = setTimeout(show, 8000);
    return () => {
      window.removeEventListener("liquid-intro:done", show);
      clearTimeout(fallback);
    };
  }, []);

  if (!visible) return null;

  return (
    <Lanyard3D
      frontImage="/card/front.webp"
      backImage="/card/back.webp"
      cardColor="#f7f5ef"
      finish="holographicSubtle"
      metal="silver"
      orientation="portrait"
      anchor="center"
      strapLength={narrow ? 0.32 : 0.4}
      size={narrow ? 0.56 : 0.72}
    />
  );
}
