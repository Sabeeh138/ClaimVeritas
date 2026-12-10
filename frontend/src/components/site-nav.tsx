"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { BrandMark } from "./brand";

const links = [
  ["Platform", "/#platform"],
  ["How it works", "/#workflow"],
  ["Evaluation", "/#evaluation"],
  ["Research", "/showcase"],
] as const;

export function SiteNav() {
  const path = usePathname();
  const menu = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const brand = useRef<HTMLAnchorElement>(null);
  const [open, setOpen] = useState(false);

  function close() {
    menu.current?.close();
  }

  useEffect(() => {
    if (!open) return;
    const oldOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const wide = window.matchMedia("(min-width: 900px)");
    const resize = () => { if (wide.matches) menu.current?.close(); };
    wide.addEventListener("change", resize);
    return () => {
      document.body.style.overflow = oldOverflow;
      wide.removeEventListener("change", resize);
    };
  }, [open]);

  return <header className="site-header">
    <div className="site-nav wrap">
      <Link href="/" ref={brand} className="wordmark"><BrandMark />ClaimVeritas</Link>
      <nav className="desktop-nav" aria-label="Main navigation">
        {links.map(([label, href]) => <Link key={href} href={href} aria-current={path === href ? "page" : undefined}>{label}</Link>)}
      </nav>
      <Link className="button button-white desktop-workspace" href="/workspace" aria-current={path === "/workspace" ? "page" : undefined}>Open workspace</Link>
      <button ref={trigger} className="menu-toggle" type="button" aria-expanded={open} aria-controls="mobile-navigation" onClick={() => {
        if (menu.current && !menu.current.open) { menu.current.showModal(); setOpen(true); }
      }}><span>Menu</span><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 9h14M5 15h14" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round"/></svg></button>
      <dialog ref={menu} id="mobile-navigation" className="mobile-navigation" aria-label="Main navigation" onClose={() => {
        setOpen(false);
        if (window.matchMedia("(min-width: 900px)").matches) brand.current?.focus();
        else trigger.current?.focus();
      }} onClick={event => { if (event.target === event.currentTarget) close(); }}>
        <div className="mobile-panel">
          <button type="button" onClick={close} className="mobile-close">Close <span aria-hidden="true">×</span></button>
          <nav aria-label="Mobile navigation">
            {links.map(([label, href]) => <Link key={href} href={href} onClick={close}>{label}</Link>)}
            <Link className="button button-white" href="/workspace" onClick={close}>Open workspace</Link>
          </nav>
        </div>
      </dialog>
    </div>
  </header>;
}
