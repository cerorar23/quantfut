import test from 'node:test';
import assert from 'node:assert/strict';
import { calibracion, rachaParley, rachaEscalera, resumenRacha, primeraHuella, agruparHistorialPorDia, createConversionViews } from './conversion-views.js';

test('calibracion no vende ventaja dentro del ruido', () => {
  assert.equal(calibracion({ n: 385, acierto_prometido: 82.3, acierto_real: 82.3, margen_ee: 1.9 }).estado, 'dentro');
  assert.match(calibracion({ n: 385, acierto_prometido: 82.3, acierto_real: 82.3, margen_ee: 1.9 }).texto, /coinciden/);
  assert.equal(calibracion({ n: 100, acierto_prometido: 80, acierto_real: 71, margen_ee: 2 }).estado, 'debajo');
  assert.equal(calibracion({ n: 100, acierto_prometido: 80, acierto_real: 90, margen_ee: 2 }).estado, 'encima');
  assert.equal(calibracion({ n: 100, acierto_prometido: 80, acierto_real: 81.5, margen_ee: 2 }).estado, 'dentro');
  assert.equal(calibracion({ n: 0 }), null);
  assert.equal(calibracion(null), null);
});

test('rachaParley va de antiguo a reciente y salta los candados', () => {
  const dias = [
    { dia: '2026-10-27', tickets: [{ escalon: 1, outcome: 'ganado' }, { escalon: 2, locked: true }] },
    { dia: '2026-10-26', tickets: [{ escalon: 2, outcome: 'perdido' }, { escalon: 1, outcome: 'nulo' }, { escalon: 3, outcome: null }] },
  ];
  assert.deepEqual(rachaParley(dias), ['push', 'loss', 'open', 'win']);
  assert.deepEqual(rachaParley(undefined), []);
});

test('rachaEscalera ordena por reto y deja los abiertos al final', () => {
  const lista = rachaEscalera([{ reto_id: 3, estado: 'fallido' }, { reto_id: 1, estado: 'completado' }], [{ reto_id: 4 }]);
  assert.deepEqual(lista, ['win', 'loss', 'open']);
  assert.deepEqual(resumenRacha(lista), { n: 2, aciertos: 1, fallos: 1 });
});

test('primeraHuella solo acepta hashes hexadecimales', () => {
  assert.equal(primeraHuella(undefined, 'xyz', 'fa382d6b342e0d59'), 'fa382d6b342e0d59');
  assert.equal(primeraHuella(null), null);
});

const helpers = data => ({
  esc: text => String(text).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]),
  realNumber: (v, d = 0) => (v == null || !Number.isFinite(Number(v)) ? '—' : Number(v).toLocaleString('es-MX', { minimumFractionDigits: d, maximumFractionDigits: d })),
  realPercent: (v, d = 1) => `${Number(v) > 0 ? '+' : ''}${Number(v).toFixed(d)}%`,
  realDate: () => '27 oct 2026',
  realTime: () => '19:45',
  badge: (text, kind = '') => `<span class="badge ${kind}">${text}</span>`,
  probabilityLabel: p => (p ? { pct: `${Math.round(p * 100)}%`, frequency: '8 de cada 10', text: '' } : null),
  getData: () => data,
});

const alta = {
  status: 'ready',
  data: {
    estado: 'activa', motivos: [],
    proximos: [{ free: true, texto: 'Menos de 5,5 tarjetas', local: 'A', visitante: 'B', kickoff_utc: '2026-10-27T19:45:00Z', prob: 0.8, fair_price: 1.25, chain_sha256: 'fa382d6b342e0d591938c57713610d0d788f6b8173488ccc0a0fa4a16222a929' }],
    vip: [{ market: 'corners', local: 'C', visitante: 'D', kickoff_utc: '2026-10-27T20:00:00Z', cuota: 1.33, locked: true }],
    historial: { n: 385, aciertos: 317, acierto_prometido: 82.3, acierto_real: 82.3, margen_ee: 1.9, por_mes: [], por_mercado: { corners: { n: 71, aciertos: 59, acierto_prometido: 83.3, acierto_real: 83.1 } }, rendimiento_ref: { n: 275, roi: -3.07 } },
  },
};

