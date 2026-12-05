"use client";
import { useState } from "react";

const Check = () => (
  <svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M20 6 9 17l-5-5" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export default function CopyEmail({ email }) {
  const [status, setStatus] = useState("Copy email");
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(email);
      setStatus("Copied");
    } catch {
      setStatus("Select the address above");
    }
    setTimeout(() => setStatus("Copy email"), 2000);
  };
  return (
    <button type="button" className="copy" onClick={copy} aria-live="polite">
      {status === "Copied" && <Check />}
      {status}
    </button>
  );
}
