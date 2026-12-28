/* Phone-only WhatsApp + Call bar for calculator pages.
   It never calculates anything: after a result is shown it reuses the WhatsApp link
   the calculator itself has already written, and it hides while that button is on screen. */
(() => {
  if (window.self !== window.top) return;

  const PLAIN = 'https://wa.me/923455583530';
  const T = document.documentElement.lang === 'ur'
    ? { plain: 'واٹس ایپ کریں', ready: 'اندازہ واٹس ایپ پر بھیجیں', call: 'کال کریں' }
    : { plain: 'WhatsApp us', ready: 'Send estimate on WhatsApp', call: 'Call' };
  const bar = document.createElement('div');
  bar.className = 'calc-bar';
  bar.innerHTML =
    '<a class="calc-bar-wa" href="' + PLAIN + '" target="_blank" rel="noopener noreferrer">' + T.plain + '</a>' +
    '<a class="calc-bar-call" href="tel:+923455583530">' + T.call + '</a>';
  document.body.appendChild(bar);

  const wa = bar.firstChild;
  const buttons = ['waBookingLink', 'waLearnerBtn'].map(id => document.getElementById(id)).filter(Boolean);
  const onScreen = new Set();

  const sync = () => {
    const ready = buttons.find(b => b.getClientRects().length && b.href.includes('text='));
    const href = ready ? ready.href : PLAIN;
    const label = ready ? T.ready : T.plain;
    if (wa.getAttribute('href') !== href) wa.setAttribute('href', href);
    if (wa.textContent !== label) wa.textContent = label;
  };

  if ('IntersectionObserver' in window) {
    const watcher = new IntersectionObserver(entries => {
      entries.forEach(e => (e.isIntersecting ? onScreen.add(e.target) : onScreen.delete(e.target)));
      bar.classList.toggle('is-away', onScreen.size > 0);
    });
    buttons.forEach(b => watcher.observe(b));
  }

  // The calculator updates its button after each choice, so refresh just after any input.
  ['input', 'change', 'click'].forEach(type => document.addEventListener(type, () => setTimeout(sync, 50)));
  wa.addEventListener('pointerdown', sync);
  sync();
})();
