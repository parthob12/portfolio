"use strict";
// Content is static HTML. JavaScript enhances navigation, project browsing, and entrance effects.
document.documentElement.classList.add("js");
const menuButton = document.querySelector(".menu-toggle");
const nav = document.getElementById("main-nav");
menuButton.hidden = false;
function closeMenu() { nav.classList.remove("open"); menuButton.setAttribute("aria-expanded", "false"); }
menuButton.addEventListener("click", () => {
  const open = menuButton.getAttribute("aria-expanded") !== "true";
  menuButton.setAttribute("aria-expanded", String(open));
  nav.classList.toggle("open", open);
});
nav.querySelectorAll("a").forEach(link => link.addEventListener("click", closeMenu));
document.addEventListener("keydown", event => { if (event.key === "Escape" && nav.classList.contains("open")) { closeMenu(); menuButton.focus(); } });
document.addEventListener("click", event => { if (!event.target.closest(".site-header")) closeMenu(); });
window.matchMedia("(min-width: 741px)").addEventListener("change", event => { if (event.matches) closeMenu(); });
const filters = document.querySelector(".project-filters");
const cards = [...document.querySelectorAll(".project-card")];
const count = document.querySelector(".project-count");
filters.hidden = false;
filters.querySelectorAll("button").forEach(button => button.addEventListener("click", () => {
  const filter = button.dataset.filter;
  filters.querySelectorAll("button").forEach(item => {
    const selected = item === button;
    item.classList.toggle("active", selected);
    item.setAttribute("aria-pressed", String(selected));
  });
  cards.forEach(card => { card.hidden = filter !== "all" && card.dataset.category !== filter; });
  const visible = cards.filter(card => !card.hidden).length;
  count.textContent = filter === "all" ? "6 projects · pinned on GitHub" : `${visible} ${visible === 1 ? "project" : "projects"} · ${button.textContent.trim()}`;
}));
if ("IntersectionObserver" in window) {
  const links = [...nav.querySelectorAll("a")];
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      links.forEach(link => {
        if (link.hash === `#${entry.target.id}`) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
    });
  }, { rootMargin: "-15% 0px -50% 0px", threshold: 0 });
  links.forEach(link => { const section = document.querySelector(link.hash); if (section) observer.observe(section); });
}


// Keep snap positions below the sticky header, including after resizing or zooming.
function syncSectionOffset() {
  const header = document.querySelector(".site-header");
  if (!header) return;
  const height = Math.ceil(header.getBoundingClientRect().height);
  document.documentElement.style.setProperty("--section-nav-offset", `${height}px`);
}
syncSectionOffset();
window.addEventListener("resize", syncSectionOffset, { passive: true });
if ("ResizeObserver" in window) {
  const header = document.querySelector(".site-header");
  if (header) new ResizeObserver(syncSectionOffset).observe(header);
}

// Animate only when content is already in view. No CSS rule hides unrevealed content.
// If either API is unavailable, the static page remains fully visible.
function initEntranceAnimations() {
  const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (motionPreference.matches || !("IntersectionObserver" in window)) return;

  const activeAnimations = new Set();
  const observer = new IntersectionObserver(entries => {
    let delay = 0;
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      observer.unobserve(entry.target);
      if (motionPreference.matches || typeof entry.target.animate !== "function") return;

      const animation = entry.target.animate(
        [
          { opacity: 0, transform: "translateY(14px)" },
          { opacity: 1, transform: "translateY(0)" }
        ],
        {
          duration: 480,
          delay,
          easing: "cubic-bezier(0.2, 0.7, 0.2, 1)"
        }
      );
      delay = Math.min(delay + 60, 120);
      activeAnimations.add(animation);
      animation.onfinish = () => activeAnimations.delete(animation);
      animation.oncancel = () => activeAnimations.delete(animation);
    });
  }, { threshold: 0, rootMargin: "0px 0px -24px 0px" });

  document.querySelectorAll(
    ".hero-copy, .portrait, .section-heading, .experience-meta, " +
    ".work-block, .project-card, .about-copy, .toolkit-row, .contact-inner"
  ).forEach(element => observer.observe(element));

  motionPreference.addEventListener("change", event => {
    if (!event.matches) return;
    observer.disconnect();
    activeAnimations.forEach(animation => animation.cancel());
    activeAnimations.clear();
  });
}
initEntranceAnimations();
