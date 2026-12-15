/* Temporary messages as an overlay at the top of the screen (see admin-feedback.css): visible
 * message areas are stacked below each other in page order. Timing, text and Dismiss are unchanged.
 */
(() => {
    'use strict';
    if (window.scryingFeedbackOverlayInstalled) return;
    window.scryingFeedbackOverlayInstalled = true;
    const GAP = 8, TOP = 12;
    let pending = false;

    function layout() {
        pending = false;
        let top = TOP;
        for (const region of document.querySelectorAll('.sg-feedback-region')) {
            if (region.hidden || !region.getClientRects().length) continue;
            region.style.setProperty('--sg-feedback-top', `${top}px`);
            top += region.getBoundingClientRect().height + GAP;
        }
    }

    function schedule() {
        if (pending) return;
        pending = true;
        requestAnimationFrame(layout);
    }

    new MutationObserver(schedule).observe(document.body, {
        subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['hidden'],
    });
    window.addEventListener('resize', schedule);
    schedule();
    window.scryingFeedbackOverlay = {layout};
})();
