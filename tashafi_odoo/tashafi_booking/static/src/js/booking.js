/** @odoo-module **/
/*
 * Tashafi Booking — reveal booking cards when they enter the viewport.
 */

// ── Reveal-on-scroll for booking cards ──────────────────────
document.addEventListener("DOMContentLoaded", function () {
    const revealEls = document.querySelectorAll(".tashafi-booking-card");

    if (!revealEls.length) return;

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("tashafi-revealed");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.15 }
    );

    revealEls.forEach((el) => {
        el.style.opacity = "0";
        el.style.transform = "translateY(24px)";
        el.style.transition = "opacity 0.5s ease, transform 0.5s ease";
        observer.observe(el);
    });

    // Add a tiny CSS rule dynamically for the revealed state
    const style = document.createElement("style");
    style.textContent = `.tashafi-booking-card.tashafi-revealed { opacity: 1 !important; transform: none !important; }`;
    document.head.appendChild(style);
});
