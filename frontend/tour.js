// Recorrido guiado de bienvenida de la web.
// Vive fuera de #app porque render() reemplaza todo su contenido: cada paso vuelve a buscar su elemento por selector
// y se recoloca tras cada repintado, desplazamiento o cambio de tamaño. Reutiliza componentes existentes
// (cyber-card, cyber-badge, cyber-progress, primary-button, cyber-btn); la disposición .qf-tour-* está en conversion.css.

export const TOUR_KEY = 'qf_tour';
export const TOUR_VERSION = 'v1';

// Un paso sin `targets` se muestra centrado. Con varios selectores vale el primero visible (escritorio o móvil);
// `alt` cambia el texto según el selector que se usó. Si ninguno está a la vista, el paso se omite.
export const TOUR_STEPS = [
  {
    id: 'bienvenida', tag: 'Bienvenida',
    title: 'Bienvenido a QuantFut',
    lead: 'Un minuto para orientarte',
    text: 'Te enseñamos dónde está cada cosa y cómo leer un pronóstico. Puedes saltarlo y repetirlo cuando quieras desde «Recorrido guiado», al pie de la página.',
  },
  {
    id: 'deporte', tag: 'Deportes', targets: ['.sport-nav'],
    title: 'Elige el deporte',
    lead: 'Fútbol, NBA y tenis',
    text: 'Cada deporte tiene su propia cartelera con partidos, mercados y estadísticas. Cambias de uno a otro con un clic.',
  },
  {
    id: 'secciones', tag: 'Navegación', targets: ['.top-nav', '.mobile-bottom-nav'],
    title: 'Las secciones',
    lead: 'Todo a un clic',
    text: 'Pronósticos reúne los de hoy. Alta probabilidad, Parley del día y Reto Escalera son selecciones ya armadas, y en Planes ves qué incluye Plus.',
    alt: { '.mobile-bottom-nav': 'Abajo tienes Inicio, Historial, Planes y tu cuenta. En «Más» están Pronósticos, Alta probabilidad, Parley del día y Reto Escalera.' },
  },
  {
    id: 'filtros', tag: 'Pronósticos', targets: ['.win-pk-bar'],
    title: 'Filtra por deporte y día',
    lead: 'Hoy, próximos días o anteriores',
    text: 'Elige un deporte o todos y mueve la fecha. Los días anteriores ya muestran si cada pronóstico acertó o falló.',
  },
  {
    id: 'tarjeta', tag: 'Cómo leerlo', targets: ['.win-pk-grid .cyber-card'],
    title: 'Cómo leer un pronóstico',
    lead: 'Probabilidad, no promesa',
    text: '«Probabilidad del modelo» es la frecuencia esperada: un 80 % debería cumplirse unas 8 de cada 10 veces, no siempre. En «Ver análisis y mercados» tienes el detalle del partido.',
  },
  {
    id: 'historial', tag: 'Transparencia', targets: ['.top-link[data-route="historial"]', '.mobile-nav-link[data-route="historial"]'],
    title: 'Historial sellado',
    lead: 'Aciertos y fallos, sin filtro',
    text: 'Cada pronóstico se sella antes del partido y ya no se puede cambiar. En Historial compruebas todos los resultados.',
  },
  {
    id: 'cuota', tag: 'Preferencias', targets: ['.top-odds'],
    title: 'Formato de cuota',
    lead: 'Decimal o americana',
    text: 'Elige cómo ver las cuotas: 1.85 o -118. Tu elección se recuerda en este navegador.',
  },
  {
    id: 'cuenta', tag: 'Tu cuenta', targets: ['.account-button', '.mobile-nav-link[data-route="cuenta"]'],
    title: 'Crea tu cuenta gratis',
    lead: 'Y pasa a Plus cuando lo compruebes',
    text: 'Con tu cuenta guardas tus preferencias y ves los pronósticos gratis de cada día. Plus desbloquea los pronósticos reservados.',
  },
];

