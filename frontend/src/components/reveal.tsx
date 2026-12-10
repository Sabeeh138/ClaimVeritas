"use client";

import { useEffect } from "react";

export function Reveal() {
  useEffect(() => {
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (motion.matches || !("IntersectionObserver" in window)) return;
    const animations = new Set<Animation>();
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        observer.unobserve(entry.target);
        const animation = entry.target.animate([
          { opacity: .3, transform: `translateY(${window.innerWidth < 768 ? 12 : 20}px)` },
          { opacity: 1, transform: "translateY(0)" },
        ], { duration: 670, easing: "cubic-bezier(.16,1,.3,1)" });
        animations.add(animation);
        animation.onfinish = () => { animations.delete(animation); };
      }
    }, { rootMargin: "0px 0px -10% 0px" });
    document.querySelectorAll("[data-reveal]").forEach(node => observer.observe(node));
    const cancel = () => { if (motion.matches) { observer.disconnect(); animations.forEach(animation => animation.cancel()); } };
    motion.addEventListener("change", cancel);
    return () => {
      observer.disconnect();
      animations.forEach(animation => animation.cancel());
      motion.removeEventListener("change", cancel);
    };
  }, []);
  return null;
}
