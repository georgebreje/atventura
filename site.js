// ATVentura EcoRides: meniu mobil, peisaje hero, galerie, formular WhatsApp.
const WHATSAPP = 'https://wa.me/40744242567';

function whatsappLink(message) {
  const url = new URL(WHATSAPP);
  url.searchParams.set('text', message);
  return url.href;
}

/* Linkuri WhatsApp cu mesaj precompletat: <a data-wa="Mesaj">. */
for (const link of document.querySelectorAll('a[data-wa]')) {
  link.href = whatsappLink(link.dataset.wa);
}

/* ---------- Meniu mobil ---------- */
const header = document.querySelector('.site-header');
const menuToggle = header?.querySelector('.menu-toggle');
if (menuToggle) {
  const setMenuOpen = open => {
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', open ? 'Închide meniul' : 'Deschide meniul');
  };
  menuToggle.addEventListener('click', () => {
    setMenuOpen(menuToggle.getAttribute('aria-expanded') !== 'true');
  });
  document.addEventListener('click', event => {
    if (!header.contains(event.target) || event.target.closest('.primary-nav a')) setMenuOpen(false);
  });
  header.addEventListener('focusout', event => {
    if (!header.contains(event.relatedTarget)) setMenuOpen(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true') {
      setMenuOpen(false);
      menuToggle.focus();
    }
  });
  matchMedia('(max-width: 900px)').addEventListener('change', () => setMenuOpen(false));
}

/* ---------- Peisaje în hero ---------- */
const heroImage = document.querySelector('.hero-media');
const scenes = document.querySelectorAll('.scene-picker button');
for (const button of scenes) {
  const preload = new Image();
  button.addEventListener('click', () => {
    const name = button.dataset.scene;
    preload.onload = () => {
      heroImage.srcset = `assets/photos/${name}-800.webp 800w, assets/photos/${name}.webp 1600w`;
      heroImage.src = `assets/photos/${name}.webp`;
      heroImage.alt = button.dataset.alt;
      heroImage.style.objectPosition = button.dataset.position || '';
      heroImage.style.opacity = 1;
    };
    heroImage.style.opacity = .35;
    preload.src = `assets/photos/${name}${innerWidth < 800 ? '-800' : ''}.webp`;
    for (const option of scenes) option.setAttribute('aria-pressed', String(option === button));
  });
}

/* ---------- Galerie: filtre ---------- */
const gallery = document.querySelector('.gallery');
const filters = document.querySelectorAll('.filters button');
for (const button of filters) {
  button.addEventListener('click', () => {
    const filter = button.dataset.filter;
    for (const figure of gallery.querySelectorAll('figure')) {
      figure.hidden = filter !== 'toate' && !figure.dataset.tags.split(' ').includes(filter);
    }
    for (const option of filters) option.setAttribute('aria-pressed', String(option === button));
  });
}

/* ---------- Lightbox (galerie și mozaicul de pe Acasă) ---------- */
const lightbox = document.querySelector('.lightbox');
if (lightbox) {
  const photo = lightbox.querySelector('img');
  const caption = lightbox.querySelector('p');
  const visibleLinks = () => [...document.querySelectorAll('[data-lightbox] a')].filter(link => !link.closest('[hidden]'));
  let current = 0;

  const show = index => {
    const links = visibleLinks();
    current = (index + links.length) % links.length;
    const link = links[current];
    photo.src = link.href;
    photo.alt = link.querySelector('img').alt;
    caption.textContent = `${photo.alt} · ${current + 1} / ${links.length}`;
  };

  document.addEventListener('click', event => {
    const link = event.target.closest('[data-lightbox] a');
    if (!link) return;
    event.preventDefault();
    show(visibleLinks().indexOf(link));
    lightbox.showModal();
  });
  lightbox.querySelector('.close').addEventListener('click', () => lightbox.close());
  lightbox.querySelector('.prev').addEventListener('click', () => show(current - 1));
  lightbox.querySelector('.next').addEventListener('click', () => show(current + 1));
  lightbox.addEventListener('click', event => {
    if (event.target === lightbox) lightbox.close();
  });
  lightbox.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
  });
  let touchX = null;
  lightbox.addEventListener('touchstart', event => { touchX = event.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener('touchend', event => {
    if (touchX === null) return;
    const distance = event.changedTouches[0].clientX - touchX;
    if (Math.abs(distance) > 50) show(current + (distance < 0 ? 1 : -1));
    touchX = null;
  });
  lightbox.addEventListener('close', () => { photo.removeAttribute('src'); });
}

/* ---------- Formular de rezervare → WhatsApp ---------- */
const planner = document.querySelector('.ride-form');
if (planner) {
  const dateField = planner.elements.namedItem('date');
  const today = new Date();
  dateField.min = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);

  planner.addEventListener('submit', event => {
    event.preventDefault();
    const data = new FormData(planner);
    const lines = [
      'Bună! Aș vrea o tură cu ATV-ul.',
      'Data dorită: ' + data.get('date').split('-').reverse().join('.'),
      'ATV-uri: ' + data.get('atvs') + ', persoane în total: ' + data.get('riders'),
      'Durată: ' + data.get('duration'),
      'Experiență: ' + data.get('level'),
    ];
    if (data.get('route')) lines.push('Traseu dorit: ' + data.get('route'));
    lines.push('Ce traseu și ce tarif sunt disponibile?');
    window.location.assign(whatsappLink(lines.join('\n')));
  });
}