const esc = value => String(value).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]);

/** Primer elemento visible de los selectores del paso, con el selector que lo encontró. */
export function pickTarget(step, doc) {
  for (const selector of step.targets || []) {
    for (const el of doc.querySelectorAll(selector)) {
      const rect = el.getBoundingClientRect();
      const view = el.ownerDocument.defaultView;
      if (rect.width > 0 && rect.height > 0 && view?.getComputedStyle(el).visibility !== 'hidden') return { el, selector };
    }
  }
  return null;
}

/**
 * Dónde va la tarjeta. En pantallas estrechas es una hoja fija abajo (o arriba si el elemento está en la mitad
 * inferior, como la barra de navegación móvil). En las anchas flota debajo o encima del elemento, sin salirse.
 */
export function placement(rect, pop, view, { gap = 14, margin = 16, narrow = 640 } = {}) {
  if (view.width < narrow) {
    const side = rect && rect.top + rect.height / 2 > view.height * 0.55 ? 'top' : 'bottom';
    return { mode: 'sheet', side };
  }
  if (!rect) return { mode: 'center' };
  const below = view.height - rect.bottom - gap - margin;
  const above = rect.top - gap - margin;
  const side = below >= pop.height || below >= above ? 'below' : 'above';
  const rawTop = side === 'below' ? rect.bottom + gap : rect.top - gap - pop.height;
  const top = Math.max(margin, Math.min(rawTop, view.height - pop.height - margin));
  const left = Math.max(margin, Math.min(rect.left + rect.width / 2 - pop.width / 2, view.width - pop.width - margin));
  return { mode: 'float', side, top, left };
}

function storage(win) {
  try { return win.localStorage; } catch { return null; }
}

export function tourSeen(win) {
  try { return storage(win)?.getItem(TOUR_KEY) === TOUR_VERSION; } catch { return false; }
}

function markSeen(win) {
  try { storage(win)?.setItem(TOUR_KEY, TOUR_VERSION); } catch { /* sin almacenamiento: se volverá a ofrecer */ }
}

/** Espera a que exista un selector (o a que pase `ms`); resuelve igual en ambos casos. */
function waitFor(doc, selector, ms) {
  if (!selector || doc.querySelector(selector)) return Promise.resolve();
  return new Promise(resolve => {
    const done = () => { observer.disconnect(); clearTimeout(timer); resolve(); };
    const observer = new MutationObserver(() => { if (doc.querySelector(selector)) done(); });
    observer.observe(doc.body, { childList: true, subtree: true });
    const timer = setTimeout(done, ms);
  });
}

/** Espera a que el aviso de cookies se responda: el recorrido no se monta encima de una decisión pendiente. */
function waitConsent(doc) {
  if (!doc.getElementById('qf-ads-notice')) return Promise.resolve();
  return new Promise(resolve => {
    const observer = new MutationObserver(() => { if (!doc.getElementById('qf-ads-notice')) { observer.disconnect(); resolve(); } });
    observer.observe(doc.body, { childList: true });
  });
}

function isPinned(el) {
  for (let node = el; node && node.nodeType === 1; node = node.parentElement) {
    const position = node.ownerDocument.defaultView.getComputedStyle(node).position;
    if (position === 'fixed' || position === 'sticky') return true;
  }
  return false;
}

