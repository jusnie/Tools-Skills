"use client";
import { useEffect, useState } from "react";
import dynamic from "next/dynamic";

// The 3D lanyard pulls in three.js (~200 KB gzipped), so it is code-split and
// imported after hydration instead of shipping with the first paint.
const Lanyard3D = dynamic(() => import("./Lanyard3D"), { ssr: false });

// finish="holographic" turns on the component's foil shader: an iridescent
// grating that drifts across the whole face as the card moves, the way a
// laminated badge or a photo card catches the light.
export default function HeroCard() {
  const [narrow, setNarrow] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(max-width: 720px)");
    const sync = () => setNarrow(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  return (
    <Lanyard3D
      frontImage="/card/front.webp"
      backImage="/card/back.webp"
      cardColor="#f7f5ef"
      finish="holographic"
      metal="silver"
      orientation="portrait"
      anchor="center"
      strapLength={narrow ? 0.32 : 0.4}
      size={narrow ? 0.56 : 0.72}
    />
  );
}
