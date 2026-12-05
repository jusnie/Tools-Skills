"use client";
import { useState } from "react";

export default function CopyEmail({ email }) {
  const [status, setStatus] = useState("Copy email");
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(email);
      setStatus("Copied ✓");
    } catch {
      setStatus("Couldn't copy, select it above");
    }
    setTimeout(() => setStatus("Copy email"), 2000);
  };
  return (
    <button type="button" className="copy" onClick={copy} aria-live="polite">
      {status}
    </button>
  );
}
