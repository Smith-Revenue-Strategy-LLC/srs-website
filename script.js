const siteHeader = document.querySelector(".site-header");
const brand = document.querySelector(".brand");
const navToggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".site-nav");
const rodneyProfileImageUrl = "/assets/images/team/rodney-smith-720.jpg";
const rodneyLinkedInUrl = "https://www.linkedin.com/in/rodney-smith-profile";
let headerScrollTicking = false;

function linkedInIconMarkup(className) {
  return `
    <a
      class="linkedin-link ${className}"
      href="${rodneyLinkedInUrl}"
      target="_blank"
      rel="noopener noreferrer"
      aria-label="View Rodney Smith on LinkedIn"
      title="View Rodney Smith on LinkedIn"
    >
      in
    </a>
  `;
}

function createHeaderPersona() {
  if (!siteHeader || !brand || document.querySelector("[data-header-persona]")) return;

  const persona = document.createElement("div");
  persona.className = "header-persona";
  persona.dataset.headerPersona = "";
  persona.innerHTML = `
    <img
      class="profile-photo-mini header-profile-photo"
      src="${rodneyProfileImageUrl}"
      alt="Rodney Smith"
      width="80"
      height="80"
    >
    ${linkedInIconMarkup("header-linkedin")}
  `;
  // POSITION, ruled by Rodney 2026-08-31: the chip moves off the brand lockup and
  // over to the About / Events / FAQ end of the bar. It goes AFTER the .nav-links
  // list, so it lands immediately right of FAQ and left of the .nav-spacer that
  // pushes Book a Call to the far edge.
  //
  // NEVER PUT IT BACK INSIDE .brand, AND NEVER ANCHOR IT TO .brand-words.
  // 2026-08-19: the flat top nav moved .brand-words INSIDE the <a class="brand">
  // lockup (it used to be a sibling). Anchoring to .brand-words therefore
  // injected this chip - which contains its own <a> to LinkedIn - inside the
  // brand anchor, producing a nested <a> in <a>. Because the chip is built with
  // DOM methods rather than parsed from markup, the parser rule that would
  // normally split nested anchors never runs, so the invalid structure survives
  // into the live DOM: one click fires the LinkedIn link AND bubbles to the
  // brand link, and the browser can navigate home instead of to LinkedIn.
  // .nav-links is a <ul>, not an anchor, so "afterend" on it is structurally safe
  // in a way "inside .brand" never was. That is why the list is the anchor point.
  const navLinks = document.querySelector(".nav-links");
  if (navLinks) {
    navLinks.insertAdjacentElement("afterend", persona);
  } else {
    // Fallback only. Still the anchor, never .brand-words, for the reason above.
    brand.insertAdjacentElement("afterend", persona);
  }
}

// The header never hides. Past the fold it compacts and the SRS lockup
// cross-fades to the S-mark, so Book a Call stays reachable the whole page.
// The two thresholds are deliberately apart: a single one flickers when a
// scroll settles right on the boundary.
const HEADER_COMPACT_ENTER = 88;
const HEADER_COMPACT_EXIT = 56;

function updateSiteHeaderCompact() {
  if (!siteHeader) return;

  const currentScrollY = Math.max(window.scrollY, 0);
  const isCompact = siteHeader.classList.contains("is-compact");

  if (!isCompact && currentScrollY > HEADER_COMPACT_ENTER) {
    siteHeader.classList.add("is-compact");
  } else if (isCompact && currentScrollY < HEADER_COMPACT_EXIT) {
    siteHeader.classList.remove("is-compact");
  }
}

function requestSiteHeaderUpdate() {
  if (headerScrollTicking) return;

  headerScrollTicking = true;
  window.requestAnimationFrame(() => {
    updateSiteHeaderCompact();
    headerScrollTicking = false;
  });
}

function closeNav() {
  if (!nav || !navToggle) return;
  nav.classList.remove("is-open");
  document.body.classList.remove("nav-menu-open");
  navToggle.setAttribute("aria-expanded", "false");
}

if (navToggle && nav) {
  navToggle.addEventListener("click", () => {
    const isOpen = nav.classList.toggle("is-open");
    document.body.classList.toggle("nav-menu-open", isOpen);
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  nav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      closeNav();
    });
  });
}

