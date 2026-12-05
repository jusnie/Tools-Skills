"use client";
import dynamic from "next/dynamic";

// The 3D lanyard pulls in three.js (~200 KB gzipped), so it is code-split and
// imported after hydration instead of shipping with the first paint.
const Lanyard3D = dynamic(() => import("./Lanyard3D"), { ssr: false });

export default function HeroCard() {
  return (
    <Lanyard3D
      frontImage="/card/front.webp"
      backImage="/card/back.webp"
      cardColor="#f7f5ef"
      finish="matte"
      metal="silver"
      orientation="portrait"
      anchor="center"
      strapLength={0.45}
      size={0.6}
    />
  );
}
