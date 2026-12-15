/* SG-TODO-043: a Campaign insights card the Admin shows on the Client Display.
 * state.display.insight = {image: '/media/<32 hex>.png', title}; it covers the whole display
 * (battle or not) until the Admin hides it. Only the campaign's own uploaded PNGs are shown.
 */
(() => {
    'use strict';
    const OWN_IMAGE = /^\/media\/[0-9a-f]{32}\.png$/;

    function renderDisplayInsight(state) {
        const overlay = document.getElementById('displayInsight');
        const image = document.getElementById('displayInsightImage');
        if (!overlay || !image) return;
        const insight = state?.display?.insight;
        const source = typeof insight?.image === 'string' && OWN_IMAGE.test(insight.image) ? insight.image : '';
        if (!source) {
            overlay.hidden = true;
            image.removeAttribute('src');
            document.body.classList?.remove('showing-insight');
            return;
        }
        if (image.getAttribute('src') !== source) image.setAttribute('src', source);
        image.alt = typeof insight.title === 'string' ? `Campaign insights: ${insight.title}` : 'Campaign insights';
        overlay.hidden = false;
        document.body.classList?.add('showing-insight');
    }

    window.renderDisplayInsight = renderDisplayInsight;
})();
