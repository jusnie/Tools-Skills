"use client";
import { useEffect } from "react";

// Drives all scroll motion by setting CSS variables and classes.
export default function ScrollEffects() {
  useEffect(() => {
    const button = document.querySelector(".to-top");
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const toTop = () => window.scrollTo({ top: 0, behavior: calm ? "auto" : "smooth" });
    const showTop = () => button?.classList.toggle("show", window.scrollY > 500);
    button?.addEventListener("click", toTop);
    window.addEventListener("scroll", showTop, { passive: true });
    showTop();
    const cleanTop = () => {
      button?.removeEventListener("click", toTop);
      window.removeEventListener("scroll", showTop);
    };

    if (calm) return cleanTop;
    const root = document.documentElement;
    root.classList.add("motion");

    const observer = new IntersectionObserver(
      (entries) =>
        entries.forEach((e) => e.target.classList.toggle("visible", e.isIntersecting)),
      { threshold: 0.15 }
    );
    document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

    const track = document.querySelector(".track");
    const section = document.querySelector(".horizontal");
    let frame = 0;

    const update = () => {
      frame = 0;
      const y = window.scrollY;
      const max = root.scrollHeight - window.innerHeight;
      root.style.setProperty("--y", y);
      root.style.setProperty("--progress", max > 0 ? y / max : 0);

      // The journey line draws itself as you scroll.
      const line = document.querySelector(".timeline");
      if (line) {
        const r = line.getBoundingClientRect();
        const fill = (window.innerHeight * 0.75 - r.top) / r.height;
        line.style.setProperty("--fill", Math.min(Math.max(fill, 0), 1));
      }

      // Projects slide sideways while you scroll down.
      if (track && section) {
        const rect = section.getBoundingClientRect();
        const distance = rect.height - window.innerHeight;
        const p = Math.min(Math.max(-rect.top / distance, 0), 1);
        const travel = Math.max(track.scrollWidth - window.innerWidth, 0);
        track.style.transform = `translate3d(${-p * travel}px, 0, 0)`;
      }
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };

    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      cleanTop();
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      cancelAnimationFrame(frame);
      observer.disconnect();
      root.classList.remove("motion");
    };
  }, []);

  return <div className="progress" aria-hidden="true" />;
}