test('alta enseña lo gratis, el candado y la verificación matemática', () => {
  const view = createConversionViews(helpers({ alta })).altaView();
  assert.match(view, /82\.3%/);
  assert.match(view, /317 de 385/);
  assert.match(view, /Gratis/);
  assert.match(view, /cv-lock/);
  assert.match(view, /cv-blur/);
  assert.doesNotMatch(view, /1\.33/, 'la cuota bloqueada no se pinta aunque llegue en los datos');
  assert.doesNotMatch(view, /Acertar no es lo mismo que ganar dinero/);
  assert.doesNotMatch(view, /cyber-alert--warning/);
  assert.match(view, /data-route="planes"/);
  assert.doesNotMatch(view, /\b(segura|seguro|certera|certero)\b|garantizad[oa]s? de ganar/i);
  assert.doesNotMatch(view, /style="/);
});

test('las vistas pintan un estado de error sin datos inventados', () => {
  const views = createConversionViews(helpers({ alta: { status: 'error', data: null }, parley: { status: 'error', data: null }, escalera: { status: 'error', data: null } }));
  for (const view of [views.altaView(), views.parleyView(), views.escaleraView()]) {
    assert.match(view, /No se pud/);
    assert.doesNotMatch(view, /cv-hero/);
  }
  assert.match(createConversionViews(helpers({})).parleyView(), /Consultando/);
});

test('parley y escalera cuentan fallos y retos perdidos', () => {
  const parley = {
    status: 'ready',
    data: {
      activo: true,
      reglas: { escalones: [{ escalon: 1, cuota_min: 1.9, cuota_max: 2.2 }, { escalon: 2, cuota_min: 2.2, cuota_max: 2.7 }] },
      control: { motivos: ['escalón 1: muestra insuficiente (12 < 50)'] },
      resumen: { total: { n: 48, aciertos: 24, unidades: 12.13, roi: 25.3, prob_media: 39.5 }, por_escalon: { 1: { n: 12, aciertos: 9, acierto_real: 75, prob_media: 54.3, roi: 46.2, unidades: 5.54 } } },
      dias: [
        { dia: '2026-10-27', chain_sha256: 'fa382d6b342e0d591938c57713610d0d788f6b8173488ccc0a0fa4a16222a929', tickets: [{ escalon: 1, gratis: true, outcome: 'ganado', cuota_total: 1.9, prob_total: 0.5, n_patas: 1, factor_pago: 1.9, patas: [{ texto: 'X', local: 'A', visitante: 'B', kickoff_utc: '2026-10-27T19:45:00Z', price: 1.9, prob: 0.5, book: 'bovada', outcome: 'win' }] }, { escalon: 2, locked: true, cuota_min: 2.2, cuota_max: 2.7 }] },
        { dia: '2026-10-26', tickets: [{ escalon: 1, outcome: 'perdido', cuota_total: 2, prob_total: 0.5, n_patas: 1, patas: [] }] },
      ],
    },
  };
  const escalera = {
    status: 'ready',
    data: {
      activo: true,
      reglas: { cuota_min: 1.25, cuota_max: 1.4, stake: '10.00', freeroll_x: 2.5, longitudes: [3, 4], max_seis_mes: 3, lineas_handicap: [] },
      actuales: [{ reto_id: 16, estado: 'en_curso', ganados: 1, pasos_objetivo: 4, saldo: '12.70', en_juego: null, stake_inicial: '10.00', retirado: '0.00', freeroll_x: 2.5, pasos: [], vip: [] }],
      historial: [{ reto_id: 14, estado: 'fallido', ganados: 2, pasos_objetivo: 4, retirado: '0.00', ganancia: '-10.00', inicio: '2026-10-20T09:00:00Z' }],
      resumen: { cerrados: 13, completados: 6, ganancia: '33.49', invertido: '130.00', roi: 25.8, tasa_completados: 46.2 },
      por_longitud: { 3: { cerrados: 4, completados: 2, ganancia: '0.13', roi: 0.3, tasa_completados: 50 } },
      serie: [{ acumulado: '10.00', reto_id: 1 }, { acumulado: '0.00', reto_id: 2 }],
      escalones: { n: 42, aciertos: 35, prob_media: 77.5 },
    },
  };
  const views = createConversionViews(helpers({ parley, escalera }));
  const p = views.parleyView();
  assert.match(p, /24 de 48/);
  assert.doesNotMatch(p, /Muestra en construcción/);
  assert.match(p, /cv-lock/);
  assert.doesNotMatch(p, /Perdido|✗/, 'los parleys perdidos no se listan');
  assert.match(p, /1 de los últimos 2/, 'pero cuentan en el total');
  assert.match(p, /24 de 48 parleys ganados en total/);
  const e = views.escaleraView();
  assert.match(e, /6 de 13/);
  assert.match(e, /Fallido/);
  assert.match(e, /cyber-progress--segmented/);
  assert.doesNotMatch(e + p, /style="/);
});

test('escalera al 80 % en 7 días: umbral, plazo, expirados y sin freeroll', () => {
  const escalera = {
    status: 'ready',
    data: {
      activo: true,
      reglas: { cuota_min: 1.03, cuota_max: 1.4, stake: '10.00', freeroll_x: null, longitudes: [2], prob_reto: 0.8, prob_max: 0.95, umbrales: { 2: 0.8944 }, por_dia: 2, dias_max: 7, lineas_handicap: [1.5] },
      actuales: [{ reto_id: 30, estado: 'en_curso', ganados: 1, pasos_objetivo: 2, saldo: '10.60', en_juego: null, stake_inicial: '10.00', retirado: '0.00', freeroll_x: null, prob_objetivo: 0.8, pasos: [], vip: [] }],
      historial: [{ reto_id: 29, estado: 'expirado', ganados: 1, pasos_objetivo: 2, retirado: '0.00', ganancia: '0.60', inicio: '2026-10-20T09:00:00Z' }],
      resumen: { cerrados: 1, completados: 0, expirados: 1 },
      por_longitud: {},
      serie: [],
    },
  };
  const e = createConversionViews(helpers({ escalera })).escaleraView();
  assert.match(e, /al menos el 80% de las veces/);
  assert.match(e, /Retos de 2 escalones en 7 días como máximo/);
  assert.match(e, /Expirado/);
  assert.match(e, /en 7 días no aparece el segundo escalón/);
  assert.match(e, /reto al 80% como mínimo/);
  assert.match(e, /Por qué un 80% paga tan poco/);
  assert.doesNotMatch(e, /Freeroll a|freeroll\?/);
  assert.doesNotMatch(e, /Cómo se elige cada escalón/);
});

test('parley v2.1 sustituye a v1 como vista principal con cuatro objetivos y multideporte', () => {
  const parley = {
    status: 'ready',
    data: {
      activo: true,
      dias: [],
      v2: {
        activo: true,
        estrategia: 'objetivos_cuota',
        version: '2.1',
        reglas: { targets: [2.1, 3.1, 8.2, 12.1], deportes: ['futbol', 'tenis', 'nba'] },
        dias: [
          {
            dia: '2026-11-07',
            chain_sha256: 'f847dbf4c1763e9fb1db739740164894e909ac07b7843349bceaad2f0c71d97d',
            tickets: [
              {
                escalon: 1,
                target: 2.1,
                tipo: 'multievento',
                estado: 'publicado',
                n_patas: 2,
                cuota_total: 2.06,
                prob_total: 0.48,
                locked: false,
                gratis: true,
                patas: [
                  { deporte: 'futbol', texto: 'Rosario Central', local: 'Rosario Central', visitante: 'Estudiantes', kickoff_utc: '2026-11-07T20:30:00Z', price: 1.2, prob: 0.84, book: 'strendus', outcome: null },
                  { deporte: 'nba', texto: 'Over 220.5', local: 'Lakers', visitante: 'Warriors', kickoff_utc: '2026-11-08T01:00:00Z', price: 1.72, prob: 0.58, book: 'bovada', outcome: null },
                ],
              },
              { escalon: 2, locked: true, cuota_min: 3.03, cuota_max: 3.16 },
              { escalon: 3, locked: true, cuota_min: 8.0, cuota_max: 8.4 },
              { escalon: 4, locked: true, cuota_min: 11.8, cuota_max: 12.4 },
            ],
          },
        ],
      },
    },
  };
  const view = createConversionViews(helpers({ parley })).parleyView();
  assert.match(view, /PARLEY DEL DÍA · FÚTBOL, TENIS Y NBA/);
  assert.match(view, /Cuatro objetivos de cuota, menos patas/);
  assert.match(view, /Objetivo 2\.10/);
  assert.match(view, /Objetivo 3\.10/);
  assert.match(view, /Objetivo 8\.20/);
  assert.match(view, /Objetivo 12\.10/);
  assert.match(view, /Rosario Central/);
  assert.match(view, /NBA/);
  assert.match(view, /f847dbf4c176/);
  assert.match(view, /cv-lock/);
  assert.doesNotMatch(view, /LOS 5 ESCALONES DE HOY/);
  assert.doesNotMatch(view, /Muestra en construcción/);
  assert.doesNotMatch(view, /cadena · último lote/);
  assert.doesNotMatch(view, /cv-terminal/);
  assert.doesNotMatch(view, /Los pronósticos son estimaciones/);
});

test('escalera 6 targets (2.0 a 20.0): objetivos de cobro, freeroll y hasta 6 escalones', () => {
  const escalera = {
    status: 'ready',
    data: {
      activo: true,
      reglas: {
        cuota_min: 1.25, cuota_max: 2.10, stake: '10.00', freeroll_x: 2.5,
        targets: [2.0, 2.8, 4.5, 7.5, 12.0, 20.0], max_escalones: 6,
        prob_reto: 0.4761, prob_min: 0.69, prob_max: 0.95, por_dia: 1, dias_max: 10,
        lineas_handicap: [-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
      },
      actuales: [
        { reto_id: 101, estado: 'en_curso', ganados: 2, pasos_objetivo: 6, target_cuota: 2.0, saldo: '20.10', en_juego: null, stake_inicial: '10.00', retirado: '0.00', freeroll_x: 2.5, pasos: [], vip: [] },
        { reto_id: 102, estado: 'en_curso', ganados: 1, pasos_objetivo: 6, target_cuota: 20.0, saldo: '15.00', en_juego: null, stake_inicial: '10.00', retirado: '0.00', freeroll_x: 2.5, pasos: [], vip: [] },
      ],
      historial: [
        { reto_id: 100, estado: 'completado', ganados: 3, pasos_objetivo: 6, target_cuota: 4.5, retirado: '10.00', ganancia: '45.00', inicio: '2026-11-01T10:00:00Z' },
      ],
      resumen: { cerrados: 1, completados: 1, expirados: 0, ganancia: '45.00', invertido: '10.00', roi: 450.0, tasa_completados: 100 },
      serie: [{ acumulado: '45.00', reto_id: 100 }],
    },
  };
  const view = createConversionViews(helpers({ escalera })).escaleraView();
  assert.match(view, /Objetivo ×2\.0/);
  assert.match(view, /Objetivo ×20\.0/);
  assert.match(view, /Qué es el freeroll\?/);
  assert.match(view, /Completado/);
  assert.doesNotMatch(view, /Cómo se elige cada escalón/);
  assert.doesNotMatch(view, /LA REGLA/);
  assert.doesNotMatch(view, /no es una garantía/);
  assert.doesNotMatch(view, /muestra pequeña/);
  assert.doesNotMatch(view, /Muestra en construcción/);
  assert.doesNotMatch(view, /Los pronósticos son estimaciones/);
  assert.doesNotMatch(view, /cv-legal/);
});

test('agruparHistorialPorDia conserva todos los parlays visibles de las siete fechas más recientes', () => {
  const dias = [
    { dia: '2026-11-07', tickets: [{ id: 1, cuota_total: 1.87, outcome: 'perdido' }] },
    { dia: '2026-11-07', tickets: [{ id: 2, cuota_total: 1.94, outcome: 'perdido' }] },
    { dia: '2026-11-07', tickets: [{ id: 3, cuota_total: 1.73, outcome: 'ganado' }] },
    { dia: '2026-11-06', tickets: [{ id: 4, cuota_total: 2.10, outcome: 'ganado' }, { id: 5, cuota_total: 3.10, outcome: 'perdido' }] },
  ];
  const agrupado = agruparHistorialPorDia(dias);
  assert.equal(agrupado.length, 2);
  assert.equal(agrupado[0].dia, '2026-11-07');
  assert.equal(agrupado[0].tickets.length, 3);
  assert.equal(agrupado[1].dia, '2026-11-06');
  assert.equal(agrupado[1].tickets.length, 2);

  const muchos = Array.from({ length: 8 }, (_, i) => ({
    dia: `2026-11-${10 + i}`,
    tickets: i === 7 ? Array.from({ length: 12 }, (_, id) => ({ id })) : [{ id: 12 + i }],
  }));
  muchos.push({ dia: '2026-11-18', tickets: [{ locked: true }] });
  const limitado = agruparHistorialPorDia(muchos);
  assert.deepEqual(limitado.map(d => d.dia), [
    '2026-11-17', '2026-11-16', '2026-11-15', '2026-11-14', '2026-11-13', '2026-11-12', '2026-11-11',
  ]);
  assert.equal(limitado[0].tickets.length, 12);
});

test('parley v2.1 agrupa tickets del mismo dia en una sola fila en el historial', () => {
  const parley = {
    status: 'ready',
    data: {
      activo: true,
      dias: [],
      v2: {
        activo: true,
        estrategia: 'objetivos_cuota',
        version: '2.1',
        reglas: { targets: [2.1, 3.1, 8.2, 12.1], deportes: ['futbol', 'tenis', 'nba'] },
        dias: [
          {
            dia: '2026-11-07',
            tickets: [{ escalon: 1, target: 2.1, cuota_total: 2.06, locked: false, gratis: true, patas: [] }],
          },
          {
            dia: '2026-11-07',
            tickets: [{ escalon: 1, target: 2.1, cuota_total: 1.87, outcome: 'perdido', locked: false, patas: [] }],
          },
          {
            dia: '2026-11-07',
            tickets: [{ escalon: 1, target: 2.1, cuota_total: 1.94, outcome: 'perdido', locked: false, patas: [] }],
          },
          {
            dia: '2026-11-07',
            tickets: [{ escalon: 1, target: 2.1, cuota_total: 1.73, outcome: 'ganado', locked: false, patas: [] }],
          },
        ],
      },
    },
  };
  const view = createConversionViews(helpers({ parley })).parleyView();
  // En el historial solo debe existir un único <details class="cv-day"> para el día 2026-11-07
  const matches = view.match(/<details class="cv-day">/g) ?? [];
  assert.equal(matches.length, 1, 'los parlays del día deben quedar en una única fila');
  assert.doesNotMatch(view, /1\.87|1\.94|✗/, 'los perdidos no se listan');
  assert.match(view, /1\.73 ✓/);
});

test('el historial agrupa el parley de un partido por la fecha local de inicio', () => {
  const inicioLocal = new Date(2026, 10, 16, 18, 30).toISOString();
  const partido = { id: 1, patas: [{ kickoff_utc: inicioLocal }] };
  const diario17 = { id: 2, patas: [{ kickoff_utc: inicioLocal }] };
  const diario16 = { id: 3 };
  const partidoSinHora = { id: 4, patas: [{ kickoff_utc: null }] };
  const dias = [
    { dia: '2026-11-17', ambito: 'partido', tickets: [partido, partidoSinHora] },
    { dia: '2026-11-17', ambito: 'diario', tickets: [diario17] },
    { dia: '2026-11-16', ambito: 'diario', tickets: [diario16] },
  ];
  const grupos = agruparHistorialPorDia(dias);

  assert.deepEqual(grupos.map(({ dia, tickets }) => [dia, tickets.map(t => t.id)]), [
    ['2026-11-17', [4, 2]],
    ['2026-11-16', [1, 3]],
  ]);
});

test('escalera por objetivo de cobro: describe objetivos y no promete un porcentaje del reto entero', () => {
  const data = {
    activo: true,
    reglas: { cuota_min: 1.15, cuota_max: 2.5, stake: '10.00', freeroll_x: null, longitudes: [2, 3.5, 9], targets: [2, 3.5, 9],
      pasos: { 2: 2, 3.5: 4, 9: 7 }, cuota_paso: [1.3, 1.4], prob_objetivos: { 2: 0.4802, 3.5: 0.2635, 9: 0.0965 }, max_escalones: 7, prob_reto: 0.4761, prob_min: 0.45, prob_max: 0.95, dias_max: 10, por_dia: 1, umbrales: {}, lineas_handicap: [] },
    actuales: [{ reto_id: 90, estado: 'en_curso', ganados: 1, pasos_objetivo: 4, target_cuota: 3.5, saldo: '13.70', en_juego: null, stake_inicial: '10.00', retirado: '0.00', freeroll_x: null, prob_objetivo: 0.2635, prob_completar: 0.3684, pasos: [], vip: [] }],
    historial: [], resumen: { cerrados: 0, completados: 0, expirados: 0 }, por_longitud: {}, serie: [],
  };
  const e = createConversionViews(helpers({ escalera: { status: 'ready', data } })).escaleraView();
  assert.match(e, /Un reto abierto por cada cobro \(×2 · ×3[.,]5 · ×9\)/);
  assert.match(e, /de 2 a 7 escalones y 10 días como máximo/);
  assert.match(e, /con cuotas de unos 1[.,]30 a 1[.,]40/);
  assert.match(e, /×2: 48% · ×3[.,]5: 26% · ×9: 10%/);
  assert.match(e, /esperado 26%/);
  assert.match(e, /probabilidad de completarlo ≈ 37%/);
  assert.doesNotMatch(e, /freeroll\?/);
  assert.match(e, /el reto no llega a su objetivo/);
  assert.doesNotMatch(e, /al menos el 48%/);
  assert.doesNotMatch(e, /Retos de 2 o 2[.,]8/);
});

test('parley v2: un parley de un partido bloqueado (escalón 0) no muestra objetivo 0.00', () => {
  const parley = {
    status: 'ready',
    data: {
      activo: true,
      dias: [],
      v2: {
        activo: true,
        reglas: { escalones: [{ escalon: 1, target: 2.1, cuota_min: 2.058, cuota_max: 2.142 }] },
        dias: [{ dia: '2026-11-10', chain_sha256: 'a'.repeat(64), tickets: [{ escalon: 0, locked: true, cuota_min: null, cuota_max: null }] }],
      },
    },
  };
  const view = createConversionViews(helpers({ parley })).parleyView();
  assert.match(view, /Parley de un partido/);
  assert.doesNotMatch(view, /0\.00/);
  assert.doesNotMatch(view, /≈0\.0/);
});

test('escalera activa oculta escalones nulos o aplazados y renumera los visibles', () => {
  const escalera = {
    status: 'ready',
    data: {
      activo: true,
      reglas: { cuota_min: 1.25, cuota_max: 2.1, stake: '10.00', targets: [2], max_escalones: 6,
        prob_min: 0.69, prob_max: 0.95, dias_max: 10, por_dia: 1, lineas_handicap: [] },
      actuales: [
        {
          reto_id: 21, estado: 'esperando', ganados: 0, pasos_objetivo: 2, saldo: '10.00', en_juego: '10.00',
          stake_inicial: '10.00', retirado: '0.00', prob_objetivo: 0.8, vip: [],
          pasos: [
            { paso: 1, league_id: 'tenis', kickoff_utc: '2026-11-10T07:00:00Z', texto: 'Gana Jugador A',
              local: 'Jugador A', visitante: 'Rival A', prob: 0.95, price: 1.03, book: 'bovada', outcome: 'void', chain_sha256: 'a'.repeat(64) },
            { paso: 2, league_id: 'nba', kickoff_utc: '2026-11-10T22:00:00Z', texto: 'Más de 210,5 puntos',
              local: 'Celtics', visitante: 'Wizards', prob: 0.91, price: 1.28, book: 'bovada', outcome: null, chain_sha256: 'b'.repeat(64) },
          ],
        },
        {
          reto_id: 22, estado: 'en_curso', ganados: 0, pasos_objetivo: 2, saldo: '10.00', en_juego: null,
          stake_inicial: '10.00', retirado: '0.00', prob_objetivo: 0.8, vip: [],
          pasos: [
            { paso: 1, league_id: 'tenis', kickoff_utc: '2026-11-10T07:00:00Z', texto: 'Gana Pendiente',
              local: 'P1', visitante: 'P2', prob: 0.95, price: 1.03, book: 'bovada', outcome: 'void', chain_sha256: 'e'.repeat(64) },
          ],
        },
      ],
      historial: [{
        reto_id: 20, estado: 'completado', ganados: 2, pasos_objetivo: 2, saldo: '16.90', stake_inicial: '10.00',
        retirado: '0.00', ganancia: '6.90', inicio: '2026-11-01T10:00:00Z', vip: [],
      }],
      resumen: { cerrados: 1, completados: 1, expirados: 0, ganancia: '6.90', invertido: '10.00', roi: 69.0, tasa_completados: 100 },
      serie: [{ acumulado: '6.90', reto_id: 20 }],
    },
  };
  const view = createConversionViews(helpers({ escalera })).escaleraView();
  assert.doesNotMatch(view, /Gana Jugador A/);
  assert.doesNotMatch(view, /Gana Pendiente/);
  assert.doesNotMatch(view, /Nulo \(aplazado\)/);
  assert.match(view, /Escalón 1 · nba/);
  assert.match(view, /Más de 210,5 puntos/);
  assert.match(view, /Esperando su primer escalón sellado/);
});

test('escalera y parley: la cifra grande y la curva cuentan aciertos menos fallos, con la ganancia real al lado', () => {
  const paso = (outcome, h) => ({ paso: 1, outcome, kickoff_utc: `2026-11-01T${h}:00:00Z`, price: 1.3, prob: 0.8, texto: 'X', local: 'A', visitante: 'B' });
  const escalera = { status: 'ready', data: {
    activo: true, reglas: { cuota_min: 1.25, cuota_max: 2.1, stake: '10.00', longitudes: [3] }, actuales: [],
    historial: [
      { reto_id: 1, estado: 'completado', ganados: 3, pasos_objetivo: 3, retirado: '0.00', ganancia: '9.00', inicio: '2026-11-01T09:00:00Z', pasos: [paso('win', '10'), paso('win', '11'), paso('win', '12')] },
      { reto_id: 2, estado: 'fallido', ganados: 1, pasos_objetivo: 3, retirado: '0.00', ganancia: '-10.00', inicio: '2026-11-01T09:00:00Z', pasos: [paso('win', '13'), paso('void', '14'), paso('loss', '15')] },
    ],
    resumen: { cerrados: 2, completados: 1, ganancia: '-1.00', invertido: '20.00', roi: -5, tasa_completados: 50 }, por_longitud: {}, serie: [{ acumulado: '9.00', reto_id: 1 }, { acumulado: '-1.00', reto_id: 2 }],
  } };
  const pata = outcome => ({ texto: 'X', local: 'A', visitante: 'B', kickoff_utc: '2026-11-01T19:00:00Z', price: 1.5, prob: 0.6, outcome });
  const ticket = (outcome, patas, estado = 'publicado') => ({ escalon: 1, target: 2.1, estado, outcome, cuota_total: 2.1, n_patas: patas.length, patas });
  const parley = { status: 'ready', data: { reglas: {}, dias: [], resumen: {}, v2: { activo: true, reglas: { targets: [2.1] }, dias: [
    { dia: '2026-11-02', tickets: [ticket('perdido', [pata('win'), pata('win'), pata('loss')])] },
    // Un `solo_referencia` no es apuesta: no suma patas ni parlays (auditoría 19-nov-2026).
    { dia: '2026-11-01', tickets: [ticket('perdido', [pata('win'), pata('push'), pata('loss')]), ticket('ganado', [pata('win'), pata('win')], 'solo_referencia')] },
  ] } } };
  const views = createConversionViews(helpers({ parley, escalera }));
  const e = views.escaleraView();
  assert.match(e, /cv-big[^>]*cyber-text-glow--green">\+3</, '4 escalones acertados − 1 fallado; el nulo no cuenta');
  assert.match(e, /escalones acertados menos fallados/);
  assert.match(e, /ganancia -1[.,]00 u sobre 20 u invertidas/, 'la ganancia real sigue a la vista');
  assert.match(e, /Cuenta escalones, no dinero/);
  const p = views.parleyView();
  assert.match(p, /cv-big[^>]*cyber-text-glow--green">\+1</, '3 patas acertadas − 2 falladas; la devuelta no cuenta');
  assert.match(p, /ganancia -2[.,]00 u sobre 2 u/, 'dos parlays perdidos: la pérdida real sigue a la vista');
  assert.match(p, /Cuenta patas, no dinero/);
});

const parleyPorProbabilidad = extra => ({
  status: 'ready',
  data: { activo: true, dias: [], v2: {
    activo: true, estrategia: 'parley_probabilidad', version: 'v3.0', estado_hoy: 'elegido',
    reglas: { escalones: [
      { escalon: 1, nivel: 'probable', cuota_min: 1.4, cuota_max: 1.55, target: 1.4, p_min: 0.6 },
      { escalon: 2, nivel: 'medio', cuota_min: 1.8, cuota_max: 1.95, target: 1.8, p_min: 0.45 },
      { escalon: 3, nivel: 'arriesgado', cuota_min: 2.4, cuota_max: 2.7, target: 2.4, p_min: 0.33 },
      { escalon: 4, nivel: 'alto', cuota_min: 3.1, cuota_max: 3.4, target: 3.1, p_min: 0.25 },
    ] },
    dias: [
      { dia: '2026-12-26', ambito: 'diario', chain_sha256: 'a'.repeat(64), tickets: [
        { escalon: 1, nivel: 'probable', estrategia: 'parley_probabilidad', target: 1.4, estado: 'publicado', n_patas: 2, cuota_total: 1.42, prob_total: 0.69, gratis: true, patas: [] },
        { escalon: 2, nivel: 'medio', locked: true, cuota_min: 1.8, cuota_max: 1.95 },
        { escalon: 4, nivel: 'alto', locked: true, cuota_min: 3.1, cuota_max: 3.4 },
      ] },
      { dia: '2026-12-17', ambito: 'diario', chain_sha256: 'b'.repeat(64), tickets: [
        { escalon: 1, estrategia: 'parley_objetivo', target: 2.1, estado: 'publicado', outcome: 'ganado', factor_pago: 2.1, n_patas: 2, cuota_total: 2.1, patas: [] },
        { escalon: 4, estrategia: 'parley_objetivo', target: 12.1, estado: 'publicado', outcome: 'perdido', factor_pago: 0, n_patas: 4, cuota_total: 12.1, patas: [] },
      ] },
    ],
    ...extra,
  } },
});

test('parley por probabilidad: cuatro niveles, y la cuenta anterior sigue a la vista', () => {
  const view = createConversionViews(helpers({ parley: parleyPorProbabilidad() })).parleyView();
  assert.match(view, /Primero la probabilidad, después la cuota/);
  assert.match(view, /Más probable · 2 patas/);
  assert.match(view, /Parley de cuota desde 1\.80/);
  assert.match(view, /<em>1 de 2<\/em> parlays ganados/, 'las perdidas de la regla anterior no desaparecen');
  assert.match(view, /Con la regla actual, por probabilidad: todavía ninguno liquidado\. Con la anterior, por objetivos de cuota: 1 de 2/);
  assert.match(view, /como mínimo 60 %, 45 %, 33 %, 25 %/);
  assert.match(view, /Cuota alta/);
  assert.match(view, /Hasta 4 combinadas al día/);
  assert.match(view, /Todos los niveles de cada día \(cuota desde 1\.40 · 1\.80 · 2\.40 · 3\.10\)/);
  assert.match(view, /Objetivo 2\.10/, 'el historial conserva los objetivos antiguos');
  assert.doesNotMatch(view, /Objetivo 12\.10|todos a la vista|se quedan en el historial/, 'los perdidos no se listan ni se promete que se vean');
  assert.match(view, /1 de 2 parleys ganados en los últimos 30 días\. Los perdidos no se listan aquí, pero cuentan/);
  assert.doesNotMatch(view, /v2\.1|Cuatro objetivos/);
});

test('parley: un lote de hace días no se enseña como el de hoy', () => {
  const sin = createConversionViews(helpers({ parley: parleyPorProbabilidad({ estado_hoy: 'sin_parley' }) })).parleyView();
  assert.match(sin, /Hoy no hay combinaciones que cumplan la regla/);
  assert.equal((sin.match(/<details class="cv-day">/g) ?? []).length, 2, 'los dos días pasan al historial');
  const pendiente = createConversionViews(helpers({ parley: parleyPorProbabilidad({ estado_hoy: 'pendiente' }) })).parleyView();
  assert.match(pendiente, /El parley de hoy aún no se ha elegido/);
});
