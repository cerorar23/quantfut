import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { TOUR_STEPS, TOUR_KEY, TOUR_VERSION, placement, tourSeen } from './tour.js';

const view = { width: 1280, height: 800 };
const pop = { width: 390, height: 260 };

test('el recorrido empieza con una bienvenida sin elemento y cada paso tiene título, entrada y texto', () => {
  assert.equal(TOUR_STEPS[0].targets, undefined);
  assert.ok(TOUR_STEPS.length >= 6 && TOUR_STEPS.length <= 9, 'corto: no más de 9 pasos');
  for (const step of TOUR_STEPS) {
    for (const key of ['id', 'tag', 'title', 'lead', 'text']) assert.ok(step[key], `${step.id}.${key}`);
    assert.ok(step.text.length <= 220, `${step.id}: texto breve`);
  }
  assert.equal(new Set(TOUR_STEPS.map(step => step.id)).size, TOUR_STEPS.length);
});

test('los pasos apuntan a piezas que la web ya pinta', () => {
  const app = readFileSync(new URL('./app.js', import.meta.url), 'utf8');
  const views = readFileSync(new URL('./ergonomic-views.js', import.meta.url), 'utf8');
  const source = app + views;
  for (const cls of ['sport-nav', 'top-nav', 'mobile-bottom-nav', 'win-pk-bar', 'win-pk-grid', 'top-odds', 'account-button', 'top-link', 'mobile-nav-link']) {
    assert.ok(source.includes(cls), cls);
  }
  assert.ok(app.includes('data-action="tour"'), 'el pie permite repetir el recorrido');
});

test('en pantalla ancha la tarjeta flota debajo del elemento y no se sale por los lados', () => {
  const where = placement({ top: 20, bottom: 60, left: 1200, right: 1270, width: 70, height: 40 }, pop, view);
  assert.equal(where.mode, 'float');
  assert.equal(where.side, 'below');
  assert.equal(where.top, 74);
  assert.equal(where.left, view.width - pop.width - 16);
});

test('si no cabe debajo, va encima', () => {
  const where = placement({ top: 600, bottom: 700, left: 100, right: 400, width: 300, height: 100 }, pop, view);
  assert.equal(where.side, 'above');
  assert.equal(where.top, 600 - 14 - pop.height);
});

test('sin elemento se centra; en móvil es una hoja que evita tapar el elemento', () => {
  assert.deepEqual(placement(null, pop, view), { mode: 'center' });
  const phone = { width: 390, height: 800 };
  assert.deepEqual(placement({ top: 40, bottom: 90, left: 0, right: 390, width: 390, height: 50 }, pop, phone), { mode: 'sheet', side: 'bottom' });
  assert.deepEqual(placement({ top: 740, bottom: 800, left: 0, right: 390, width: 390, height: 60 }, pop, phone), { mode: 'sheet', side: 'top' });
});

test('se recuerda por versión y sin almacenamiento no rompe', () => {
  const data = new Map();
  const win = { localStorage: { getItem: key => data.get(key) ?? null, setItem: (key, value) => data.set(key, value) } };
  assert.equal(tourSeen(win), false);
  data.set(TOUR_KEY, TOUR_VERSION);
  assert.equal(tourSeen(win), true);
  const blocked = { get localStorage() { throw new Error('bloqueado'); } };
  assert.equal(tourSeen(blocked), false);
});

test('reutiliza componentes existentes y no lleva estilos en línea', () => {
  const source = readFileSync(new URL('./tour.js', import.meta.url), 'utf8');
  for (const cls of ['cyber-card', 'cyber-badge', 'cyber-progress', 'primary-button', 'cyber-btn']) assert.ok(source.includes(cls), cls);
  assert.ok(!source.includes('style='));
  assert.ok(!source.includes('<style'));
});