document.addEventListener("click", (event) => {
  if (nav && navToggle && !nav.contains(event.target) && !navToggle.contains(event.target)) {
    closeNav();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeNav();
});

// Products menu. CSS opens it on hover and keyboard focus; this adds click and tap,
// keeps aria-expanded honest, and lets Escape close it.
document.querySelectorAll(".nav-drop").forEach((drop) => {
  const trigger = drop.querySelector(".nav-drop-trigger");
  const set = (open) => {
    drop.classList.toggle("is-open", open);
    trigger.setAttribute("aria-expanded", String(open));
  };
  const reset = () => {
    drop.classList.remove("is-closed");
    set(false);
  };
  drop.addEventListener("pointerenter", (event) => {
    if (event.pointerType === "mouse") set(true);
  });
  drop.addEventListener("pointerleave", (event) => {
    if (event.pointerType === "mouse") reset();
  });
  drop.addEventListener("focusin", (event) => {
    if (event.target.matches(":focus-visible")) set(true);
  });
  drop.addEventListener("focusout", (event) => {
    if (!drop.contains(event.relatedTarget)) reset();
  });
  trigger.addEventListener("pointerdown", (event) => {
    // Decide before focus lands, or the first tap would open and shut it.
    trigger.dataset.wasOpen = String(event.pointerType !== "mouse" && drop.classList.contains("is-open"));
  });
  trigger.addEventListener("click", () => {
    const close = trigger.dataset.wasOpen === "true";
    trigger.dataset.wasOpen = "false";
    drop.classList.toggle("is-closed", close);
    set(!close);
  });
  document.addEventListener("click", (event) => {
    if (!drop.contains(event.target)) reset();
  });
  drop.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    trigger.focus();
    drop.classList.add("is-closed");
    set(false);
  });
});

window.addEventListener("scroll", requestSiteHeaderUpdate, { passive: true });

// Deep links and restored scroll positions land mid-page, so settle the
// state once at load rather than waiting for the first scroll event.
updateSiteHeaderCompact();

createHeaderPersona();

// Scroll-linked tray swap: scrolling past the open Board of Advisors closes it and
// opens Trusted Partners (and reverses on the way back up). No-op on every page that
// lacks both trays or in browsers without IntersectionObserver.
//
// DESKTOP ONLY. On touch/small screens the swap collapses ~700px above the reader and
// the scroll compensation fights momentum scrolling, which feels janky. There, both
// trays stay plain tap-to-open accordions (no auto-scroll, no jump).
(function setupTraySwap() {
  if (!("IntersectionObserver" in window)) return;
  if (
    !window.matchMedia ||
    !window.matchMedia("(min-width: 768px) and (pointer: fine)").matches
  ) {
    return;
  }
  const advisors = document.getElementById("advisors-tray");
  const partners = document.getElementById("partners-tray");
  if (!advisors || !partners) return;
  const partnersSummary = partners.querySelector("summary");
  if (!partnersSummary) return;

  let partnersActive = partners.open; // true once partners is the open tray
  let autoDisabled = false; // any manual click hands control back to the user for good
  let swapping = false; // re-entrancy lock while we compensate scroll
  let lastY = window.scrollY;
  const root = document.documentElement;

  // Keep the partners summary pinned in the viewport across the open/close so the page
  // never lurches. Force instant scroll so the site's smooth scroll-behavior doesn't
  // animate the correction.
  function applySwap(openEl, closeEl) {
    swapping = true;
    const prevBehavior = root.style.scrollBehavior;
    root.style.scrollBehavior = "auto";
    const topBefore = partnersSummary.getBoundingClientRect().top;
    openEl.open = true;
    closeEl.open = false;
    const topAfter = partnersSummary.getBoundingClientRect().top;
    window.scrollBy(0, topAfter - topBefore);
    root.style.scrollBehavior = prevBehavior;
    lastY = window.scrollY;
    // Release the lock after the browser has settled the two frames of layout/scroll.
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        swapping = false;
      });
    });
  }

  function evaluate() {
    if (autoDisabled || swapping) {
      lastY = window.scrollY;
      return;
    }
    const dir = window.scrollY > lastY ? "down" : "up";
    lastY = window.scrollY;
    const top = partnersSummary.getBoundingClientRect().top;
    const line = window.innerHeight * 0.6; // trigger around the lower third
    if (!partnersActive && dir === "down" && top <= line) {
      // Don't yank a tray closed while the reader's keyboard focus lives inside it.
      if (advisors.contains(document.activeElement)) return;
      applySwap(partners, advisors);
      partnersActive = true;
    } else if (partnersActive && dir === "up" && top > line) {
      applySwap(advisors, partners);
      partnersActive = false;
    }
  }

  let ticking = false;
  window.addEventListener(
    "scroll",
    function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        evaluate();
        ticking = false;
      });
    },
    { passive: true }
  );

  // First manual toggle of either tray disables auto-control permanently.
  [advisors, partners].forEach(function (tray) {
    const summary = tray.querySelector("summary");
    if (summary) {
      summary.addEventListener("click", function () {
        autoDisabled = true;
      });
    }
  });
})();
