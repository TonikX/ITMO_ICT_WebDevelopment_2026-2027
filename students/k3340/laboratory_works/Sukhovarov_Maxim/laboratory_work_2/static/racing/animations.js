/* RaceBoard motion layer: all public pages; no layout or data changes. */
(() => {
    "use strict";

    function init() {
        const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
        if (reducedMotion.matches) {
            return;
        }

        const main = document.querySelector("main#content");
        if (!main) {
            return;
        }

        document.body.classList.add("rb-page");
        const hero = main.querySelector(".hero");
        if (hero) {
            hero.classList.add("rb-intro");
        }

        if (!("IntersectionObserver" in window)) {
            return;
        }

        // Reveal independent sections and individual results/registrations.
        // Avoid animating both a large panel and all its children at once.
        const selectors = [
            ".stats > div",
            ".section-heading",
            ".cards > .race-card",
            ".cards > .driver-card",
            ".cards > .empty",
            ".panel-head",
            ".table-scroll thead",
            ".table-scroll tbody tr",
            ".comment",
            ".form-panel",
            ".pagination",
            ".panel.empty"
        ];
        const candidates = Array.from(main.querySelectorAll(selectors.join(", ")));
        const targets = candidates.filter(element =>
            !candidates.some(parent => parent !== element && parent.contains(element))
        );

        const order = new Map(targets.map((element, index) => [element, index]));
        const observer = new IntersectionObserver(entries => {
            const visible = entries.filter(entry => entry.isIntersecting);
            visible.sort((a, b) => order.get(a.target) - order.get(b.target));

            const groupCounts = new Map();
            visible.forEach(({
                target
            }) => {
                if (!target.classList.contains("rb-reveal-pending")) {
                    return;
                }

                const group = target.parentElement;
                const index = groupCounts.get(group) || 0;
                groupCounts.set(group, index + 1);

                // Start near the bottom of the viewport, then stagger adjacent items.
                target.style.setProperty("--rb-reveal-delay", Math.min(index, 5) * 90 + "ms");
                target.classList.remove("rb-reveal-pending");
                target.classList.add("rb-reveal-active");
                observer.unobserve(target);
            });
        }, {
            // A low threshold allows very tall forms or long content to reveal too.
            threshold: 0.01
        });

        function clearReveal(element) {
            element.classList.remove("rb-reveal-pending", "rb-reveal-active");
            element.style.removeProperty("--rb-reveal-delay");
        }

        targets.forEach(element => {
            element.classList.add("rb-reveal-pending");
            element.addEventListener("animationend", event => {
                if (event.target !== element || event.animationName !== "rb-enter-up") {
                    return;
                }
                clearReveal(element);
            });
            element.addEventListener("focusin", () => {
                observer.unobserve(element);
                clearReveal(element);
            });
            observer.observe(element);
        });

        // An accessibility setting change must leave every element visible.
        const disableMotion = event => {
            if (!event.matches) {
                return;
            }
            observer.disconnect();
            document.body.classList.remove("rb-page");
            if (hero) {
                hero.classList.remove("rb-intro");
            }
            targets.forEach(clearReveal);
        };
        if (typeof reducedMotion.addEventListener === "function") {
            reducedMotion.addEventListener("change", disableMotion);
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init, {
            once: true
        });
    } else {
        init();
    }
})();
