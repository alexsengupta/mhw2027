/* ============================================================
   Sponsorship level cards: reveal as they scroll into view.

   Without JavaScript, or with "reduce motion" switched on, the cards
   simply show — the hidden starting state is only applied once this
   script has run, so nothing can get stuck invisible.

   Inside a cross-origin iframe (the Wix embed) IntersectionObserver
   measures against the top-level browser window, so the reveal still
   fires when the visitor scrolls the Wix page to the cards.
   ============================================================ */
(function () {
  'use strict';
  var grid = document.querySelector('.tiers');
  if (!grid) return;

  var reduce = window.matchMedia &&
               window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) return;

  var cards = Array.prototype.slice.call(grid.querySelectorAll('.tier'));
  cards.forEach(function (card, i) {
    card.style.setProperty('--d', (i * 0.12) + 's');   /* stagger */
  });
  grid.classList.add('js-reveal');

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add('is-in');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.2 });

  cards.forEach(function (c) { io.observe(c); });
})();