export function createTour({ doc = document, win = window, root, canStart = () => true, onClose = () => {} } = {}) {
  let steps = [];
  let index = 0;
  let layer = null;
  let frame = 0;
  let observer = null;
  let returnFocus = null;
  let starting = false;
  const reduced = () => win.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const view = () => ({ width: doc.documentElement.clientWidth || win.innerWidth, height: win.innerHeight });

  function bringIntoView(el) {
    if (isPinned(el)) return;
    const rect = el.getBoundingClientRect();
    const header = doc.querySelector('.site-header');
    const headerBottom = header ? Math.max(0, header.getBoundingClientRect().bottom) : 0;
    const { width, height } = view();
    const sheet = width < 640;
    const limit = sheet ? height * 0.5 : height * 0.8;
    if (rect.top >= headerBottom + 8 && rect.bottom <= limit) return;
    const wanted = sheet ? headerBottom + 12 : Math.max(headerBottom + 16, (height - rect.height) / 2);
    win.scrollBy({ top: rect.top - wanted, behavior: reduced() ? 'auto' : 'smooth' });
  }

  function markup(step) {
    // La numeración cuenta solo los pasos que hoy se pueden mostrar (sin pronósticos no hay tarjeta que señalar).
    const shown = steps.filter((item, i) => i === index || !item.targets || pickTarget(item, doc));
    const n = shown.length;
    const orden = shown.indexOf(step);
    const last = orden === n - 1;
    const text = step.alt?.[step.matched] || step.text;
    const keys = view().width >= 640 ? '<p class="qf-tour-teclas" aria-hidden="true">← → para moverte · Esc para salir</p>' : '';
    return `<div class="qf-tour-velo"></div><div class="qf-tour-foco" aria-hidden="true"></div>`
      + `<section class="qf-tour-pop cyber-card" role="dialog" aria-modal="true" aria-labelledby="qf-tour-titulo" aria-describedby="qf-tour-texto">`
      + `<header class="qf-tour-head"><span class="cyber-badge cyber-badge--yellow cyber-badge--sm">Paso ${orden + 1} de ${n}</span><span class="cyber-badge cyber-badge--ghost cyber-badge--sm">${esc(step.tag)}</span>`
      + `<button type="button" class="qf-tour-cerrar" data-tour="cerrar" aria-label="Cerrar el recorrido">×</button></header>`
      + `<h2 id="qf-tour-titulo" class="qf-tour-titulo">${esc(step.title)}</h2><p class="qf-tour-lead">${esc(step.lead)}</p>`
      + `<p id="qf-tour-texto" class="qf-tour-texto">${esc(text)}</p>`
      + `<div class="cyber-progress cyber-progress--sm qf-tour-progreso" role="progressbar" aria-label="Progreso del recorrido" aria-valuemin="1" aria-valuemax="${n}" aria-valuenow="${orden + 1}"><div class="cyber-progress__bar"></div></div>`
      + `<footer class="qf-tour-acciones">${last ? '<span></span>' : '<button type="button" class="text-link" data-tour="omitir">Omitir</button>'}`
      + `<span class="qf-tour-botones">${orden ? '<button type="button" class="cyber-btn cyber-btn--ghost cyber-btn--sm" data-tour="anterior">← Anterior</button>' : ''}`
      + `<button type="button" class="primary-button" data-tour="siguiente">${orden === 0 ? 'Empezar' : last ? 'Terminar' : 'Siguiente'} <span aria-hidden="true">→</span></button></span></footer>${keys}</section>`;
  }

  function position() {
    frame = 0;
    if (!layer) return;
    const step = steps[index];
    const found = step.targets ? pickTarget(step, doc) : null;
    const pop = layer.querySelector('.qf-tour-pop');
    const focus = layer.querySelector('.qf-tour-foco');
    const rect = found?.el.getBoundingClientRect() || null;
    const where = placement(rect, { width: pop.offsetWidth, height: pop.offsetHeight }, view());
    layer.dataset.mode = where.mode;
    layer.dataset.side = where.side || '';
    layer.classList.toggle('qf-tour--sin-foco', !rect);
    if (rect) {
      const pad = 6;
      focus.style.top = `${rect.top - pad}px`;
      focus.style.left = `${rect.left - pad}px`;
      focus.style.width = `${rect.width + pad * 2}px`;
      focus.style.height = `${rect.height + pad * 2}px`;
    }
    pop.style.top = where.mode === 'float' ? `${where.top}px` : '';
    pop.style.left = where.mode === 'float' ? `${where.left}px` : '';
  }

  const schedule = () => { if (!frame && layer) frame = win.requestAnimationFrame(position); };

  function show(next, focusButton = true) {
    // Un paso cuyo elemento ya no está (otra sección, datos sin cargar) se salta en la dirección del movimiento.
    const dir = next >= index ? 1 : -1;
    while (next >= 0 && next < steps.length && steps[next].targets && !pickTarget(steps[next], doc)) next += dir;
    if (next < 0) next = 0;
    if (next >= steps.length) { close(true); return; }
    index = next;
    const step = steps[index];
    const found = step.targets ? pickTarget(step, doc) : null;
    step.matched = found?.selector;
    layer.innerHTML = markup(step);
    const bar = layer.querySelector('.qf-tour-progreso');
    bar?.style.setProperty('--progress-value', `${Math.round((Number(bar.getAttribute('aria-valuenow')) / Number(bar.getAttribute('aria-valuemax'))) * 100)}%`);
    if (found) bringIntoView(found.el);
    position();
    if (focusButton) layer.querySelector('[data-tour="siguiente"]')?.focus({ preventScroll: true });
  }

  function trap(event) {
    const controls = [...layer.querySelectorAll('button')];
    if (!controls.length) return;
    const first = controls[0];
    const last = controls[controls.length - 1];
    if (event.shiftKey && doc.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && doc.activeElement === last) { event.preventDefault(); first.focus(); }
    else if (!layer.contains(doc.activeElement)) { event.preventDefault(); first.focus(); }
  }

  function onKey(event) {
    if (!layer) return;
    if (event.key === 'Escape') { event.preventDefault(); close(false); }
    else if (event.key === 'ArrowRight') { event.preventDefault(); show(index + 1); }
    else if (event.key === 'ArrowLeft' && index) { event.preventDefault(); show(index - 1); }
    else if (event.key === 'Tab') trap(event);
  }

  function onClick(event) {
    const action = event.target.closest?.('[data-tour]')?.dataset.tour;
    if (action === 'siguiente') show(index + 1);
    else if (action === 'anterior') show(index - 1);
    else if (action === 'omitir' || action === 'cerrar') close(false);
  }

  function close(finished) {
    if (!layer) return;
    markSeen(win);
    win.removeEventListener('keydown', onKey, true);
    win.removeEventListener('resize', schedule);
    win.removeEventListener('scroll', schedule, true);
    observer?.disconnect();
    if (frame) win.cancelAnimationFrame(frame);
    frame = 0;
    layer.remove();
    layer = null;
    if (root) root.inert = false;
    if (returnFocus?.isConnected) returnFocus.focus({ preventScroll: true });
    onClose(finished);
  }

  function open() {
    if (layer) return;
    steps = TOUR_STEPS;
    index = 0;
    returnFocus = doc.activeElement;
    layer = doc.createElement('div');
    layer.className = 'qf-tour';
    layer.addEventListener('click', onClick);
    doc.body.append(layer);
    if (root) root.inert = true;
    win.addEventListener('keydown', onKey, true);
    win.addEventListener('resize', schedule);
    win.addEventListener('scroll', schedule, true);
    if (root) { observer = new MutationObserver(schedule); observer.observe(root, { childList: true }); }
    show(0);
  }

  /** Abre el recorrido cuando la portada ya tiene pronósticos (o tras unos segundos) y sin aviso de cookies delante. */
  async function start() {
    if (layer || starting) return;
    starting = true;
    try {
      await waitConsent(doc);
      await waitFor(doc, '.win-pk-board', 5000);
      if (canStart()) open();
    } finally {
      starting = false;
    }
  }

  /** Primera visita: solo una vez por navegador. */
  function maybeStart() {
    if (tourSeen(win)) return;
    win.setTimeout(() => { if (!tourSeen(win)) start(); }, 900);
  }

  return { start, maybeStart, close: () => close(false), get open() { return Boolean(layer); } };
}
