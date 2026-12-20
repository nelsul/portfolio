// nelsul.com: scroll animations. Everything works without this file; it only adds motion.
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  // Fade and rise into view, once.
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -12% 0px' });
  document.querySelectorAll('.reveal').forEach((el) => io.observe(el));

  // The nav marks the section on screen.
  const links = [...document.querySelectorAll('.gnav-links a')];
  const spy = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) {
      links.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
    }
  }, { rootMargin: '-45% 0px -50% 0px' });
  document.querySelectorAll('section.app').forEach((s) => spy.observe(s));

  // Galleries: arrow buttons scroll one card at a time.
  document.querySelectorAll('[data-gallery]').forEach((g) => {
    const track = g.querySelector('.gallery-track');
    const prev = g.querySelector('[data-prev]');
    const next = g.querySelector('[data-next]');
    const step = () => (track.firstElementChild?.getBoundingClientRect().width || 300) + 24;
    const sync = () => {
      prev.disabled = track.scrollLeft < 4;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    };
    prev.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' }));
    next.addEventListener('click', () => track.scrollBy({ left: step(), behavior: 'smooth' }));
    track.addEventListener('scroll', sync, { passive: true });
    sync();
  });

  // Cotinha's balance counts up once it's seen.
  document.querySelectorAll('[data-count]').forEach((el) => {
    const span = el.querySelector('span');
    const end = +el.dataset.count;
    if (reduce) { span.textContent = end; return; }
    const o = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      o.disconnect();
      const t0 = performance.now();
      const tick = (t) => {
        const k = clamp((t - t0) / 1600);
        span.textContent = Math.round(end * (1 - Math.pow(1 - k, 4)));
        if (k < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }, { threshold: .6 });
    o.observe(el);
  });

  // The language switch remembers the choice, so the page in Portuguese stops sending this
  // browser to the English one (the small script in the page's head).
  document.querySelectorAll('[data-lang]').forEach((a) => a.addEventListener('click', () => {
    try { localStorage.setItem('lang', a.dataset.lang); } catch { /* private mode */ }
  }));

  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });

  if (reduce) {
    document.querySelectorAll('[data-scrub],[data-fan]').forEach((el) => el.style.setProperty('--p', 1));
    document.querySelectorAll('[data-zoom]').forEach((el) => el.style.setProperty('--z', 1));
    return;
  }

  // Scroll-linked pieces, updated once per frame.
  const scrubs = [...document.querySelectorAll('[data-scrub],[data-fan]')];
  const zooms = [...document.querySelectorAll('[data-zoom]')];
  const hs = [...document.querySelectorAll('[data-hscroll]')];
  const stage = document.querySelector('.hero-stage');
  let heroDone = false;
  setTimeout(() => { heroDone = true; stage?.classList.add('parallax'); frame(); }, 2400);

  // How far an element has travelled through the viewport: 0 as its top enters the bottom,
  // 1 once its top reaches `end` of the viewport's height.
  const progress = (el, end = .35) => {
    const r = el.getBoundingClientRect();
    const vh = innerHeight;
    return clamp((vh - r.top) / (vh * (1 - end)));
  };

  let queued = false;
  function frame() {
    queued = false;
    const vh = innerHeight;
    for (const el of scrubs) el.style.setProperty('--p', progress(el, .4).toFixed(3));
    for (const el of zooms) el.style.setProperty('--z', (.82 + .18 * progress(el, .3)).toFixed(3));
    for (const el of hs) {
      const track = el.querySelector('.hscroll-track');
      const sticky = el.querySelector('.hscroll-sticky');
      if (getComputedStyle(sticky).position !== 'sticky') { el.style.setProperty('--x', '0px'); continue; }
      const r = el.getBoundingClientRect();
      // The track ends its travel at 82% of the pinned stretch, so the last game stays whole on
      // screen for a while before the page moves on; it stops in line with the page's right margin.
      const k = clamp((-r.top / (r.height - vh) - .03) / .79);
      const pad = Math.max(22, (sticky.clientWidth - 1180) / 2);
      const max = Math.max(0, track.scrollWidth - sticky.clientWidth + pad);
      el.style.setProperty('--x', `${(-k * max).toFixed(1)}px`);
    }
    if (heroDone && stage) {
      const y = scrollY;
      stage.querySelectorAll('.phone').forEach((p, i) => {
        const depth = [.35, .22, .1, .22, .35][i] ?? .2;
        p.style.setProperty('--py', `${(-y * depth).toFixed(1)}px`);
      });
    }
  }
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  frame();
})();
