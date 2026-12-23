const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#main-nav');
const languageLinks = document.querySelectorAll('[data-language]');
const language = document.documentElement.lang === 'en' ? 'en' : 'id';
const preferenceKey = 'cap-language';

function saveLanguage(value) {
  try {
    localStorage.setItem(preferenceKey, value);
  } catch {
    // Static language links still work when browser storage is unavailable.
  }
}

function menuLabel(isOpen) {
  if (language === 'en') return isOpen ? 'Close menu' : 'Open menu';
  return isOpen ? 'Tutup menu' : 'Buka menu';
}

function closeMenu() {
  menuButton.setAttribute('aria-expanded', 'false');
  menuButton.setAttribute('aria-label', menuLabel(false));
  navigation.classList.remove('is-open');
}

menuButton.addEventListener('click', () => {
  const isOpen = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(isOpen));
  menuButton.setAttribute('aria-label', menuLabel(isOpen));
  navigation.classList.toggle('is-open', isOpen);
});

navigation.querySelectorAll('a').forEach((link) => {
  link.addEventListener('click', closeMenu);
});

languageLinks.forEach((link) => {
  // Both translations retain the same section IDs.
  const destination = new URL(link.href);
  destination.search = window.location.search;
  destination.hash = window.location.hash;
  link.href = destination.href;
  link.addEventListener('click', () => saveLanguage(link.dataset.language));
});

// An English URL is explicit. Remember it; apply a saved English choice on
// subsequent visits to an Indonesian URL, using its matching English page.
let preferredLanguage;
try {
  preferredLanguage = localStorage.getItem(preferenceKey);
} catch {
  preferredLanguage = null;
}
if (language === 'id' && preferredLanguage === 'en') {
  const englishLink = document.querySelector('[data-language="en"]');
  if (englishLink) window.location.replace(englishLink.href);
} else {
  saveLanguage(language);
}

window.addEventListener('pageshow', () => {
  // A page restored from the back/forward cache becomes the active choice.
  saveLanguage(language);
  closeMenu();
});

document.querySelector('#year').textContent = new Date().getFullYear();

// Reveal main page content as it enters the viewport.
const contentRevealGroups = [
  { selector: '.hero-copy' },
  { selector: '.intro > .section-kicker, .intro > .intro-content, .intro > .intro-aside' },
  { selector: '.offerings > .section-heading' },
  { selector: '.offerings .service-row', stagger: 220 },
  { selector: '.catalog > .section-heading, .catalog > .catalog-note' },
  { selector: '.partners > .section-kicker, .partners > #partners-title, .partners > .partner-marquee' },
  { selector: '.principles > .section-kicker, .principles > .principle-grid' },
  { selector: '.contact > div' },
  { selector: '.footer > *' },
];

if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const contentObserver = new IntersectionObserver((entries) => {
    entries
      .filter((entry) => entry.isIntersecting)
      .forEach((entry) => {
        entry.target.classList.add('is-content-visible');
        contentObserver.unobserve(entry.target);
      });
  }, { threshold: 0.12, rootMargin: '0px 0px -36px 0px' });

  contentRevealGroups.forEach(({ selector, stagger = 100 }) => {
    [...document.querySelectorAll(selector)].forEach((element, index) => {
      element.classList.add('content-reveal');
      element.style.setProperty('--content-reveal-delay', `${index * stagger}ms`);
      contentObserver.observe(element);
    });
  });
}

// Tile brand di beranda muncul per baris saat halaman digulir ke bawah.
const productGrid = document.querySelector('#produk .catalog-grid');
if (productGrid && 'IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const tiles = [...productGrid.children];
  productGrid.classList.add('js-reveal');
  const revealObserver = new IntersectionObserver((entries) => {
    // Kumpulkan baris (berdasarkan offsetTop) yang masuk viewport pada batch ini.
    const rows = [...new Set(entries.filter((entry) => entry.isIntersecting).map((entry) => entry.target.offsetTop))].sort((a, b) => a - b);
    rows.forEach((top, rowIndex) => {
      tiles
        .filter((tile) => tile.offsetTop === top && !tile.classList.contains('is-revealed'))
        .forEach((tile) => {
          tile.style.animationDelay = `${rowIndex * 120}ms`;
          tile.classList.add('is-revealed');
          revealObserver.unobserve(tile);
        });
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  tiles.forEach((tile) => revealObserver.observe(tile));
}

// Tile di bagian System Integrator (portofolio) masuk dari kanan, satu per satu.
const slideGroups = document.querySelectorAll('#system-integrator .integrator-gallery, #system-integrator .case-steps');
if (slideGroups.length && 'IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const slideObserver = new IntersectionObserver((entries) => {
    entries
      .filter((entry) => entry.isIntersecting)
      .map((entry) => entry.target)
      .sort((a, b) => (a.offsetTop - b.offsetTop) || (a.offsetLeft - b.offsetLeft))
      .forEach((tile, index) => {
        tile.style.animationDelay = `${index * 110}ms`;
        tile.classList.add('is-revealed');
        slideObserver.unobserve(tile);
      });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
  slideGroups.forEach((group) => {
    group.classList.add('js-reveal-slide');
    [...group.children].forEach((tile) => slideObserver.observe(tile));
  });
}

// Home hero slideshow: auto-advances, pauses on hover/focus or hidden tab, no autoplay with reduced motion.
const slideshow = document.querySelector('.hero-slideshow');
if (slideshow) {
  const slides = slideshow.querySelectorAll('.hero-slide');
  const dots = slideshow.querySelectorAll('.hero-dots button');
  const interval = Number(slideshow.dataset.interval) || 6000;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let current = 0;
  let timer = null;

  const show = (index) => {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      const active = i === current;
      slide.classList.toggle('is-active', active);
      if (active) slide.removeAttribute('aria-hidden'); else slide.setAttribute('aria-hidden', 'true');
    });
    dots.forEach((dot, i) => {
      dot.classList.toggle('is-active', i === current);
      if (i === current) dot.setAttribute('aria-current', 'true'); else dot.removeAttribute('aria-current');
    });
  };
  const stop = () => { clearInterval(timer); timer = null; };
  const start = () => {
    if (reduceMotion || slides.length < 2) return;
    stop();
    timer = setInterval(() => show(current + 1), interval);
  };

  dots.forEach((dot, i) => dot.addEventListener('click', () => { show(i); start(); }));
  slideshow.addEventListener('mouseenter', stop);
  slideshow.addEventListener('mouseleave', start);
  slideshow.addEventListener('focusin', stop);
  slideshow.addEventListener('focusout', start);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  start();
}
