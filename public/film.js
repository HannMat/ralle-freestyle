/* Mehrere Scroll-Filme: die Scrollposition ist die einzige Uhr, ein Clip pro Buehne. */
'use strict';
(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.querySelector('[data-header]');
  const clamp01 = (v) => Math.max(0, Math.min(1, v));

  function create(stage) {
    const video = stage.querySelector('.film-video');
    const pin = stage.querySelector('.film-stage');
    const toggle = stage.querySelector('[data-motion-toggle]');
    let frame = 0, controlled = false, failed = false, visible = true;
    let userPaused = false, pinTop = 0;

    const travel = () => Math.max(1, stage.offsetHeight - pin.offsetHeight);
    // Fortschritt ab der Oberkante der Sektion: bei 0 steht der Film noch im Intro,
    // erst beim Scrollen uebernimmt die Position die Zeitachse.
    const progress = () => clamp01(-stage.getBoundingClientRect().top / travel());
    const live = () => !motion.matches && !failed && !userPaused && visible && !document.hidden;

    function play() { if (live() && !controlled) video.play()?.catch(() => {}); }

    function render() {
      frame = 0;
      if (motion.matches || failed) return;
      const p = progress();
      stage.style.setProperty('--film-progress', p.toFixed(4));
      stage.style.setProperty('--film-intro', clamp01(1 - (p - 0.10) / 0.24).toFixed(3));
      stage.style.setProperty('--film-outro', clamp01((p - 0.74) / 0.18).toFixed(3));
      if (p > 0 && !controlled) { controlled = true; video.pause(); }
      if (!live() || !controlled || !Number.isFinite(video.duration)) return;
      const target = p * Math.max(0, video.duration - 0.06);
      if (!video.seeking && Math.abs(video.currentTime - target) > 0.03) video.currentTime = target;
    }
    function schedule() { if (!frame) frame = requestAnimationFrame(render); }

    function measure() {
      pinTop = header ? header.offsetHeight : 0;
      stage.style.setProperty('--film-pin-top', pinTop + 'px');
      schedule();
    }

    function configure() {
      video.pause();
      stage.classList.toggle('is-motion', !motion.matches && !failed);
      toggle.hidden = motion.matches || failed;
      if (motion.matches || failed) {
        if (video.hasAttribute('src')) { video.removeAttribute('src'); video.load(); }
        stage.style.setProperty('--film-progress', '1');
        stage.style.setProperty('--film-intro', '1');
        stage.style.setProperty('--film-outro', '1');
        return;
      }
      measure();
      video.muted = true;
      if (!video.hasAttribute('src')) {
        video.preload = 'auto';
        video.src = video.dataset.src;
      }
      if (progress() > 0) controlled = true;
      schedule();
      play();
    }

    toggle.addEventListener('click', () => {
      userPaused = !userPaused;
      toggle.setAttribute('aria-label', userPaused ? 'Bewegung fortsetzen' : 'Bewegung pausieren');
      toggle.firstElementChild.textContent = userPaused ? '\u25B6' : '\u2161';
      if (userPaused) video.pause(); else { schedule(); play(); }
    });
    video.addEventListener('play', () => { if (!live() || controlled) video.pause(); });
    video.addEventListener('seeked', schedule);
    video.addEventListener('loadedmetadata', schedule);
    video.addEventListener('error', () => {
      if (video.hasAttribute('src')) { failed = true; configure(); }
    });
    addEventListener('scroll', schedule, { passive: true });
    addEventListener('resize', measure);
    if ('ResizeObserver' in window && header) new ResizeObserver(measure).observe(header);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => {
        visible = e.isIntersecting;
        if (visible) { schedule(); play(); } else video.pause();
      }, { rootMargin: '240px' }).observe(pin);
    }
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) video.pause(); else { schedule(); play(); }
    });
    motion.addEventListener('change', configure);
    configure();
  }

  document.querySelectorAll('[data-scroll-film]').forEach(create);

  const reveal = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('is-in'); reveal.unobserve(e.target); }
  }, { threshold: 0.18 });
  document.querySelectorAll('[data-reveal]').forEach((el) => reveal.observe(el));

  const counters = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target;
      counters.unobserve(el);
      const end = Number(el.dataset.count || 0);
      if (motion.matches) { el.textContent = String(end); continue; }
      const t0 = performance.now(), dur = 1200;
      const step = (t) => {
        const k = clamp01((t - t0) / dur);
        el.textContent = String(Math.round(end * (1 - Math.pow(1 - k, 3))));
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }
  }, { threshold: 0.5 });
  document.querySelectorAll('[data-count]').forEach((el) => counters.observe(el));

  const reel = document.querySelector('[data-reel]');
  if (reel) {
    const rv = reel.querySelector('video');
    reel.querySelector('[data-reel-play]').addEventListener('click', () => {
      if (!rv.hasAttribute('src')) rv.src = rv.dataset.src;
      reel.classList.add('is-playing');
      rv.controls = true;
      rv.muted = false;
      rv.play().catch(() => {});
    });
  }

  // Laufband schiebt sich mit dem Scroll (kein Loop-Gefuehl, sondern Wegstrecke)
  const strip = document.querySelector('.marquee-track');
  if (strip && !motion.matches) {
    let stripFrame = 0;
    const shift = () => {
      stripFrame = 0;
      const box = strip.parentElement.getBoundingClientRect();
      const k = clamp01((innerHeight - box.top) / (innerHeight + box.height));
      strip.style.setProperty('--strip-shift', `${(k - .5) * 120}px`);
    };
    addEventListener('scroll', () => { if (!stripFrame) stripFrame = requestAnimationFrame(shift); }, { passive: true });
    shift();
  }

  const year = document.querySelector('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());
})();
