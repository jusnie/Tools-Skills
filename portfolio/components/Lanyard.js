"use client";
import { useEffect, useRef, useState } from "react";
import gsap from "gsap";

// A hanging ID card you can grab, pull and let bounce.
export default function Lanyard({ name, role, photo, email }) {
  const [flipped, setFlipped] = useState(false);
  // 0 = front, 1 = back. GSAP tweens this so the rig can react to the turn.
  const turn = useRef({ t: 0 });
  const drawNow = useRef(() => {});
  const metal = useRef(null);
  const stage = useRef(null);
  const card = useRef(null);
  const left = useRef(null);
  const right = useRef(null);
  const hook = useRef(null);

  useEffect(() => {
    const el = stage.current;
    const badge = card.current;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const STIFFNESS = 90;             // higher = snaps back faster
    const DAMPING = calm ? 19 : 5;    // lower = bounces longer

    let width = 0, height = 0, rest = 0, half = 0;
    let x = 0, y = 0, vx = 0, vy = 0, angle = 0, spin = 0;
    let grab = null, frame = 0, last = 0, lastScroll = window.scrollY;

    const draw = () => {
      const ax = width / 2;
      // The strap ends at the metal hook, just above the card.
      const ex = x + Math.sin(angle) * 86;
      const ey = y - Math.cos(angle) * 86;
      const slack = Math.max(rest - 86 - ey, 0);
      [[left, -1], [right, 1]].forEach(([ref, side]) => {
        const sx = ax + side * 56;
        // Each strap curves in so it enters the fabric tab in line with the clip.
        const tx = ex + Math.cos(angle) * side * 6;
        const ty = ey + Math.sin(angle) * side * 6;
        const bend = Math.min(40, Math.max(ey, 0) * 0.45);
        ref.current.setAttribute("d", `M ${sx} -20 C ${(sx + tx) / 2 + side * (4 + slack * 0.6)} ${ty / 3 + slack * 0.5} ${tx + Math.sin(angle) * bend} ${ty - Math.cos(angle) * bend} ${tx} ${ty}`);
      });
      const deg = (angle * 180) / Math.PI;
      // As the card turns, its hardware turns with it: the clip narrows and the
      // specular band crosses the metal instead of sitting still.
      const squash = 1 - 0.72 * Math.sin(Math.PI * turn.current.t);
      hook.current.setAttribute("transform", `translate(${x} ${y}) rotate(${deg}) scale(${squash} 1)`);
      if (metal.current) {
        const sweep = Math.sin(angle) * 7 + turn.current.t * 46;
        metal.current.setAttribute("gradientTransform", `translate(${sweep} 0)`);
      }
      badge.style.transform = `translate3d(${x - half}px, ${y}px, 0) rotate(${deg}deg)`;
    };

    const step = (dt) => {
      if (grab) {
        const ease = 1 - Math.exp(-22 * dt);
        const dx = (grab.x - x) * ease;
        const dy = (grab.y - y) * ease;
        vx += (dx / dt - vx) * 0.2;
        vy += (dy / dt - vy) * 0.2;
        x += dx;
        y += dy;
      } else {
        vx += (STIFFNESS * 0.45 * (width / 2 - x) - DAMPING * 0.6 * vx) * dt;
        vy += (STIFFNESS * (rest - y) - DAMPING * vy) * dt;
        x += vx * dt;
        y += vy * dt;
      }
      // The card tilts to follow the strap and overshoots a little.
      const target = -Math.atan2(x - width / 2, Math.max(y, 80)) * 0.8 - vx * 0.00025;
      spin += (60 * (target - angle) - (calm ? 15 : 3.5) * spin) * dt;
      angle += spin * dt;
    };

    const tick = (now) => {
      let time = Math.min((now - last) / 1000, 0.05);
      last = now;
      while (time > 0) {
        step(Math.min(time, 1 / 120));
        time -= 1 / 120;
      }
      draw();
      const moving = grab || Math.abs(vx) + Math.abs(vy) > 2 || Math.abs(y - rest) > 0.5 ||
        Math.abs(x - width / 2) > 0.5 || Math.abs(spin) > 0.01;
      frame = moving ? requestAnimationFrame(tick) : 0;
    };
    const wake = () => {
      if (!frame) {
        last = performance.now();
        frame = requestAnimationFrame(tick);
      }
    };
    drawNow.current = () => {
      draw();
      wake();
    };

    const resize = () => {
      if (el.clientWidth === width && el.clientHeight === height) return;
      half = badge.offsetWidth / 2;
      width = el.clientWidth;
      height = el.clientHeight;
      rest = Math.max(130, Math.min(186, height - badge.offsetHeight - 30));
      x = width / 2;
      y = rest;
      draw();
      wake();
    };

    const point = (e) => {
      const r = el.getBoundingClientRect();
      return [e.clientX - r.left, e.clientY - r.top];
    };
    // A tap is a pointer press that stays still; two taps in a row turn the card
    // over. Doing it here rather than on dblclick keeps touch and mouse the same.
    // -Infinity, not 0: the first tap must never look like the second one.
    let tap = { t: -Infinity, x: 0, y: 0 };
    let downAt = 0;
    let downX = 0;
    let downY = 0;
    let moved = 0;

    const down = (e) => {
      if (e.button !== 0) return;
      const [px, py] = point(e);
      downAt = performance.now();
      downX = px;
      downY = py;
      moved = 0;
      grab = { dx: x - px, dy: y - py, x, y };
      vx = vy = 0;
      badge.setPointerCapture(e.pointerId);
      badge.classList.add("grabbing");
      wake();
    };
    const move = (e) => {
      if (!grab) return;
      const [px, py] = point(e);
      moved = Math.max(moved, Math.hypot(px - downX, py - downY));
      grab.x = Math.min(Math.max(px + grab.dx, 40), width - 40);
      grab.y = Math.min(Math.max(py + grab.dy, 60), height - 80);
    };
    const up = (e) => {
      if (!grab) return;
      if (e.type === "pointerup" && performance.now() - downAt < 260 && moved < 8) {
        const [px, py] = point(e);
        const now = performance.now();
        if (now - tap.t < 340 && Math.hypot(px - tap.x, py - tap.y) < 40) {
          setFlipped((v) => !v);
          tap = { t: -Infinity, x: 0, y: 0 };
        } else {
          tap = { t: now, x: px, y: py };
        }
      }
      vx = Math.max(-1500, Math.min(vx, 1500));
      vy = Math.max(-1500, Math.min(vy, 1500));
      grab = null;
      badge.classList.remove("grabbing");
      wake();
    };
    const scroll = () => {
      const delta = window.scrollY - lastScroll;
      lastScroll = window.scrollY;
      if (calm || grab || window.scrollY > height) return;
      vx += Math.max(-60, Math.min(delta, 60)) * 2;
      vy += Math.max(-60, Math.min(delta, 60));
      wake();
    };

    resize();
    if (!calm) {
      x += 120; // small swing when the page opens
      wake();
    }
    badge.addEventListener("pointerdown", down);
    badge.addEventListener("pointermove", move);
    badge.addEventListener("pointerup", up);
    badge.addEventListener("pointercancel", up);
    badge.addEventListener("lostpointercapture", up);
    window.addEventListener("resize", resize);
    window.addEventListener("scroll", scroll, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      badge.removeEventListener("pointerdown", down);
      badge.removeEventListener("pointermove", move);
      badge.removeEventListener("pointerup", up);
      badge.removeEventListener("pointercancel", up);
      badge.removeEventListener("lostpointercapture", up);
      window.removeEventListener("resize", resize);
      window.removeEventListener("scroll", scroll);
    };
  }, []);

  // The card's side can also be driven from outside (the hero scroll sequence).
  useEffect(() => {
    const onSide = (e) => setFlipped(e.detail === "back");
    window.addEventListener("badge:side", onSide);
    return () => window.removeEventListener("badge:side", onSide);
  }, []);

  useEffect(() => {
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const tween = gsap.to(turn.current, {
      t: flipped ? 1 : 0,
      duration: calm ? 0 : 0.52,
      ease: "power2.inOut",
      onUpdate: () => drawNow.current(),
      overwrite: true,
    });
    return () => tween.kill();
  }, [flipped]);

  const strap = (ref, id) => (
    <>
      <defs>
        <path id={id} ref={ref} />
      </defs>
      <use href={`#${id}`} className="strap-edge" />
      <use href={`#${id}`} className="strap-fabric" />
      <use href={`#${id}`} className="strap-stitch" />
      <use href={`#${id}`} className="strap-center" />
      <text className="strap-print" dy="4">
        <textPath href={`#${id}`} startOffset="12">{"YASUDA.DEV  •  ".repeat(3)}</textPath>
      </text>
    </>
  );

  return (
    <div className="stage" ref={stage}>
      <div
        className="id-card"
        ref={card}
        role="button"
        tabIndex={0}
        aria-pressed={flipped}
        aria-label={
          flipped ? "ID card, back showing. Double-click or press Enter to turn it over" : "ID card, front showing. Double-click or press Enter to turn it over"
        }
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            setFlipped((v) => !v);
          }
        }}
      >
        <div className="id-card__lean">
        <div className="id-card__tilt">
        <div className={`id-card__flip${flipped ? " is-flipped" : ""}`}>
          <div className="face face--front" aria-hidden={flipped}>
            <div className="slot" />
            <span className="id-label">YASUDA.DEV</span>
            <div className="photo">
              {photo ? (
                <img src={photo} alt={name} draggable="false" />
              ) : (
                <>
                  <svg viewBox="0 0 100 100" aria-hidden="true">
                    <circle cx="50" cy="38" r="19" />
                    <path d="M14 100C14 75 30 63 50 63S86 75 86 100Z" />
                  </svg>
                  <span>Your photo here</span>
                </>
              )}
            </div>
            <strong>{name}</strong>
            <small>{role}</small>
            <div className="id-meta">
              <span>ID No. 0001</span>
              <span>{new Date().getFullYear()}</span>
            </div>
            <div className="barcode" />
          </div>

          <div className="face face--back" aria-hidden={!flipped}>
            <div className="magstripe" />
            <div className="back-body">
              <p className="back-label">If found, return to</p>
              <p className="back-mail">{email}</p>
            </div>
            <div className="back-rows">
              <span>Holder</span>
              <span>{name}</span>
              <span>Role</span>
              <span>{role}</span>
              <span>Issued</span>
              <span>{new Date().getFullYear()}</span>
            </div>
            <div className="barcode" />
            <p className="back-serial">0001 · YASUDA.DEV</p>
          </div>
        </div>
        </div>
        </div>

      </div>

      <svg className="rig" aria-hidden="true">
        <defs>
          {/* Polished silver: sharp light and dark bands, like a real reflection. */}
          <linearGradient id="metal" ref={metal} gradientUnits="userSpaceOnUse" x1="-21" x2="21" y1="0" y2="0">
            <stop offset="0" stopColor="#4a4d55" />
            <stop offset=".18" stopColor="#c9ccd3" />
            <stop offset=".32" stopColor="#ffffff" />
            <stop offset=".46" stopColor="#8b8f99" />
            <stop offset=".6" stopColor="#5f636c" />
            <stop offset=".76" stopColor="#eef0f4" />
            <stop offset=".9" stopColor="#9a9ea7" />
            <stop offset="1" stopColor="#43464d" />
          </linearGradient>
          <clipPath id="into-slot">
            <rect x="-30" y="-90" width="60" height="111.8" />
          </clipPath>
        </defs>
        {strap(left, "strap-left")}
        {strap(right, "strap-right")}
        <g ref={hook}>
        <g transform="translate(0 27) scale(1.25) translate(0 -21)">
        <g clipPath="url(#into-slot)">
          {/* sewn fabric tab: both straps join here and go into the crimp */}
          <path d="M-18 -77H18L17 -48H-17Z" fill="#c8102e" stroke="#6e0710" strokeWidth="1.6" strokeLinejoin="round" />
          <path d="M-13 -72H13V-58H-13ZM-13 -72L13 -58M13 -72L-13 -58" fill="none" stroke="#ff9aa2" strokeWidth="1" strokeDasharray="2.5 1.8" />
          <rect x="-17" y="-57" width="34" height="3" fill="#000" opacity=".3" />
          {/* crimp that clamps the tab */}
          <rect x="-20" y="-54" width="40" height="19" rx="3" fill="url(#metal)" stroke="#34363c" strokeWidth=".8" />
          <path d="M-19 -49H19M-19 -40H19" stroke="#4a4d55" strokeWidth="1" />
          <path d="M-19 -47.8H19M-19 -38.8H19" stroke="#fff" strokeWidth=".8" opacity=".8" />
          <circle cx="-13" cy="-44.5" r="1.8" fill="#5f636c" stroke="#fff" strokeWidth=".6" />
          <circle cx="13" cy="-44.5" r="1.8" fill="#5f636c" stroke="#fff" strokeWidth=".6" />
          {/* split ring */}
          <circle cy="-27" r="9.5" fill="none" stroke="#34363c" strokeWidth="5" />
          <circle cy="-27" r="9.5" fill="none" stroke="url(#metal)" strokeWidth="3.8" />
          <path d="M-8.5 -30A9 9 0 0 1 2 -36" fill="none" stroke="#fff" strokeWidth="1.2" strokeLinecap="round" />
          {/* swivel */}
          <rect x="-4" y="-19" width="8" height="5" fill="url(#metal)" stroke="#34363c" strokeWidth=".6" />
          <rect x="-9" y="-15" width="18" height="7" rx="3.5" fill="url(#metal)" stroke="#34363c" strokeWidth=".8" />
          {/* lobster clasp */}
          <path d="M-5 -8C-10 2-10 16-4 21C2 27 11 22 9 13L7 8" fill="none" stroke="#34363c" strokeWidth="6.4" strokeLinecap="round" />
          <path d="M-5 -8C-10 2-10 16-4 21C2 27 11 22 9 13L7 8" fill="none" stroke="url(#metal)" strokeWidth="5" strokeLinecap="round" />
          <path d="M5 -8L7 8" stroke="#34363c" strokeWidth="3.6" strokeLinecap="round" />
          <path d="M5 -8L7 8" stroke="url(#metal)" strokeWidth="2.4" strokeLinecap="round" />
          <rect x="5" y="-5" width="7" height="4" rx="2" fill="url(#metal)" stroke="#34363c" strokeWidth=".6" />
          <path d="M-7 -1C-8.5 8-8 14-4.5 18.5" fill="none" stroke="#fff" strokeWidth="1" strokeLinecap="round" />
        </g>
        </g>
        </g>
      </svg>
    </div>
  );
}
