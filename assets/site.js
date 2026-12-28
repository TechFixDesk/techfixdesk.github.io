(() => {
  const root = document.documentElement;
  const strings = JSON.parse(document.getElementById('i18n')?.textContent || '{}');
  const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ');

  // Theme: automatic (follows the system), light or dark. Remembered on this device only.
  const themeBtn = document.getElementById('theme');
  const modes = ['auto', 'light', 'dark'];
  const apply = mode => {
    if (mode === 'auto') root.removeAttribute('data-theme'); else root.dataset.theme = mode;
    if (themeBtn) {
      themeBtn.textContent = { auto: 'Auto', light: 'Light', dark: 'Dark' }[mode];
      themeBtn.setAttribute('aria-label', strings['theme_' + mode] || mode);
    }
  };
  let mode = 'auto';
  try { mode = localStorage.getItem('theme') || 'auto'; } catch (e) {}
  apply(modes.includes(mode) ? mode : 'auto');
  themeBtn?.addEventListener('click', () => {
    mode = modes[(modes.indexOf(mode) + 1) % modes.length];
    try { localStorage.setItem('theme', mode); } catch (e) {}
    apply(mode);
  });

  // Copy buttons on commands
  document.querySelectorAll('.cmd button').forEach(b => b.addEventListener('click', async () => {
    const code = b.parentElement.querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      b.textContent = strings.copied || 'Copied';
    } catch (e) {
      getSelection().selectAllChildren(code);
      b.textContent = strings.ctrl || 'Ctrl+C';
    }
    setTimeout(() => { b.textContent = strings.copy || 'Copy'; }, 2000);
  }));

  // Print and copy-link buttons under guide and article titles
  document.querySelectorAll('[data-print]').forEach(b => b.addEventListener('click', () => window.print()));
  document.querySelectorAll('[data-share]').forEach(b => b.addEventListener('click', async () => {
    const label = b.textContent;
    try {
      await navigator.clipboard.writeText(location.href);
      b.textContent = strings.shared || 'Link copied';
      setTimeout(() => { b.textContent = label; }, 2000);
    } catch (e) {}
  }));

  // Home search: every word typed must match the start of a word in the guide
  const q = document.getElementById('q');
  if (q) {
    const stop = new Set(strings.stop || []);
    const items = [...document.querySelectorAll('.lines li')].map(el => [el, ' ' + fold(el.dataset.words)]);
    const count = document.getElementById('count');
    const filter = () => {
      const words = fold(q.value).split(' ').filter(w => w && !stop.has(w));
      let n = 0;
      items.forEach(([el, text]) => {
        const hit = words.every(w => text.includes(' ' + w));
        el.hidden = !hit;
        n += hit;
      });
      document.querySelectorAll('.lines section').forEach(s => s.classList.toggle('empty', !s.querySelector('li:not([hidden])')));
      count.textContent = !words.length ? '' : n === 1 ? strings.one : n ? strings.n.replace('{n}', n) : strings.none;
    };
    q.addEventListener('input', filter);
    document.getElementById('find').addEventListener('submit', e => {
      e.preventDefault();
      const hits = items.filter(([el]) => !el.hidden);
      if (q.value && hits.length === 1) hits[0][0].querySelector('a').click();
    });
    filter();
  }

  // Motion (Lenis + GSAP, loaded before this file). Skipped for visitors who ask for reduced motion.
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!still && window.Lenis) {
    const lenis = new Lenis({ duration: 1.05 });
    const frame = t => { lenis.raf(t); requestAnimationFrame(frame); };
    requestAnimationFrame(frame);
  }
  if (!still && window.gsap && document.querySelector('.lines')) {
    // One load sequence: the headline rises, then each topic's cable runs down.
    gsap.timeline({ defaults: { ease: 'power2.out' } })
      .from('.hero h1, .hero p', { y: 18, opacity: 0, duration: .7, stagger: .08 })
      .from('.line h2', { y: 12, opacity: 0, duration: .5, stagger: .08 }, '-=.3')
      .fromTo('.line .run', { '--draw': 0 }, { '--draw': 1, duration: .8, stagger: .08 }, '-=.4');
  }

  // Hero background: a slow mesh gradient in the site's own colours (Paper Shaders, Apache 2.0).
  // Colours follow the theme. If WebGL fails, the hero keeps its plain background.
  const bg = document.querySelector('.hero-bg');
  if (bg && !still) {
    Promise.all([
      import('/assets/vendor/paper/shader-mount.js'),
      import('/assets/vendor/paper/shaders/mesh-gradient.js'),
      import('/assets/vendor/paper/get-shader-color-from-string.js'),
    ]).then(([{ ShaderMount }, { meshGradientFragmentShader }, { getShaderColorFromString }]) => {
      const uniforms = () => {
        const cs = getComputedStyle(root);
        const colors = ['--steel', '--windows', '--wifi', '--m365'].map(v => getShaderColorFromString(cs.getPropertyValue(v).trim()));
        return {
          u_colors: colors, u_colorsCount: colors.length, u_distortion: .6, u_swirl: .3, u_grainMixer: 0, u_grainOverlay: 0,
          u_fit: 2, u_rotation: 0, u_scale: 1, u_offsetX: 0, u_offsetY: 0, u_originX: .5, u_originY: .5, u_worldWidth: 0, u_worldHeight: 0,
        };
      };
      try {
        const mount = new ShaderMount(bg, meshGradientFragmentShader, uniforms(), {}, .35);
        new MutationObserver(() => mount.setUniforms(uniforms())).observe(root, { attributes: true, attributeFilter: ['data-theme'] });
        matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => mount.setUniforms(uniforms()));
      } catch (e) { bg.remove(); }
    }).catch(() => bg.remove());
  }
  // Cookie consent: Analytics and ads stay off until the visitor accepts (Google Consent Mode v2).
  const consentBox = document.getElementById('consent');
  const grant = () => window.gtag && gtag('consent', 'update', { analytics_storage: 'granted', ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted' });
  let choice = null;
  try { choice = localStorage.getItem('cookies'); } catch (e) {}
  if (choice === 'yes') grant();
  if (consentBox && !choice) {
    consentBox.hidden = false;
    const save = v => { try { localStorage.setItem('cookies', v); } catch (e) {} consentBox.hidden = true; };
    document.getElementById('ck-yes').addEventListener('click', () => { save('yes'); grant(); });
    document.getElementById('ck-no').addEventListener('click', () => save('no'));
  }
})();
