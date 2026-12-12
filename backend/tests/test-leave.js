// Test del motor RoyalBet: salidas de mesa en TODOS los estados.
// Verifica que leave()/action()/startHand()/reconnectPlayer() no lanzan
// excepciones ni dejan timers colgando cuando los jugadores se van.
// Uso: node /home/z/my-project/scripts/test-leave.js
const PokerTable = require('/home/z/my-project/analysis/RoyalBet-work/backend/pokerGame');

const fakeIO = { to: () => ({ emit: () => {} }), emit: () => {} };
const mkTable = (opts = {}) => new PokerTable(fakeIO, {
  smallBlind: 5, bigBlind: 10, maxPlayers: 9, tableId: 'test', isPractice: true, ...opts
});

let failures = 0;
function scenario(name, fn) {
  try {
    fn();
    console.log('✓', name);
  } catch (err) {
    failures++;
    console.error('✗', name, '→', err.message);
  }
}

scenario('S1 · leave EN TURNO con mano activa (heads-up)', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  if (t.phase !== 'preflop') throw new Error('la mano no arrancó');
  const r = t.leave(t.currentTurn, true, null);
  if (!r.ok) throw new Error(r.error);
  if (t.phase !== 'waiting') throw new Error('la mano no se limpió: ' + t.phase);
});

scenario('S2 · los DOS se van → mesa vacía, sin timers vivos', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  t.leave('s1', true, null);
  const r = t.leave('s2', true, null);
  if (!r.ok) throw new Error(r.error);
  if (!t.seats.every(s => s === null)) throw new Error('quedan sillas ocupadas');
  if (t.phase !== 'waiting') throw new Error('fase incorrecta: ' + t.phase);
  if (t.turnTimeout || t.nextHandTimeout) throw new Error('timers siguen vivos');
});

scenario('S3 · leave de quien NO está sentado', () => {
  const t = mkTable();
  const r = t.leave('fantasma', true, null);
  if (r.ok) throw new Error('aceptó un leave fantasma');
});

scenario('S4 · acción de un jugador YA RETIRADO', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  const who = t.currentTurn;
  t.leave(who, true, null);
  const r = t.action(who, 'call', 0);
  if (r.ok) throw new Error('aceptó acción de un retirado');
});

scenario('S5 · showdown (fold) + leave durante el showdown', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  t.action(t.currentTurn, 'fold');
  if (t.phase !== 'showdown') throw new Error('no llegó a showdown: ' + t.phase);
  const other = t.seats.find(p => p !== null);
  const r = t.leave(other.socketId, true, null);
  if (!r.ok) throw new Error(r.error);
});

scenario('S6 · startHand con 1 solo jugador (no cuelga, rechaza)', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  const r = t.startHand();
  if (r.ok) throw new Error('arrancó mano con 1 jugador');
});

scenario('S7 · reconnect de un jugador retirado', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  t.leave('s1', true, null);
  const r = t.reconnectPlayer('s9', 1);
  if (r.ok) throw new Error('reconectó a un retirado');
});

scenario('S8 · leave de un ESPECTADOR (sin silla) en mesa activa', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  const r = t.leave('espectador-socket', true, null);
  if (r.ok) throw new Error('aceptó leave de espectador');
  if (t.phase !== 'preflop') throw new Error('la mano se rompió: ' + t.phase);
});

scenario('S9 · ida y vuelta: 2 entran, 2 salen, 2 vuelven a entrar', () => {
  const t = mkTable();
  t.seat('s1', 1, 'A', 400, 0);
  t.seat('s2', 2, 'B', 400, 1);
  t.leave('s1', true, null);
  t.leave('s2', true, null);
  const r1 = t.seat('s3', 1, 'A', 400, 2);
  const r2 = t.seat('s4', 2, 'B', 400, 5);
  if (!r1.ok || !r2.ok) throw new Error('no se pudo volver a sentar');
  if (t.phase !== 'preflop') throw new Error('la nueva mano no arrancó: ' + t.phase);
});

setTimeout(() => {
  if (failures) {
    console.error(`\n${failures} escenario(s) FALLARON`);
    process.exit(1);
  }
  console.log('\nTodos los escenarios OK — el motor no lanza ni cuelga con salidas de mesa');
  process.exit(0);
}, 1500);
