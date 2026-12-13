import { useState, useEffect, useRef, useMemo } from 'react';
import { createPortal } from 'react-dom';
import { io } from 'socket.io-client';
import { API_URL, SOCKET_PRACTICE_URL, SOCKET_REAL_URL } from './config';
import { getSoundPrefs, setSoundPref, subscribeSoundPrefs } from './soundPrefs';

// ============================================================
// 🔥 EVALUADOR DE MANOS PARA EL FRONTEND 🔥
// ============================================================
const VALUE_MAP = { '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14 };
const parseCard = (card) => { const suit = card.slice(-1); const valueStr = card.slice(0, -1); return { value: VALUE_MAP[valueStr], suit, valueStr }; };
// 🔥 REGLAS: evaluate5 con modo 'shortdeck' (Color > Full, Trío > Escalera,
// escalera baja A-6-5-4-3). Igual que el evaluador del backend (pokerEngine.js).
const RANK_NAMES = {
  10: 'Escalera Real', 9: 'Escalera de Color', 8: 'Póker', 7: 'Full House',
  6: 'Color', 5: 'Escalera', 4: 'Trío', 3: 'Doble Pareja', 2: 'Pareja', 1: 'Carta Alta',
};
const RANK_NAMES_SHORTDECK = {
  10: 'Escalera Real', 9: 'Escalera de Color', 8: 'Póker', 7: 'Color',
  6: 'Full House', 5: 'Trío', 4: 'Escalera', 3: 'Doble Pareja', 2: 'Pareja', 1: 'Carta Alta',
};
const evaluate5 = (cards, mode = 'holdem') => {
  const values = cards.map(c => c.value).sort((a, b) => b - a);
  const suits = cards.map(c => c.suit);
  const isFlush = suits.every(s => s === suits[0]);
  const uniqueVals = [...new Set(values)];
  let isStraight = false, straightHigh = 0;
  if (uniqueVals.length === 5) {
    if (uniqueVals[0] - uniqueVals[4] === 4) { isStraight = true; straightHigh = uniqueVals[0]; }
    else if (uniqueVals[0] === 14 && uniqueVals[1] === 5 && uniqueVals[4] === 2) { isStraight = true; straightHigh = 5; }
    else if (mode === 'shortdeck' && uniqueVals[0] === 14 && uniqueVals[1] === 6 && uniqueVals[4] === 3) { isStraight = true; straightHigh = 6; }
  }
  const counts = {}; values.forEach(v => (counts[v] = (counts[v] || 0) + 1));
  const groups = Object.entries(counts).map(([v, c]) => ({ v: Number(v), c })).sort((a, b) => b.c - a.c || b.v - a.v);
  const names = mode === 'shortdeck' ? RANK_NAMES_SHORTDECK : RANK_NAMES;
  const mk = (rank, tiebreak) => ({ rank, tiebreak, name: names[rank] });
  const isRoyal = isFlush && isStraight && straightHigh === 14;
  const isStraightFlush = isFlush && isStraight;
  const isQuads = groups[0].c === 4;
  const isFullHouse = groups[0].c === 3 && groups[1].c === 2;
  const isTrips = groups[0].c === 3;
  const isTwoPair = groups[0].c === 2 && groups[1].c === 2;
  const isPair = groups[0].c === 2;
  if (isRoyal) return mk(10, [14]);
  if (isStraightFlush) return mk(9, [straightHigh]);
  if (isQuads) return mk(8, [groups[0].v, groups[1].v]);
  if (mode === 'shortdeck') {
    if (isFlush) return mk(7, values);
    if (isFullHouse) return mk(6, [groups[0].v, groups[1].v]);
    if (isTrips) return mk(5, [groups[0].v, ...groups.slice(1).map(g => g.v)]);
    if (isStraight) return mk(4, [straightHigh]);
  } else {
    if (isFullHouse) return mk(7, [groups[0].v, groups[1].v]);
    if (isFlush) return mk(6, values);
    if (isStraight) return mk(5, [straightHigh]);
    if (isTrips) return mk(4, [groups[0].v, ...groups.slice(1).map(g => g.v)]);
  }
  if (isTwoPair) return mk(3, [groups[0].v, groups[1].v, groups[2].v]);
  if (isPair) return mk(2, [groups[0].v, ...groups.slice(1).map(g => g.v)]);
  return mk(1, values);
};
const compareHands = (a, b) => {
  if (a.rank !== b.rank) return a.rank - b.rank;
  const len = Math.max(a.tiebreak.length, b.tiebreak.length);
  for (let i = 0; i < len; i++) {
    const av = a.tiebreak[i] || 0, bv = b.tiebreak[i] || 0;
    if (av !== bv) return av - bv;
  }
  return 0;
};
const combinations = (arr, k) => {
  const res = [], combo = [];
  const helper = (start) => {
    if (combo.length === k) { res.push([...combo]); return; }
    for (let i = start; i < arr.length; i++) { combo.push(arr[i]); helper(i + 1); combo.pop(); }
  };
  helper(0);
  return res;
};
const getBestHandFrontend = (holeCards, communityCards, gameType = 'holdem') => {
  if (!holeCards || holeCards.length === 0) return null;
  const community = communityCards || [];
  // 🔥 REGLAS: Omaha usa EXACTAMENTE 2 cartas del jugador + 3 de la mesa;
  // Hold'em/Short Deck mezclan libremente. El ranking de Short Deck es distinto
  // (Color > Full, Trío > Escalera).
  if (gameType === 'omaha' && holeCards.length >= 2 && community.length >= 3) {
    const holeParsed = holeCards.map(parseCard);
    const commParsed = community.map(parseCard);
    let best = null, bestCombo = null;
    for (const h of combinations(holeParsed, 2)) {
      for (const c of combinations(commParsed, 3)) {
        const e = evaluate5([...h, ...c], 'holdem');
        if (!best || compareHands(e, best) > 0) { best = e; bestCombo = [...h, ...c]; }
      }
    }
    // 🔥 GUÍA DE MANO: devuelve también el NOMBRE de la jugada (p. ej. "Pareja")
    return bestCombo ? { cards: bestCombo.map(c => c.valueStr + c.suit), name: best.name } : null;
  }
  const allCards = [...holeCards, ...community];
  if (allCards.length < 5) return null;
  const mode = gameType === 'shortdeck' ? 'shortdeck' : 'holdem';
  const parsed = allCards.map(parseCard);
  let best = null; let bestCombo = null;
  for (const c of combinations(parsed, 5)) {
    const e = evaluate5(c, mode);
    if (!best || compareHands(e, best) > 0) { best = e; bestCombo = c; }
  }
  return bestCombo ? { cards: bestCombo.map(c => c.valueStr + c.suit), name: best.name } : null;
};

// ============================================================
// 🔥 MOTOR DE SONIDO SINTETIZADO (Web Audio API) 🔥
// ============================================================
const createSoundEngine = () => {
  let ctx = null;
  let masterVolume = 1;
  const getCtx = () => {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
    }
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    return ctx;
  };
  const tone = (freq, dur, type = 'sine', vol = 0.08, delay = 0) => {
    const c = getCtx(); if (!c) return;
    try {
      const osc = c.createOscillator();
      const gain = c.createGain();
      osc.type = type;
      osc.frequency.value = freq;
      const t0 = c.currentTime + delay;
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.exponentialRampToValueAtTime(Math.max(vol * masterVolume, 0.0001), t0 + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(gain); gain.connect(c.destination);
      osc.start(t0); osc.stop(t0 + dur + 0.05);
    } catch (e) {}
  };
  const noise = (dur = 0.12, vol = 0.12) => {
    const c = getCtx(); if (!c) return;
    try {
      const size = Math.floor(c.sampleRate * dur);
      const buffer = c.createBuffer(1, size, c.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < size; i++) data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / size, 2);
      const src = c.createBufferSource(); src.buffer = buffer;
      const filter = c.createBiquadFilter();
      filter.type = 'highpass'; filter.frequency.value = 800;
      const gain = c.createGain(); gain.gain.value = vol * masterVolume;
      src.connect(filter); filter.connect(gain); gain.connect(c.destination);
      src.start();
    } catch (e) {}
  };
  // 🔊 MTT REAL: voces y efectos originales de MTT Sports (/mtt/sounds/*.mp3).
  // Se reproducen con <audio> clonable (varias voces pueden solaparse); si el
  // mp3 falla, cada acción conserva su respaldo sintetizado de abajo.
  const mp3 = (file, vol = 1) => {
    try {
      const c = getCtx();
      const a = new Audio(`${import.meta.env.BASE_URL || '/'}mtt/sounds/${file}`);
      a.volume = Math.min(1, vol * masterVolume);
      a.play().catch(() => {});
      return a;
    } catch (e) {}
    return null;
  };
  return {
    setVolume: (v) => { masterVolume = Math.max(0, Math.min(1, v)); },
    // 🔊 MTT: voces del anunciante (fold / call / check / bet / raise / all-in)
    voiceFold:   () => mp3('voice-fold.mp3', 0.9),
    voiceCall:   () => mp3('voice-call.mp3', 0.9),
    voiceCheck:  () => mp3('voice-check.mp3', 0.9),
    voiceBet:    () => mp3('voice-bet.mp3', 0.9),
    voiceRaise:  () => mp3('voice-raise.mp3', 0.9),
    voiceAllIn:  () => mp3('voice-allin.mp3', 1),
    // 🔊 MTT: silla al sentarse + knockout + victoria (efectos reales)
    sit:         () => mp3('dothit.mp3', 0.8),
    knockout:    () => mp3('knock-out.mp3', 0.9),
    knockedOut:  () => mp3('knocked-out.mp3', 1),
    cardDeal:   () => { noise(0.15, 0.15); tone(1200, 0.05, 'triangle', 0.05); },
    chipBet:    () => { mp3('dothit.mp3', 0.7); tone(2200, 0.04, 'square', 0.05); tone(2600, 0.04, 'square', 0.05, 0.05); tone(2400, 0.05, 'square', 0.04, 0.10); },
    turnAlert:  () => { tone(880, 0.15, 'sine', 0.10); tone(1320, 0.20, 'sine', 0.08, 0.18); },
    win:        () => { mp3('win.mp3', 1); [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => tone(f, 0.35, 'triangle', 0.10, i * 0.10)); },
    lose:       () => { tone(392, 0.25, 'sine', 0.07); tone(261.63, 0.4, 'sine', 0.07, 0.22); },
    fold:       () => { mp3('voice-fold.mp3', 0.9); noise(0.08, 0.10); },
    check:      () => { mp3('voice-check.mp3', 0.9); },
    call:       () => { mp3('voice-call.mp3', 0.9); tone(900, 0.07, 'sine', 0.07); tone(700, 0.08, 'sine', 0.05, 0.07); },
    click:      () => { tone(1000, 0.04, 'square', 0.04); },
    allIn:      () => { mp3('voice-allin.mp3', 1); [400, 500, 600, 700, 800, 900].forEach((f, i) => tone(f, 0.12, 'sawtooth', 0.07, i * 0.04)); },
    levelUp:    () => { [659.25, 783.99, 987.77].forEach((f, i) => tone(f, 0.22, 'triangle', 0.09, i * 0.12)); },
    timeWarn:   () => { tone(1400, 0.06, 'square', 0.07); },
    eliminated: () => { mp3('knocked-out.mp3', 1); [440, 349.23, 261.63].forEach((f, i) => tone(f, 0.3, 'sawtooth', 0.08, i * 0.16)); },
  };
};

// ============================================================
// 💾 HELPERS DE PERSISTENCIA (COMPATIBLES CON Settings.jsx) 💾
// ============================================================
const readRoyalSettings = () => {
  try { return JSON.parse(localStorage.getItem('royalbet_settings') || '{}'); }
  catch { return {}; }
};
const writeRoyalSettings = (updates) => {
  try {
    const current = readRoyalSettings();
    localStorage.setItem('royalbet_settings', JSON.stringify({ ...current, ...updates }));
  } catch {}
};

// ============================================================
// 🎉 COMPONENTE CONFETTI (para cuando ganas el showdown) 🎉
// ============================================================
const Confetti = () => {
  const pieces = useMemo(() => Array.from({ length: 50 }).map((_, i) => ({
    id: i,
    left: Math.random() * 100,
    delay: Math.random() * 0.6,
    duration: 1.6 + Math.random() * 1.6,
    color: ['#fbbf24', '#ef4444', '#00e676', '#3b82f6', '#ec4899', '#f97316'][i % 6],
    rotate: Math.random() * 360,
    size: 6 + Math.random() * 8,
  })), []);
  return (
    <div style={{ position: 'fixed', inset: 0, pointerEvents: 'none', zIndex: 99998, overflow: 'hidden' }}>
      {pieces.map(p => (
        <div
          key={p.id}
          style={{
            position: 'absolute',
            left: `${p.left}%`,
            top: '-20px',
            width: `${p.size}px`,
            height: `${p.size}px`,
            background: p.color,
            borderRadius: '2px',
            animation: `confettiFall ${p.duration}s ease-in ${p.delay}s forwards`,
            transform: `rotate(${p.rotate}deg)`,
          }}
        />
      ))}
    </div>
  );
};

// ============================================================
// 🔥 COMPONENTE PARA DIBUJAR LAS CARTAS CON ANIMACIÓN 3D 🔥
// ============================================================
// 🔥 TIENDA: estilos de cartas comprables (1-3 NTX-20) — visual de las cartas
const CARD_STYLES = {
  clasico:   { name: 'Clásico',       face: 'linear-gradient(135deg, #ffffff 0%, #e0e0e0 100%)', back: 'repeating-linear-gradient(45deg, #1a202c, #1a202c 10px, #2d3748 10px, #2d3748 20px)', border: '#555', textColor: null, glow: 'none' },
  neon:      { name: 'Neón',          face: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)', back: 'repeating-linear-gradient(45deg, #0f172a, #0f172a 10px, #164e63 10px, #164e63 20px)', border: '#22d3ee', textColor: '#22d3ee', glow: '0 0 12px rgba(34,211,238,0.55)' },
  vintage:   { name: 'Vintage',       face: 'linear-gradient(135deg, #f5e6c8 0%, #e3cb9a 100%)', back: 'repeating-linear-gradient(45deg, #4a3728, #4a3728 10px, #6b4f3a 10px, #6b4f3a 20px)', border: '#8b6f47', textColor: null, glow: '0 4px 10px rgba(139,111,71,0.5)' },
  esmeralda: { name: 'Esmeralda',     face: 'linear-gradient(135deg, #ecfdf5 0%, #a7f3d0 100%)', back: 'repeating-linear-gradient(45deg, #022c22, #022c22 10px, #065f46 10px, #065f46 20px)', border: '#10b981', textColor: '#065f46', glow: '0 0 12px rgba(16,185,129,0.45)' },
  dorado:    { name: 'Dorado',        face: 'linear-gradient(135deg, #fffbeb 0%, #fde68a 100%)', back: 'repeating-linear-gradient(45deg, #422006, #422006 10px, #b45309 10px, #b45309 20px)', border: '#f59e0b', textColor: '#b45309', glow: '0 0 14px rgba(245,158,11,0.6)' },
  royal:     { name: 'Real Púrpura',  face: 'linear-gradient(135deg, #faf5ff 0%, #e9d5ff 100%)', back: 'repeating-linear-gradient(45deg, #2e1065, #2e1065 10px, #6d28d9 10px, #6d28d9 20px)', border: '#a855f7', textColor: '#6b21a8', glow: '0 0 14px rgba(168,85,247,0.55)' },
};

// 🔥 TIENDA: estilo activo del jugador (personal, por cuenta; todas las cartas
// de la mesa se dibujan con el estilo equipado en la Tienda)
let ACTIVE_CARD_STYLE = (typeof localStorage !== 'undefined' && localStorage.getItem('royalbet_card_style')) || 'clasico';
const setGlobalCardStyle = (styleKey) => {
  ACTIVE_CARD_STYLE = CARD_STYLES[styleKey] ? styleKey : 'clasico';
  try { localStorage.setItem('royalbet_card_style', ACTIVE_CARD_STYLE); } catch (e) {}
};

const PlayingCard = ({ cardString, width = '100px', height = '140px', style = {}, hidden = false, animate = false, reveal = false, styleKey }) => {
  if (!cardString && !hidden) return null;

  // 🔥 FIX (desborde de cartas): niveles por TAMAÑO NUMÉRICO, no por strings.
  // Antes una carta de 18px/32px/40px no entraba en la lista de tamaños
  // pequeños y recibía tipografía de carta grande → los caracteres se salían.
  const wNum = parseInt(width, 10) || 100;
  const isTiny = wNum <= 20;   // tooltips (18px), rivales en móvil (20px)
  const isSmall = wNum <= 50;  // showdown (32px), mis cartas y comunidad en móvil
  const radius = isTiny ? '2px' : '6px';
  const skin = CARD_STYLES[styleKey || ACTIVE_CARD_STYLE] || CARD_STYLES.clasico;

  let suit = '', rank = '', color = '#111';
  if (cardString) {
    suit = cardString.slice(-1);
    rank = cardString.slice(0, -1);
    if (suit === 's') suit = '♠';
    if (suit === 'h') suit = '♥';
    if (suit === 'd') suit = '♦';
    if (suit === 'c') suit = '♣';
    // 🔥 MTT (capturas 12-dic): cartas coloreadas por PALO — ♣ verde, ♦ azul,
    // ♥ rojo, ♠ negro. Rank GIGANTE abajo-centro y palo arriba-centro.
    const suitColor = { '♠': '#232838', '♥': '#e05252', '♦': '#3b82f6', '♣': '#2e9e4f' }[suit] || '#111';
    color = skin.textColor || suitColor;
  }

  const fontSizeRank = isTiny ? '0.5rem' : (isSmall ? '0.72rem' : '1.3rem');
  const fontSizeSuit = isTiny ? '0.45rem' : (isSmall ? '0.58rem' : '1.05rem');
  const padding = isTiny ? '1px' : (isSmall ? '2px 3px' : '5px 7px');

  // 🔥 MTT REAL: el dorso rojo ornamental de MTT solo reemplaza al estilo
  // "Clásico"; los estilos comprados en la Tienda conservan su diseño.
  const useMttBack = (styleKey || ACTIVE_CARD_STYLE) === 'clasico';
  const backFaceStyle = {
    position: 'absolute', width: '100%', height: '100%',
    backfaceVisibility: 'hidden',
    WebkitBackfaceVisibility: 'hidden',
    transform: 'rotateY(0deg)',
    background: skin.back,
    ...(useMttBack ? {
      backgroundImage: `url(${import.meta.env.BASE_URL || '/'}mtt/img/card-back.png)`,
      backgroundSize: '100% 100%',
      backgroundRepeat: 'no-repeat',
      backgroundColor: 'transparent',
      border: '1px solid rgba(120, 30, 30, 0.9)',
    } : {}),
    borderRadius: radius,
    boxShadow: '0 6px 12px rgba(0,0,0,0.8)',
    display: 'flex', justifyContent: 'center', alignItems: 'center',
  };

  const frontFaceStyle = {
    position: 'absolute', width: '100%', height: '100%',
    backfaceVisibility: 'hidden',
    WebkitBackfaceVisibility: 'hidden',
    transform: 'rotateY(180deg)',
    background: skin.face,
    borderRadius: radius,
    boxShadow: `0 8px 16px rgba(0,0,0,0.7), inset 0 0 0 1px rgba(0,0,0,0.1)${skin.glow !== 'none' ? `, ${skin.glow}` : ''}`,
    border: `1px solid ${skin.border}`,
    display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
    padding,
    fontFamily: '"Arial", sans-serif',
    color,
    userSelect: 'none',
    overflow: 'hidden',
    lineHeight: 0.95,
  };

  const outerStyle = { width, height, ...style };
  const middleStyle = { width: '100%', height: '100%', animation: animate ? 'dealCard 0.4s ease-out forwards' : undefined };
  const flipperStyle = {
    width: '100%', height: '100%',
    position: 'relative',
    transformStyle: 'preserve-3d',
    transform: `perspective(1000px) rotateY(${hidden ? 0 : 180}deg)`,
    animation: reveal ? 'flipReveal 0.6s ease-out both' : undefined,
  };

  return (
    <div style={outerStyle}>
      <div style={middleStyle}>
        <div style={flipperStyle}>
          <div style={backFaceStyle}>
            <div style={{ width: '80%', height: '80%', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '2px' }} />
          </div>
          <div style={frontFaceStyle}>
            {cardString && (
              <>
                {isTiny ? (
                  <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', lineHeight: 1 }}>
                    <span style={{ fontSize: fontSizeRank, fontWeight: '900' }}>{rank}</span>
                    <span style={{ fontSize: fontSizeSuit }}>{suit}</span>
                  </div>
                ) : (
                  /* 🔥 MTT (capturas 12-dic): palo ARRIBA-centro + rank GIGANTE abajo */
                  <>
                    <div style={{ alignSelf: 'center', marginTop: isSmall ? '1px' : '3px', fontSize: isSmall ? '0.85rem' : '1.3rem', lineHeight: 1, opacity: 0.95 }}>{suit}</div>
                    <div style={{ alignSelf: 'center', marginBottom: isSmall ? '1px' : '2px', fontSize: isSmall ? '1.5rem' : '2.4rem', fontWeight: '900', lineHeight: 0.82, letterSpacing: '-1px' }}>{rank}</div>
                  </>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// ============================================================
// 🔥 POT UNIFICADO: marcador del bote con las fichas EN FILA al lado
// (hasta 2 filas de 6 fichas). Reemplaza al par "pill arriba + torre
// de fichas abajo" que se tapaba con las cartas comunitarias.
// ============================================================
const PotDisplay = ({ amount, isMobile }) => {
  // 🔥 MTT: pilas con la ficha REAL de MTT (chip-vector.png) al lado del bote
  const chipCount = Math.min(12, Math.max(1, Math.floor(amount / 10)));
  const rows = [];
  for (let start = 0; start < chipCount; start += 6) {
    rows.push(Array.from({ length: Math.min(6, chipCount - start) }, (_, k) => {
      const i = start + k;
      return (
        <img key={i} src={`${import.meta.env.BASE_URL || '/'}mtt/img/chip-vector.png`} alt=""
          style={{
            width: '15px', height: '15px',
            marginLeft: k > 0 ? '-8px' : '0',
            zIndex: k, position: 'relative',
            filter: 'drop-shadow(0 2px 3px rgba(0,0,0,0.8))',
          }} />
      );
    }));
  }
  return (
    <div style={{
      display: 'flex', alignItems: 'center', gap: isMobile ? '6px' : '10px',
      flexDirection: isMobile ? 'column' : 'row',
      background: 'rgba(22, 24, 30, 0.92)',
      padding: isMobile ? '4px 18px' : '5px 16px',
      borderRadius: isMobile ? '16px' : '18px', border: '1px solid rgba(255,255,255,0.14)',
      boxShadow: '0 4px 10px rgba(0,0,0,0.8)',
    }}>
      {/* 🔥 CLUBGG (refs 4-dic): en móvil el pot es una píldora vertical
          "Bote total / monto" sin fichas dentro; escritorio conserva fichas */}
      {chipCount > 0 && !isMobile && (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '2px' }}>
          {rows.map((row, r) => (
            <div key={r} style={{ display: 'flex', alignItems: 'center' }}>{row}</div>
          ))}
        </div>
      )}
      {/* 🔥 MTT (captura móvil 12-dic): en móvil TAMBIÉN es píldora horizontal "Pot: X" */}
      {isMobile ? (
        <span style={{ color: '#e8eaee', fontWeight: 'bold', fontSize: '1rem', whiteSpace: 'nowrap' }}>Pot: <span style={{ color: '#ffd966' }}>{Number(amount).toFixed(2)}</span></span>
      ) : (
        <span style={{ color: '#e8eaee', fontWeight: 'bold', fontSize: '1.2rem', whiteSpace: 'nowrap' }}>Pot: <span style={{ color: '#ffd966' }}>{Number(amount).toFixed(2)}</span></span>
      )}
    </div>
  );
};

// ============================================================
// 🔥 COMPONENTE VISUAL PARA LAS FICHAS (ESTILO CASINO REAL) 🔥
// ============================================================
const ChipStack = ({ amount, small = false, showLabel = true }) => {
  if (amount <= 0) return null;

  // 🔥 MTT (capturas 12-dic): fichas REALES de MTT (azul/dorada, chip-vector.png)
  // apiladas en línea + UNA píldora oscura con el monto en blanco debajo.
  const chipCount = Math.min(small ? 3 : 4, Math.max(1, Math.round(amount / 50) || 1));
  const chipSize = small ? '18px' : '26px';

  const chips = [];
  for (let i = 0; i < chipCount; i++) {
    chips.push(
      <img key={i} src={`${import.meta.env.BASE_URL || '/'}mtt/img/chip-vector.png`} alt=""
        style={{
          width: chipSize, height: chipSize,
          marginTop: i > 0 ? `-${small ? '12px' : '17px'}` : '0',
          position: 'relative',
          zIndex: i,
          filter: 'drop-shadow(0 3px 4px rgba(0,0,0,0.7))',
        }} />
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', pointerEvents: 'none', animation: 'popIn 0.3s ease-out' }}>
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        {chips}
      </div>
      {showLabel && (
        <div style={{
          background: 'rgba(22, 24, 30, 0.92)',
          color: '#fff',
          padding: small ? '1px 8px' : '2px 10px',
          borderRadius: '12px',
          fontSize: small ? '0.72rem' : '0.85rem',
          fontWeight: '900',
          marginTop: '4px',
          border: '1px solid rgba(255,255,255,0.12)',
          boxShadow: '0 2px 6px rgba(0,0,0,0.9)',
          whiteSpace: 'nowrap'
        }}>
          {amount}
        </div>
      )}
    </div>
  );
};

// ============================================================
// 🔥 ICONOS SVG PARA EL MENÚ 🔥
// ============================================================
const Icons = {
  Back: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>,
  Exit: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>,
  Refresh: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M23 4v6h-6M1 20v-6h6"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>,
  Fullscreen: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/></svg>,
  Chip: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/></svg>,
  Keyboard: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M6 12h.01M10 12h.01M14 12h.01M18 12h.01M6 16h.01M10 16h.01M14 16h.01M18 16h.01"/></svg>,
  Document: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>,
  Share: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><polyline points="16 6 12 2 8 6"/><line x1="12" y1="2" x2="12" y2="15"/></svg>,
  Sound: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>,
  Settings: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0aec0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>,
  ChevronRight: () => <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#718096" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="9 18 15 12 9 6"/></svg>
};

// ============================================================
// 🔥 CONFIGURACIÓN DE ASIENTOS: 9-max 🔥
// ============================================================
const SEAT_COUNT = 9;

const seatPositions = [
  // 🔥 VISUAL (4-dic PM): el asiento 0 (el mío) BAJA al borde inferior del paño
  // — las cartas cuelgan sobre el borde de madera, bien visibles (petición
  // del usuario: "bajar aún más las cartas")
  { bottom: '-2%', left: '50%', transform: 'translateX(-50%)' },
  { bottom: '0%',   right: '20%' },
  { bottom: '20%',  right: '0%' },
  { top: '20%',     right: '0%' },
  { top: '0%',      right: '20%' },
  { top: '-6%',     left: '50%', transform: 'translateX(-50%)' },
  { top: '0%',      left: '20%' },
  { top: '20%',     left: '0%' },
  { bottom: '20%',  left: '0%' },
];

const betPositions = [
  // 🔥 FIX: la apuesta del asiento 0 (YO, abajo-centro) estaba centrada sobre el
  // avatar y la píldora quedaba DETRÁS de él. Ahora va arriba-izquierda,
  // despejada del avatar y del board (como la de Gildarts en tus capturas).
  { bottom: '26%', left: '38%', transform: 'translateX(-50%)' },
  { bottom: '20%', right: '28%' },
  { bottom: '35%', right: '12%' },
  { top: '35%',    right: '12%' },
  { top: '20%',    right: '28%' },
  { top: '12%',    left: '50%', transform: 'translateX(-50%)' },
  { top: '20%',    left: '28%' },
  { top: '35%',    left: '12%' },
  { bottom: '35%', left: '12%' },
];

// 🔥 MÓVIL: posiciones propias de pantallas pequeñas. MI asiento (visualIndex 0)
// pasa a ARRIBA-CENTRO: las cartas fijas y el panel de acciones viven abajo,
// así mis cartas nunca tapan mi avatar ni mi nombre. Los rivales completan el
// círculo dejando libre la franja inferior.
const mobileSeatPositions = [
  // 🔥 CLUBGG (refs WhatsApp 4-dic): MI asiento pasa a ABAJO-IZQUIERDA (solo la
  // caja de nombre/fichas; mis cartas viven en el holder fijo junto al borde),
  // y los rivales ocupan el arco superior y los laterales dejando libre mi
  // esquina inferior-izquierda — como en las capturas de ClubGG.
  { bottom: '12%', left: '40%' },                                 // 0 · YO (sobre el panel, derecha del holder)
  { top: '0%',     right: '24%' },                                // 1
  { top: '15%',    right: '3%' },                                 // 2
  { top: '37%',    right: '3%' },                                 // 3
  { top: '59%',    right: '3%' },                                 // 4
  { top: '0%',  left: '24%' },                                // 5 (nombre sobre el avatar)
  { top: '15%',    left: '3%' },                                  // 6
  { top: '37%',    left: '3%' },                                  // 7
  { top: '59%',    left: '3%' },                                 // 8 (arco superior-izquierdo, junto a la insignia)
];
const mobileBetPositions = [
  // 🔥 CLUBGG: re-mapeadas a los nuevos asientos (ninguna cae tras caja de
  // nombre, avatar, abanico de cartas ni sobre el pot — verificado 360×800)
  { bottom: '30%', left: '26%' },                                 // apuesta del YO (v0, abajo-izquierda)
  { top: '12%',    right: '28%' },                                // v1: bajo su nombre ✓
  { top: '44%',    right: '34%' },                                // v2: hacia el centro ✓
  { top: '54%',    right: '26%' },                                // v3 ✓
  { top: '56%',    right: '30%' },                                // v4: entre su avatar y el centro
  { bottom: '30%', right: '34%' },                                // v5: sobre su avatar, hacia el centro
  { top: '56%',    left: '30%' },                                 // v6 (espejo de v4)
  { top: '54%',    left: '26%' },                                 // v7 (espejo de v3)
  { top: '44%',    left: '34%' },                                 // v8 (espejo de v2)
];

// ============================================================
// 🎯 COMPONENTE PRINCIPAL
// ============================================================
// 🔥 MULTIMESA: isFocused = esta mesa es la visible (sonido completo).
// Las mesas en segundo plano NO reproducen efectos, solo aviso de turno
// si "Alertas multimesa" está activado (Ajustes → Sonido).
export default function PokerTable({ user, onExit, tableConfig, onMinimize, isFocused = true, onTurnStatus }) {
  const socketRef = useRef(null);
  const table = tableConfig?.tableData ?? tableConfig ?? {};
  const isPractice = table.isPractice === true;
  // 🔥 MTT: soporte de mesas de torneo (multimesa)
  const isTournament = table.isTournament === true || table.isTournament === 1;
  const tournamentGameId = table.gameId || null;
  const tableName = table.name || "OMAHA";
  const tableId = table.id || 'omaha-05-1';
  const onExitRef = useRef(onExit);
  useEffect(() => { onExitRef.current = onExit; }, [onExit]);
  const isFocusedRef = useRef(isFocused);
  useEffect(() => { isFocusedRef.current = isFocused; }, [isFocused]);
  const onTurnStatusRef = useRef(onTurnStatus);
  useEffect(() => { onTurnStatusRef.current = onTurnStatus; }, [onTurnStatus]);

  // 🔥 MÓVIL: detección responsive para rediseñar la mesa en pantallas pequeñas
  const [isMobile, setIsMobile] = useState(() =>
    typeof window !== 'undefined' && window.matchMedia('(max-width: 820px)').matches
  );
  useEffect(() => {
    const mq = window.matchMedia('(max-width: 820px)');
    const onChange = (e) => setIsMobile(e.matches);
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else mq.addListener(onChange);
    return () => {
      if (mq.removeEventListener) mq.removeEventListener('change', onChange);
      else mq.removeListener(onChange);
    };
  }, []);

  // ============================================================
  // 🎵 ESTADOS DE SONIDO Y EFECTOS (paso 1)
  // ============================================================
  const soundEngineRef = useRef(null);
  const soundStateRef = useRef({ communityCount: 0, currentTurn: null, totalBets: 0, phase: 'waiting' });
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  // 🔊 SONIDO: estado inicial desde la fuente única (soundPrefs)
  const [soundPrefs, setSoundPrefs] = useState(() => getSoundPrefs());
  const { efectosSonoros: soundEnabled, volume, alertasMultimesa } = soundPrefs;
  const [animationsEnabled, setAnimationsEnabled] = useState(() => getSoundPrefs().animations);
  const soundEnabledRef = useRef(soundEnabled);
  useEffect(() => { soundEnabledRef.current = soundEnabled; }, [soundEnabled]);
  const alertasMultimesaRef = useRef(alertasMultimesa);
  useEffect(() => { alertasMultimesaRef.current = alertasMultimesa; }, [alertasMultimesa]);

  const [state, setState] = useState({
    seats: Array(SEAT_COUNT).fill(null),
    communityCards: [], pot: 0, phase: 'waiting', currentTurn: null,
    currentBet: 0, minRaise: 10, smallBlind: 0.25, bigBlind: 0.5,
  });
  const [myCards, setMyCards] = useState([]);
  const [mySocketId, setMySocketId] = useState(null);

  // 🔥 MTT: efecto de SENTARSE — detecta asientos que pasan de vacío → ocupado
  // (bounce-in real de MTT + aro teal + sonido de silla). vive por asiento VISUAL.
  const prevOccupiedRef = useRef([]);
  const [sitFxSeats, setSitFxSeats] = useState({});
  useEffect(() => {
    const occ = state.seats.map(p => !!p);
    const prevOcc = prevOccupiedRef.current;
    prevOccupiedRef.current = occ;
    if (prevOcc.length === 0) return; // primera carga: sin efecto
    const total = state.seats.length;
    const base = offsetRef.current;
    const newly = {};
    occ.forEach((o, i) => { if (o && !prevOcc[i]) newly[(i - base + total) % total] = Date.now(); });
    if (!Object.keys(newly).length) return;
    setSitFxSeats(prev => ({ ...prev, ...newly }));
    if (soundEnabledRef.current && isFocusedRef.current) {
      try { soundEngineRef.current?.sit(); } catch (e) {}
    }
    Object.keys(newly).forEach(k => setTimeout(() => {
      setSitFxSeats(prev => { const n = { ...prev }; delete n[k]; return n; });
    }, 1700));
  }, [state.seats]);

  // 🔥 REGLAS: tipo de juego de la mesa (holdem | omaha | shortdeck). Lo manda
  // el estado público del motor; Omaha reparte 4 cartas en mano y exige usar
  // exactamente 2 de ellas + 3 de la mesa.
  const gameType = ['holdem', 'omaha', 'shortdeck'].includes(state.gameType || table.gameType)
    ? (state.gameType || table.gameType) : 'holdem';
  const isOmaha = gameType === 'omaha';
  const isShortDeck = gameType === 'shortdeck';
  const holeCardsCount = isOmaha ? 4 : 2;
  const gameTypeLabel = isOmaha ? 'OMAHA · 4 cartas' : (isShortDeck ? 'SHORT DECK 6+' : "HOLD'EM");

  // 🔥 TIENDA: estilo de cartas equipado + emojis comprados para usar en la mesa
  const [cardStyleState, setCardStyleState] = useState(ACTIVE_CARD_STYLE);
  const [ownedEmotes, setOwnedEmotes] = useState([]);
  const [showEmotePicker, setShowEmotePicker] = useState(false);
  // 🔥 MTT SPORTS: efectos de emojis/regalos sobre el asiento del que los envía
  const [tableFx, setTableFx] = useState([]);            // {id, visualSeat, emoji, username, kind, giftName}
  const [ownedGifts, setOwnedGifts] = useState([]);      // regalos comprados (con qty)
  const [showGiftPicker, setShowGiftPicker] = useState(false);
  const [giftBanner, setGiftBanner] = useState(null);    // {id, text}
  // 🔊 MTT: píldora "haz clic para activar el sonido" (restricciones del navegador)
  const [soundGate, setSoundGate] = useState(true);
  useEffect(() => {
    const off = () => setSoundGate(false);
    window.addEventListener('pointerdown', off, { once: true });
    window.addEventListener('keydown', off, { once: true });
    return () => { window.removeEventListener('pointerdown', off); window.removeEventListener('keydown', off); };
  }, []);

  // Real seat index -> visual index (mi asiento siempre es el visual 0)
  const visualSeatFor = (realSeat) => {
    if (realSeat == null || realSeat < 0) return null;
    const n = state.seats.length || SEAT_COUNT;
    return mySeatIndex === -1 ? realSeat : ((realSeat - mySeatIndex) % n + n) % n;
  };

  const pushTableFx = (fx, ttl = 2400) => {
    setTableFx(prev => [...prev.slice(-8), fx]);
    setTimeout(() => setTableFx(prev => prev.filter(f => f.id !== fx.id)), ttl);
  };

  const sendEmote = (emote) => {
    setShowEmotePicker(false);
    socketRef.current?.emit('table:emote', { emote, seat: mySeatIndex });
  };

  // 🔥 REGALOS: consume 1 unidad del inventario (server) y lo anima en la mesa
  const sendGift = (giftItem) => {
    setShowGiftPicker(false);
    socketRef.current?.emit('table:gift', {
      gift: giftItem.value,
      seat: mySeatIndex,
    });
    // Refresca inventario (el servidor descontó 1 unidad)
    const token = localStorage.getItem('token');
    if (token) {
      fetch(`${API_URL}/api/shop/inventory`, { headers: { Authorization: `Bearer ${token}` } })
        .then(r => r.ok ? r.json() : null)
        .then(items => { if (Array.isArray(items)) setOwnedGifts(items.filter(i => i.item_type === 'gift' && i.qty > 0)); })
        .catch(() => {});
    }
  };

  // 🔥 TIENDA: cargar el estilo de cartas equipado y el inventario de emojis
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;
    fetch(`${API_URL}/api/shop/equipped`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.ok ? r.json() : null)
      .then(d => { if (d?.style) { setGlobalCardStyle(d.style); setCardStyleState(d.style); } })
      .catch(() => {});
    fetch(`${API_URL}/api/shop/inventory`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.ok ? r.json() : null)
      .then(items => {
        if (Array.isArray(items)) {
          setOwnedEmotes(items.filter(i => i.item_type === 'emote'));
          // 🔥 REGALOS: solo unidades disponibles (consumibles)
          setOwnedGifts(items.filter(i => i.item_type === 'gift' && (i.qty || 0) > 0));
        }
      })
      .catch(() => {});
  }, []);
  const [error, setError] = useState('');
  const [winnerMsg, setWinnerMsg] = useState('');
  const [blindMsg, setBlindMsg] = useState('');
  const [raiseAmount, setRaiseAmount] = useState(0.5);
  const [showManualBet, setShowManualBet] = useState(false);
  // 🔥 FIX (capturas 3-dic): altura REAL del panel de acciones para posicionar
  // las cartas fijas del móvil encima de él (el bottom fijo de 172px las dejaba
  // DETRÁS del panel en teléfonos con panel más alto → cartas invisibles)
  const [panelH, setPanelH] = useState(176);
  // 🔥 (5-dic): slider fino oculto por defecto en móvil, tras el botón ⌃ (ClubGG)
  const [showFinePanel, setShowFinePanel] = useState(false);
  const actionPanelRef = useRef(null);
  useEffect(() => {
    const el = actionPanelRef.current;
    if (!el || typeof ResizeObserver === 'undefined') return;
    const measure = () => setPanelH(el.getBoundingClientRect().height || 176);
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    window.addEventListener('resize', measure);
    return () => { ro.disconnect(); window.removeEventListener('resize', measure); };
  }, []);
  const [userBalance, setUserBalance] = useState(0);
  const [turnTime, setTurnTime] = useState(50);
  const [showdownData, setShowdownData] = useState(null);
  // 🔥 MÓVIL: el chat arranca CERRADO (antes abría el cajón a pantalla completa
  // tapando la mesa al entrar; en escritorio sí inicia abierto).
  const [isChatOpen, setIsChatOpen] = useState(!isMobile);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [chatMessages, setChatMessages] = useState([{ user: 'Sistema', text: 'Bienvenido a RoyalBET.', type: 'system' }]);
  const [chatInput, setChatInput] = useState('');
  const [handHistory, setHandHistory] = useState(null);
  // 🔥 (4-dic PM): HISTORIAL COMPLETO — lista acumulada de las manos terminadas
  const [handHistoryList, setHandHistoryList] = useState([]);
  const chatEndRef = useRef(null);
  const [showBuyInModal, setShowBuyInModal] = useState(false);
  // 🔥 R5: recarga fiable — guardia anti doble-click por ref + refresco de saldo al abrir el modal
  const buyInInFlightRef = useRef(false);
  const [showLoadingExit, setShowLoadingExit] = useState(false);
  useEffect(() => {
    if (!showBuyInModal) return;
    const token = localStorage.getItem('token');
    const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const apiBase = isLocal ? 'http://localhost:3000' : '';
    fetch(`${apiBase}/api/wallet`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => (r.ok ? r.json() : null))
      .then(d => { if (d && d.balance_ntx !== undefined) setUserBalance(Number(d.balance_ntx) || 0); })
      .catch(() => {});
  }, [showBuyInModal]);
  const [selectedSeat, setSelectedSeat] = useState(null);
  const [buyInAmount, setBuyInAmount] = useState(0);

  const [isBuyingIn, setIsBuyingIn] = useState(false);

  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [showExitConfirm, setShowExitConfirm] = useState(false);

  const [showBustModal, setShowBustModal] = useState(false);
  const [isSpectatorMode, setIsSpectatorMode] = useState(false);
  // 🔥 MTT: podio final del torneo
  const [tournamentFinished, setTournamentFinished] = useState(null);
  const [mttInfo, setMttInfo] = useState({ blindLevel: 1, smallBlind: 25, bigBlind: 50 });

  // 🔥 LÍMITES DE BUY-IN alineados con el SERVIDOR (pokerServer.js TABLE_CONFIGS).
  // Antes venían del texto de la tarjeta y podían NO coincidir con la validación
  // real del backend ("Buy-in debe estar entre X y Y") → nadie podía sentarse.
  // Fuente de verdad: el tableId de la mesa.
  const TABLE_BUYIN_LIMITS = {
    'omaha-05-1': [20, 100],
    'holdem-1-2': [100, 250],
    'holdem-2-4': [250, 500],
    'holdem-5-10': [500, 1000],
    'shortdeck-10-20': [1000, 2000],
  };
  const limitsTableId = (tableConfig?.tableId || tableConfig?.tableData?.id || table?.id || '').toString();
  const limitsFromId = TABLE_BUYIN_LIMITS[limitsTableId];
  const buyInLimits = limitsFromId || table?.buyInLimit?.split(' - ') || ['20', '100'];
  const minBuyIn = isPractice ? 0 : Number(buyInLimits[0]);
  const maxBuyIn = isPractice ? 400 : Number(buyInLimits[1]);

  // ============================================================
  // 🎵 INICIALIZACIÓN DEL MOTOR DE SONIDO + DESBLOQUEO + PERSISTENCIA
  // ============================================================
  useEffect(() => {
    soundEngineRef.current = createSoundEngine();
  }, []);

  useEffect(() => {
    if (soundEngineRef.current) soundEngineRef.current.setVolume(soundEnabled ? volume : 0);
  }, [volume, soundEnabled]);

  // 🔊 SUSCRIPCIÓN a la fuente única de sonido: los cambios hechos en
  // Ajustes (o en otra mesa) se aplican al instante aquí, sin recargar.
  useEffect(() => {
    const unsub = subscribeSoundPrefs((prefs) => {
      setSoundPrefs(prefs);
      try { localStorage.setItem('poker_animations', String(prefs.animations)); } catch (e) {}
      setAnimationsEnabled(prefs.animations);
    });
    return unsub;
  }, []);

  // Desbloqueo del AudioContext en el primer gesto del usuario
  useEffect(() => {
    const unlock = () => {
      try {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (AC) {
          const c = new AC();
          if (c.state === 'suspended') c.resume();
          c.close();
        }
      } catch (e) {}
      document.removeEventListener('pointerdown', unlock);
      document.removeEventListener('keydown', unlock);
    };
    document.addEventListener('pointerdown', unlock, { once: true });
    document.addEventListener('keydown', unlock, { once: true });
    return () => {
      document.removeEventListener('pointerdown', unlock);
      document.removeEventListener('keydown', unlock);
    };
  }, []);

  // 🎯 Disparadores de sonido basados en cambios de estado
  // 🔥 MULTIMESA: solo la mesa ENFOCADA suena; una mesa en segundo plano
  // únicamente avisa con turnAlert si "Alertas multimesa" está activado.
  useEffect(() => {
    const totalBets = state.seats.reduce((s, p) => s + (p?.currentBet || 0), 0);
    const foldedCount = state.seats.filter(p => p?.status === 'folded').length;
    const allInCount = state.seats.filter(p => p?.status === 'all-in').length;
    const prev = soundStateRef.current;
    const eng = soundEngineRef.current;

    const myTurnStarted = state.currentTurn === mySocketId && prev.currentTurn !== mySocketId && state.currentTurn !== null;

    // Mesa en SEGUNDO PLANO: solo alerta de turno (si el usuario la tiene activada)
    if (!isFocusedRef.current) {
      if (myTurnStarted && soundEnabled && alertasMultimesa && eng) {
        try { eng.turnAlert(); } catch (e) {}
      }
      soundStateRef.current = {
        communityCount: state.communityCards.length,
        currentTurn: state.currentTurn,
        totalBets,
        phase: state.phase,
        foldedCount,
        allInCount,
      };
      return;
    }

    if (soundEnabled && eng) {
      // 🔊 MTT REAL: detectar QUÉ acción hizo cada jugador (subió, igualó, pasó,
      // all-in) comparando las apuestas asiento por asiento con la mano anterior.
      const prevBets = prev.seatBets || [];
      const seatBets = state.seats.map(p => p?.currentBet || 0);
      let actedVoice = null;
      for (let i = 0; i < state.seats.length; i++) {
        const p = state.seats[i];
        if (!p || p.socketId === mySocketId) continue;
        const diff = seatBets[i] - (prevBets[i] || 0);
        if (diff > 0.0001) {
          const bb = state.bigBlind || 1;
          actedVoice = diff >= bb * 1.5 ? 'raise' : 'bet';  // subida fuerte = Raise
          break;
        }
      }
      // Cartas comunitarias nuevas
      if (state.communityCards.length > prev.communityCount) {
        const diff = state.communityCards.length - prev.communityCount;
        for (let i = 0; i < diff; i++) setTimeout(() => eng.cardDeal(), i * 120);
      }
      // Fichas apostadas (fichas reales + voz Bet/Raise del anunciante)
      if (totalBets > prev.totalBets + 0.01) {
        eng.chipBet();
        if (actedVoice === 'raise') eng.voiceRaise();
        else if (actedVoice === 'bet') eng.voiceBet();
      }
      // 🔊 MTT: el que pasa → voz "Fold"
      if (foldedCount > prev.foldedCount) eng.voiceFold();
      // 🔊 MTT: el que se va all-in → voz "All-in"
      if (allInCount > prev.allInCount) eng.voiceAllIn();
      // 🔊 MTT: el turno cambió sin apuestas nuevas → voz "Check"
      if (!actedVoice && state.currentTurn && prev.currentTurn && state.currentTurn !== prev.currentTurn && totalBets <= prev.totalBets + 0.01 && foldedCount === prev.foldedCount) {
        eng.voiceCheck();
      }
      // Es mi turno
      if (myTurnStarted) eng.turnAlert();
      // Showdown: fanfarria SI gano, tono descendente si no (🔥 FIX del bug que sonaba igual)
      if (state.phase === 'showdown' && prev.phase !== 'showdown') {
        const winners = showdownData?.winners || [];
        const iWin = winners.some(w => w.username === user.username);
        if (iWin) eng.win();
        else eng.lose();
      }
      // 🔊 MTT: knockout — un jugador quedó a 0 tras haber tenido fichas
      for (let i = 0; i < state.seats.length; i++) {
        const p = state.seats[i];
        const was = prev.seatChips?.[i] || 0;
        if (p && was > 0 && p.chips <= 0) eng.knockout();
      }
    }

    soundStateRef.current = {
      communityCount: state.communityCards.length,
      currentTurn: state.currentTurn,
      totalBets,
      phase: state.phase,
      foldedCount,
      allInCount,
      seatBets: state.seats.map(p => p?.currentBet || 0),
      seatChips: state.seats.map(p => p?.chips || 0),
    };
  }, [state, mySocketId, soundEnabled, showdownData, user.username]);

  // 🔊 NUEVO: sonido al subir las ciegas
  useEffect(() => {
    if (soundEnabled && state.blindLevel && state.blindLevel > (mttInfo.blindLevel || 1)) {
      soundEngineRef.current?.levelUp();
    }
    setMttInfo(prev => ({
      ...prev,
      blindLevel: state.blindLevel ?? prev.blindLevel,
      smallBlind: state.smallBlind ?? prev.smallBlind,
      bigBlind: state.bigBlind ?? prev.bigBlind,
    }));
  }, [state.blindLevel, state.smallBlind, state.bigBlind]);

  // Toggles y helpers — 🔊 ahora escriben en la fuente única (soundPrefs)
  // para que Ajustes y las demás mesas se sincronicen al instante.
  const toggleSound = () => {
    const next = !soundEnabled;
    setSoundPref('efectosSonoros', next);
    if (next && soundEngineRef.current) setTimeout(() => soundEngineRef.current.turnAlert(), 120);
  };
  const toggleAnimations = () => setSoundPref('animations', !animationsEnabled);
  const handleVolumeChange = (v) => {
    setSoundPref('volume', v);
    if (soundEngineRef.current) soundEngineRef.current.setVolume(soundEnabled ? v : 0);
  };
  const playSound = (key) => {
    if (soundEnabled && soundEngineRef.current && soundEngineRef.current[key]) {
      try { soundEngineRef.current[key](); } catch (e) {}
    }
  };

  // ============================================================
  // ⏱️ TEMPORIZADOR DE TURNO
  // ============================================================
  useEffect(() => {
    if (!state.currentTurn) { setTurnTime(50); return; }
    setTurnTime(50);
    const interval = setInterval(() => {
      setTurnTime(prev => { if (prev <= 1) { clearInterval(interval); return 0; } return prev - 1; });
    }, 1000);
    return () => clearInterval(interval);
  }, [state.currentTurn]);

  const mySeatIndex = state.seats.findIndex(p => p !== null && p.socketId === mySocketId);
  const me = mySeatIndex !== -1 ? state.seats[mySeatIndex] : null;
  const isMyTurn = state.currentTurn === mySocketId && me?.status === 'playing';
  const toCall = me ? Math.max(0, state.currentBet - me.currentBet) : 0;

  // 🔊 MULTIMESA: avisar a la barra multimesa cuando es (o deja de ser) mi turno
  useEffect(() => {
    onTurnStatusRef.current && onTurnStatusRef.current(isMyTurn);
  }, [isMyTurn]);

  const minValidRaise = Math.max(state.currentBet + state.minRaise, state.bigBlind);
  const actualRaiseAmount = Math.max(raiseAmount, minValidRaise);

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [chatMessages]);

  useEffect(() => {
    if (isMyTurn) {
      setShowManualBet(false);
      setRaiseAmount(minValidRaise);
    }
  }, [state.currentTurn, isMyTurn, minValidRaise]);

  // 🔊 NUEVO: aviso sonoro cuando quedan pocos segundos en mi turno
  useEffect(() => {
    if (isMyTurn && soundEnabled && turnTime > 0 && turnTime <= 5) {
      soundEngineRef.current?.timeWarn();
    }
  }, [turnTime, isMyTurn, soundEnabled]);

  // ============================================================
  // 🔌 SOCKET
  // ============================================================
  useEffect(() => {
    const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    // 🔥 MTT: las mesas de torneo viven en el SERVIDOR PRINCIPAL (misma conexión que la práctica)
    let socketUrl = (isPractice || isTournament) ? (isLocal ? 'http://localhost:3000' : '') : (isLocal ? 'http://localhost:3001' : '');
    let socketPath = (isPractice || isTournament) ? '/socket.io' : (isLocal ? '/socket.io' : '/poker/socket.io');

    const token = localStorage.getItem('token');
    const socket = io(socketUrl, {
      path: socketPath,
      auth: { token: token },
      query: { token: token }
    });

    socketRef.current = socket;

    socket.on('connect', () => {
      setMySocketId(socket.id);
      if (isTournament) {
        // 🔥 MTT: conectar a mi mesa de torneo asignada por el servidor
        // 🔥 MULTIMESA: enviamos también tableId para apuntar a la mesa correcta
        socket.emit('join_tournament_table', { gameId: tournamentGameId, tableId });
      } else {
        socket.emit('joinTableRoom', tableId);
        if (isPractice) {
          if (!isSpectatorMode) socket.emit('join_practice_table', { id: user.id, username: user.username, avatar_url: user.avatar_url });
        } else {
          socket.emit('reconnect_player', { userId: user.id, tableId, username: user.username });
        }
      }
    });

    socket.on('tableUpdate', (s) => {
      setState(s);
      if (s.lastHandHistory) setHandHistory(s.lastHandHistory);
      if (s.phase !== 'showdown') setShowdownData(null);

      // 🔥 MTT: detectar si fui ELIMINADO (la mesa ya no tiene mi silla)
      if (isTournament) {
        const stillSeated = s.seats?.some(p => p && p.userId === user.id);
        if (!stillSeated && !isSpectatorMode) {
          setIsSpectatorMode(true);
          setShowBustModal(true);
          if (soundEnabledRef.current && soundEngineRef.current) {
            try { soundEngineRef.current.eliminated(); } catch (e) {}
          }
        }
      }
    });

    socket.on('table_update', (data) => {
      const newSeats = Array(SEAT_COUNT).fill(null);
      data.players.forEach(p => { if (p.seat < SEAT_COUNT) newSeats[p.seat] = { socketId: p.socketId, username: p.username, chips: p.chips, status: 'playing', currentBet: 0 }; });
      setState(prev => ({ ...prev, seats: newSeats, phase: data.status === 'PLAYING' ? 'playing' : 'waiting' }));
    });

    socket.on('chatMessage', (msg) => {
      const normalized = typeof msg === 'string'
        ? { user: 'Jugador', text: msg, type: 'user' }
        : { user: msg.user || 'Jugador', text: msg.text || '', type: msg.type || 'user' };
      setChatMessages(prev => [...prev, normalized]);
    });

    // 🔥 MTT: emojis con efecto — aparecen animados sobre el asiento del que los envía
    socket.on('table:emote', (data) => {
      if (!data?.emote) return;
      const realSeat = (Number.isInteger(data.seat) && data.seat >= 0)
        ? data.seat
        : state.seats.findIndex(p => p?.username === data.username);
      const fx = {
        id: `${data.userId}-${data.ts}`,
        visualSeat: visualSeatFor(realSeat),
        emoji: data.emote,
        username: data.username,
        kind: 'emote',
      };
      pushTableFx(fx, 2600);
    });

    // 🔥 MTT: regalo enviado a la mesa — vuela al centro + banner para todos
    socket.on('table:gift', (data) => {
      if (!data?.gift) return;
      const realSeat = (Number.isInteger(data.seat) && data.seat >= 0)
        ? data.seat
        : state.seats.findIndex(p => p?.username === data.username);
      const fx = {
        id: `gift-${data.userId}-${data.ts}`,
        visualSeat: visualSeatFor(realSeat),
        emoji: data.gift,
        username: data.username,
        giftName: data.giftName,
        kind: 'gift',
      };
      pushTableFx(fx, 3000);
      const banner = { id: fx.id, text: `${data.gift} ${data.username} envió "${data.giftName || 'un regalo'}" a la mesa` };
      setGiftBanner(banner);
      setTimeout(() => setGiftBanner(prev => (prev && prev.id === banner.id ? null : prev)), 3500);
    });

    socket.on('yourCards', ({ cards }) => {
      setMyCards(cards || []);
      if (soundEnabledRef.current && soundEngineRef.current) {
        try { soundEngineRef.current.cardDeal(); } catch (e) {}
      }
    });

    socket.on('errorMsg', (msg) => { setError(msg); setTimeout(() => setError(''), 4000); });
    socket.on('blindIncreasePending', (data) => { setBlindMsg(data.message); setTimeout(() => setBlindMsg(''), 5000); });
    socket.on('blindLevelUp', (data) => { setBlindMsg(`¡Nuevo Nivel! Ciegas: ${data.smallBlind}/${data.bigBlind} NTX-20`); setTimeout(() => setBlindMsg(''), 5000); });
    socket.on('showdownResult', (r) => { setWinnerMsg(`🏆 Ganó: ${r.winners.map(x => x.username).join(', ')}`); setShowdownData(r); setHandHistoryList(prev => [{ num: prev.length + 1, pot: Number(r.pot ?? state.pot).toFixed(2), winners: r.winners, community: state.communityCards }, ...prev].slice(0, 50)); });
    socket.on('handWon', (r) => setWinnerMsg(`🏆 Ganó: ${r.winners.join(', ')}`));
    socket.on('countdown_start', (msg) => setError(msg));
    socket.on('countdown_cancel', (msg) => setError(msg));
    socket.on('game_started', () => setWinnerMsg('¡EL JUEGO HA COMENZADO!'));
    socket.on('error_mesa', (msg) => setError(msg));
    socket.on('leaveSuccess', () => exitWithLoading());

    // 🔥 MTT: podio final del torneo con premios
    socket.on('tournamentFinished', (data) => {
      setTournamentFinished(data);
      setWinnerMsg('');
    });
    socket.on('tournamentEnd', (podium) => {
      // La práctica emite solo el podio; el MTT emite tournamentFinished con premios
      if (!isTournament && podium) setTournamentFinished({ podium, practice: true });
    });

    if (!isPractice) {
      const fetchBalance = async () => {
        const token = localStorage.getItem('token');
        const apiBase = isLocal ? 'http://localhost:3000' : '';
        const res = await fetch(`${apiBase}/api/wallet`, { headers: { Authorization: `Bearer ${token}` } });
        const data = await res.json();
        if (res.ok) setUserBalance(Number(data.balance_ntx) || 0);
      };
      fetchBalance();
    }
    return () => { socket.disconnect(); };
  }, [tableId, isPractice, isTournament, tournamentGameId, user.id, user.username, user.avatar_url]);

  // ============================================================
  // 🎮 ACCIONES
  // ============================================================
  const sendChatMessage = (e) => {
    e.preventDefault();
    if (chatInput.trim() && socketRef.current) {
      socketRef.current.emit('chatMessage', { user: user.username || 'Tú', text: chatInput, type: 'user' });
      setChatInput('');
    }
  };

  // 🔥 MTT (captura mesa 12-dic): FRASES RÁPIDAS del chat — lista de la app real,
  // traducida al español; al tocarla se envía directamente al chat de la mesa.
  const FRASES_RAPIDAS_MTT = [
    '¡Hola, encantado de conoceros!',
    '¡Vaya, estás ganando dinero!',
    '¡Otra vez desconectado, qué frustrante!',
    'Dejad de discutir, mejor centrémonos en la partida.',
    '¡Tengo que irme, hasta la próxima!',
    'Eso no es muy deportivo.',
    '¡Parece que somos rivales!',
    'XD quería tirarme pero le di a subir!',
    '¡Increíble, qué suerte!',
    'Estoy casi fuera, ¿me tocan cartas buenas ya?',
    'Perdón, me ausento un momento.',
    'Date prisa, por favor.',
  ];
  const sendQuickPhrase = (texto) => {
    if (socketRef.current) {
      socketRef.current.emit('chatMessage', { user: user.username || 'Tú', text: texto, type: 'user' });
    }
  };
  const renderFrasesRapidas = () => (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px', marginBottom: '6px' }}>
      {FRASES_RAPIDAS_MTT.map((f, i) => (
        <button key={i} type="button" onClick={() => sendQuickPhrase(f)} style={{
          background: '#12151b', border: '1px solid #2b2e35', color: '#c8cdd6',
          borderRadius: '999px', padding: '4px 10px', fontSize: '0.72rem', cursor: 'pointer', whiteSpace: 'nowrap',
        }}>{f}</button>
      ))}
    </div>
  );

  // 🔥 R5: salida completa — pantalla de carga + refresco automático de la página (saldo siempre fresco)
  // 🔥 R8: antes de recargar se limpian las claves de navegación para que la app
  //        abra SIEMPRE en el lobby (antes royalbet_currentPage / active_tables /
  //        focused_table reabrían la mesa y el usuario quedaba atrapado en ella).
  const exitWithLoading = () => {
    setShowLoadingExit(true);
    try {
      localStorage.removeItem('royalbet_currentPage');
      localStorage.removeItem('royalbet_active_tables');
      localStorage.removeItem('royalbet_focused_table');
      localStorage.removeItem('royalbet_table_config');
      localStorage.removeItem('royalbet_in_game');
    } catch (e) {}
    setTimeout(() => { window.location.reload(); }, 900);
  };

  const executeLeaveTable = () => {
    setError('');
    setShowExitConfirm(false);
    // 🔥 MTT: salir del torneo = abandono (sin cash-out)
    if (isTournament) {
      socketRef.current?.emit('leave_tournament_table');
      onExitRef.current && onExitRef.current(tableId);
      return;
    }
    if (isPractice) { socketRef.current?.emit('leave_practice_table'); onExitRef.current && onExitRef.current(tableId); return; }
    // 🔥 R5: mesa de pago — soltar el asiento SIEMPRE (standUp + leaveTable) aunque estés en espera/showdown
    try { socketRef.current?.emit('standUp'); } catch (e) {}
    socketRef.current?.emit('leaveTable', { tableId });
    exitWithLoading();
  };

  const handleStandUp = () => {
    socketRef.current?.emit('standUp');
    setIsSpectatorMode(true);
    setWinnerMsg('');
  };

  const handleSpectatorPlus = () => {
    if (mySeatIndex !== -1) return;
    const emptySeatIndex = state.seats.findIndex(p => p === null);
    if (emptySeatIndex === -1) {
      setError('No hay sillas disponibles');
      setTimeout(() => setError(''), 3000);
      return;
    }
    handleSeatClick(emptySeatIndex);
  };

  const handleSeatClick = (index) => {
    if (mySeatIndex !== -1) return;
    if (state.seats[index] !== null) {
      setError('Esa silla ya está ocupada');
      setTimeout(() => setError(''), 3000);
      return;
    }

    if (isPractice) {
      if (socketRef.current && socketRef.current.connected) {
        setIsSpectatorMode(false);
        socketRef.current.emit('join_practice_table', { id: user.id, username: user.username, avatar_url: user.avatar_url });
        setError('Intentando tomar asiento...');
        setTimeout(() => setError(''), 3000);
      }
      return;
    }

    setSelectedSeat(index);
    setBuyInAmount(minBuyIn);
    setShowBuyInModal(true);
  };

  const confirmBuyIn = async () => {
    if (isBuyingIn || buyInInFlightRef.current) return; // 🔥 R5: un solo vuelo — sin clicks repetidos

    const occupyingPlayer = state.seats[selectedSeat];
    if (occupyingPlayer !== null && occupyingPlayer.socketId !== mySocketId) {
      setError('Esa silla ya está ocupada por otro jugador. Actualizando...');
      setShowBuyInModal(false);
      setSelectedSeat(null);
      setTimeout(() => setError(''), 3000);
      return;
    }

    if (buyInAmount < minBuyIn || buyInAmount > maxBuyIn) return setError(`Límite: ${minBuyIn} a ${maxBuyIn}`);
    if (buyInAmount > userBalance) return setError('¡Saldo insuficiente!');
    if (!socketRef.current || !socketRef.current.connected) return setError('El socket no está conectado.');

    setIsBuyingIn(true);
    buyInInFlightRef.current = true;

    try {
      const token = localStorage.getItem('token');
      const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
      const apiBase = isLocal ? 'http://localhost:3000' : '';
      const response = await fetch(`${apiBase}/api/poker/buy-in`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({ amount: buyInAmount, tableId }),
      });
      const text = await response.text();
      let data = JSON.parse(text);
      if (!response.ok) throw new Error(data.error || 'Error al procesar el pago');

      // 🔥 R5: ack con reintento automático — si el servidor tarda no obliga a apretar otra vez
      const sitAck = () => new Promise((resolve) => {
        const timer = setTimeout(() => resolve({ ok: false, error: 'Timeout al sentarse' }), 4000);
        socketRef.current.emit('sitDown', {
          tableId,
          seatIndex: me ? mySeatIndex : selectedSeat,
          userId: user.id,
          username: user.username,
          avatar_url: user.avatar_url,
          buyInAmount,
        }, (response) => {
          clearTimeout(timer);
          resolve(response || { ok: true });
        });
      });
      let ack = await sitAck();
      if (!ack.ok && String(ack.error || '').includes('Timeout')) ack = await sitAck();

      if (!ack.ok) {
        await fetch(`${apiBase}/api/poker/cash-out`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
          body: JSON.stringify({ amount: buyInAmount }),
        }).catch(() => {});
        setUserBalance(prev => Number(prev) + Number(buyInAmount || 0));
        throw new Error(ack.error || 'No se pudo sentar. Buy-in reembolsado.');
      }

      setUserBalance(Number(data.newBalance) || 0);
      // 🔥 R5: saldo siempre fresco desde la wallet tras acreditar
      try {
        const wb = await fetch(`${apiBase}/api/wallet`, { headers: { Authorization: `Bearer ${token}` } });
        if (wb.ok) { const wd = await wb.json(); if (wd.balance_ntx !== undefined) setUserBalance(Number(wd.balance_ntx) || 0); }
      } catch (e) {}
      setShowBuyInModal(false);
      setIsSpectatorMode(false);
    } catch (err) {
      setError(err.message);
      setTimeout(() => setError(''), 4000);
    } finally {
      setIsBuyingIn(false);
      buyInInFlightRef.current = false;
    }
  };

  const handleRebuy = () => {
    if (isTournament) return; // 🔥 MTT: sin recargas en torneo
    socketRef.current?.emit('rebuy_practice');
    setError('Re-entrando con 400 fichas...');
    setTimeout(() => setError(''), 3000);
  };

  const action = (a, amount = 0) => {
    setError(''); setWinnerMsg('');
    setShowManualBet(false);
    socketRef.current?.emit('playerAction', { tableId, action: a, amount });
  };

  const toggleFullScreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch((err) => console.log(err.message));
    } else {
      if (document.exitFullscreen) document.exitFullscreen();
    }
    setIsSidebarOpen(false);
  };

  const handleRefresh = () => window.location.reload();

  const isHandInProgress = state.phase !== 'waiting' && state.phase !== 'showdown';
  const isShowdown = state.phase === 'showdown' && showdownData !== null;
  const isBroke = me && me.chips === 0 && !isHandInProgress;
  const isBettingPhase = state.seats.some(p => p !== null && p.currentBet > 0);
  const offset = mySeatIndex !== -1 ? mySeatIndex : 0;
  // 🔥 MTT: espejo del offset para los efectos (ref legible dentro de efectos)
  const offsetRef = useRef(0);
  useEffect(() => { offsetRef.current = offset; }, [offset]);
  const iAmWinner = isShowdown && showdownData?.winners?.some(w => w.username === user.username);
  // 🔊 MTT: sonido de victoria/derrota al mostrar el showdown (clon de MTT Sports)
  useEffect(() => {
    if (state.phase !== 'showdown' || !showdownData) return;
    const eng = soundEngineRef.current;
    if (!eng || !soundEnabledRef.current) return;
    const won = showdownData.winners?.some(w => w.username === user.username);
    if (won) eng.win(); else eng.lose();
  }, [state.phase]);

  useEffect(() => {
    if (isBroke && mySeatIndex !== -1 && !isSpectatorMode && !showBustModal) {
      setShowBustModal(true);
    }
  }, [isBroke, mySeatIndex, isSpectatorMode, showBustModal]);

  // 🔥 ANTI-CIEGAS (5-dic PM): si me toca actuar y NO tengo cartas, algo se
  // perdió por el camino (reconexión del socket — el móvil las hace a cada
  // rato — o backend viejo que no re-envía yourCards al reconectar). Pido la
  // re-sincronización UNA vez por calle re-enviando el join/reconexión: con el
  // backend nuevo el motor re-emite las cartas; con el viejo, esto lo fuerza.
  // (Colocado DESPUÉS de declararse isHandInProgress/isBroke: el array de
  // dependencias se evalúa en el render y antes lanzaba ReferenceError.)
    const blindResyncRef = useRef('');
    useEffect(() => {
      if (myCards.length > 0) { blindResyncRef.current = ''; return; }
      if (!(isMyTurn && isHandInProgress && mySeatIndex !== -1 && !isSpectatorMode && !isBroke)) return;
      const key = `${mySocketId}|${state.pot}|${state.communityCards.length}|${state.currentBet}`;
      if (blindResyncRef.current === key) return;
      blindResyncRef.current = key;
      // 🔥 (5-dic NOCHE): DOS intentos por calle — inmediato y a los 2.5s —
      // porque con el backend viejo la re-emisión de cartas al reconectar no
      // siempre llega al primer intento.
      const emitResync = () => {
        try {
          if (isPractice) socketRef.current?.emit('join_practice_table', { id: user.id, username: user.username, avatar_url: user.avatar_url });
          else if (!isTournament) socketRef.current?.emit('reconnect_player', { userId: user.id, tableId, username: user.username });
        } catch (e) {}
      };
      emitResync();
      const t = setTimeout(emitResync, 2500);
      return () => clearTimeout(t);
    }, [isMyTurn, isHandInProgress, myCards.length, mySeatIndex, mySocketId, state.pot, state.communityCards.length, state.currentBet]);

  return (
    <div
      className={animationsEnabled ? '' : 'no-animations'}
      style={{ height: '100vh', width: '100vw', backgroundColor: '#26282e', display: 'flex', flexDirection: 'column', overflow: 'hidden', fontFamily: '"Segoe UI", Roboto, Helvetica, Arial, sans-serif', position: 'relative', backgroundImage: 'radial-gradient(circle at 50% 42%, #3a3d45 0%, #2b2d34 52%, #1e1f26 100%)' }}
    >
      {/* 🔥 MTT: textura de tela oscura del fondo de la sala */}
      <div style={{
        position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 0,
        backgroundImage: `url(${import.meta.env.BASE_URL || '/'}mtt/img/rail-texture.png)`,
        backgroundSize: '420px', opacity: 0.35, mixBlendMode: 'overlay',
      }} />

      {/* 🔥 BARRA DE TIEMPO EN EL BORDE SUPERIOR 🔥 */}
      {isMyTurn && (
        <div style={{
          position: 'fixed', top: 0, left: 0,
          height: '6px',
          width: `${(turnTime / 50) * 100}%`,
          background: turnTime > 15 ? '#00e676' : '#ef4444',
          boxShadow: turnTime > 15 ? '0 0 10px #00e676' : '0 0 10px #ef4444',
          zIndex: 99999,
          transition: 'width 1s linear, background-color 0.3s'
        }} />
      )}

      <style>{`
        @keyframes popIn { 0% { transform: scale(0.5); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
        @keyframes dealCard { 0% { transform: translateY(-50px) scale(0.5); opacity: 0; } 100% { transform: translateY(0) scale(1); opacity: 1; } }
        @keyframes flipReveal { 0% { transform: perspective(1000px) rotateY(0deg); } 100% { transform: perspective(1000px) rotateY(180deg); } }
        @keyframes pulse-ring { 0% { box-shadow: 0 0 15px #7CFF00, 0 0 30px #7CFF00; } 50% { box-shadow: 0 0 25px #7CFF00, 0 0 50px #7CFF00; } 100% { box-shadow: 0 0 15px #7CFF00, 0 0 30px #7CFF00; } }
        @keyframes confettiFall { 0% { transform: translateY(0) rotate(0deg); opacity: 1; } 100% { transform: translateY(105vh) rotate(720deg); opacity: 0; } }
        @keyframes settingsPop { 0% { transform: scale(0.85); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
        /* 🔥 MTT: emoji con efecto — brota sobre el asiento, flota y se desvanece */
        @keyframes emoteFxPop {
          0%   { transform: translate(-50%, -50%) scale(0.3); opacity: 0; }
          18%  { transform: translate(-50%, -55%) scale(1.25); opacity: 1; }
          30%  { transform: translate(-50%, -60%) scale(1); opacity: 1; }
          70%  { transform: translate(-50%, -75%) scale(1.05); opacity: 1; }
          100% { transform: translate(-50%, -100%) scale(0.85); opacity: 0; }
        }
        /* 🔥 MTT: regalo que brota en el centro de la mesa para todos */
        @keyframes giftFxBurst {
          0%   { transform: translate(-50%, -50%) scale(0.2) rotate(-12deg); opacity: 0; }
          20%  { transform: translate(-50%, -50%) scale(1.35) rotate(4deg); opacity: 1; }
          35%  { transform: translate(-50%, -50%) scale(1) rotate(0deg); opacity: 1; }
          80%  { transform: translate(-50%, -58%) scale(1.08) rotate(-2deg); opacity: 1; }
          100% { transform: translate(-50%, -70%) scale(0.9) rotate(0deg); opacity: 0; }
        }
        @keyframes giftBannerIn {
          0%   { transform: translate(-50%, -14px); opacity: 0; }
          12%  { transform: translate(-50%, 0); opacity: 1; }
          88%  { transform: translate(-50%, 0); opacity: 1; }
          100% { transform: translate(-50%, -10px); opacity: 0; }
        }
        /* 🔥 MTT: destello dorado WIN del ganador en el showdown */
        @keyframes winBurstPop {
          0%   { transform: scale(0.3); opacity: 0; }
          55%  { transform: scale(1.15); opacity: 1; }
          100% { transform: scale(1); opacity: 1; }
        }
        /* 🔥 MTT REAL (MttTable.css): bounce-in exacto de MTT — se dispara al
           SENTARSE un jugador nuevo en la mesa */
        @keyframes mttBounceIn {
          0%   { opacity: 0; transform: scale3d(.3, .3, .3); }
          20%  { transform: scale3d(1.1, 1.1, 1.1); }
          40%  { transform: scale3d(.9, .9, .9); }
          60%  { opacity: 1; transform: scale3d(1.03, 1.03, 1.03); }
          80%  { transform: scale3d(.97, .97, .97); }
          100% { opacity: 1; transform: scale3d(1, 1, 1); }
        }
        /* 🔥 MTT: aro teal que pulsa una vez sobre el asiento que se acaba de ocupar */
        @keyframes mttSitGlow {
          0%   { box-shadow: 0 0 0 0 rgba(64, 224, 208, 0.85), 0 0 22px rgba(64, 224, 208, 0.6); }
          100% { box-shadow: 0 0 0 16px rgba(64, 224, 208, 0), 0 0 0 rgba(64, 224, 208, 0); }
        }
        /* 🔥 MTT (panel de acciones): slider con AGARRADERA BLANCA tipo píldora */
        .mtt-slider { -webkit-appearance: none; appearance: none; height: 10px; border-radius: 6px; background: linear-gradient(180deg, #14161b, #1d2027); outline: none; border: 1px solid rgba(255,255,255,0.08); }
        .mtt-slider::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 38px; height: 26px; border-radius: 9px; background: linear-gradient(180deg, #f7f8fa, #d9dbdf); border: none; box-shadow: 0 3px 6px rgba(0,0,0,0.55), inset 0 1px 0 #fff; cursor: pointer; }
        .mtt-slider::-moz-range-thumb { width: 38px; height: 26px; border-radius: 9px; background: linear-gradient(180deg, #f7f8fa, #d9dbdf); border: none; box-shadow: 0 3px 6px rgba(0,0,0,0.55); cursor: pointer; }
        .mtt-slider:disabled::-webkit-slider-thumb { background: linear-gradient(180deg, #5a5e66, #3a3d43); cursor: not-allowed; }
        /* 🔥 MTT: botones de sizing (2BB..6BB / All-In) */
        .mtt-sizing { background: #26282e; color: #e8eaee; border: 1px solid rgba(255,255,255,0.10); border-radius: 8px; font-weight: 600; cursor: pointer; padding: 7px 0; transition: background 0.15s; }
        .mtt-sizing:hover:enabled { background: #30333b; }
        .mtt-sizing:disabled { opacity: 0.45; cursor: not-allowed; }

        .no-animations * { animation: none !important; }

        .sidebar-item { display: flex; align-items: center; padding: 12px 20px; color: #e2e8f0; cursor: pointer; transition: background 0.2s; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.95rem; }
        .sidebar-item:hover { background-color: rgba(255,255,255,0.05); }
        .sidebar-item-icon { margin-right: 15px; display: flex; align-items: center; justify-content: center; width: 24px; }

        .sidebar-item-exit { border-bottom: 2px solid rgba(255,255,255,0.1); }
        .sidebar-item-back { border-bottom: 2px solid rgba(255,255,255,0.1); padding: 20px; font-weight: bold; }

        .settings-toggle { width: 50px; height: 28px; border-radius: 14px; position: relative; cursor: pointer; transition: background 0.2s; }
        .settings-toggle-circle { width: 22px; height: 22px; border-radius: 50%; background: #fff; position: absolute; top: 3px; transition: left 0.2s; box-shadow: 0 2px 4px rgba(0,0,0,0.4); }

        /* 🔥 MÓVIL: el panel de acciones queda FIJO al fondo (sin hacks de escala) */
        @media (max-width: 768px) {
          .action-panel {
            position: fixed !important;
            bottom: 0 !important;
            left: 0 !important;
            right: 0 !important;
            width: 100% !important;
          }
        }

        /* 🔥 VISUAL: feedback táctil en los botones de acción */
        .action-btn { touch-action: manipulation; transition: transform 0.08s ease, filter 0.15s ease; -webkit-tap-highlight-color: transparent; }
        .action-btn:active:not(:disabled) { transform: scale(0.96); filter: brightness(1.15); }
        .action-btn:disabled { cursor: not-allowed; }

        /* 🔥 VISUAL: brillo del jugador en turno sobre el nombre */
        .seat-name-turn { text-shadow: 0 0 8px rgba(124, 255, 0, 0.55); }
      `}</style>

      {/* 🎉 CONFETTI si gano el showdown */}
      {isShowdown && iAmWinner && animationsEnabled && <Confetti />}

      {/* HEADER IZQUIERDO: HAMBURGUESA + MUTE + CHAT (MÓVIL) + BOTÓN ESPECTADOR / SALIR
          🔥 (4-dic PM): baja por debajo de la barra superior completa */}
      <div className="top-left-menu" style={{ position: 'absolute', left: isMobile ? '8px' : '15px', top: isMobile ? '50px' : '58px', display: 'flex', alignItems: 'center', gap: isMobile ? '6px' : '8px', zIndex: 100, maxWidth: 'calc(100vw - 16px)', flexWrap: 'nowrap' }}>
        <div
          onClick={() => setIsSidebarOpen(true)}
          style={{ width: isMobile ? '36px' : '40px', height: isMobile ? '36px' : '40px', borderRadius: '50%', background: 'rgba(30,30,30,0.8)', display: 'flex', justifyContent: 'center', alignItems: 'center', cursor: 'pointer', color: '#fff', transition: '0.2s', border: '1px solid #444' }}
        >
          ☰
        </div>

        <button
          onClick={toggleSound}
          title={soundEnabled ? 'Silenciar sonido' : 'Activar sonido'}
          style={{
            width: isMobile ? '36px' : '40px', height: isMobile ? '36px' : '40px', borderRadius: '50%',
            background: soundEnabled ? 'rgba(30,30,30,0.8)' : 'rgba(200,30,30,0.8)',
            display: 'flex', justifyContent: 'center', alignItems: 'center',
            cursor: 'pointer', color: '#fff', fontSize: '1rem',
            border: '1px solid #444', transition: '0.2s'
          }}
        >
          {soundEnabled ? '🔊' : '🔇'}
        </button>

        {/* 🔥 MÓVIL: botón de chat/historial en la barra superior */}
        {isMobile && (
          <button
            onClick={() => setIsChatOpen(!isChatOpen)}
            style={{
              width: '36px', height: '36px', borderRadius: '50%',
              background: isChatOpen ? 'rgba(212,175,55,0.85)' : 'rgba(30,30,30,0.8)',
              display: 'flex', justifyContent: 'center', alignItems: 'center',
              cursor: 'pointer', color: '#fff', fontSize: '0.95rem', border: '1px solid #444'
            }}
          >
            💬
          </button>
        )}

        {mySeatIndex === -1 ? (
          isMobile ? (
            <div onClick={handleSpectatorPlus} style={{ display: 'flex', alignItems: 'center', background: '#E67E22', borderRadius: '18px', padding: '5px 10px', boxShadow: '0 4px 10px rgba(0,0,0,0.5)', cursor: 'pointer' }}>
              <span style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.72rem' }}>👀 +</span>
            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', background: '#E67E22', borderRadius: '20px', padding: '4px', paddingLeft: '15px', boxShadow: '0 4px 10px rgba(0,0,0,0.5)' }}>
              <span style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.9rem', marginRight: '10px' }}>Espectador</span>
              <div
                onClick={handleSpectatorPlus}
                style={{ width: '28px', height: '28px', borderRadius: '50%', background: '#27AE60', display: 'flex', justifyContent: 'center', alignItems: 'center', cursor: 'pointer', color: '#fff', fontSize: '1.2rem', fontWeight: 'bold', transition: '0.2s' }}
              >
                +
              </div>
            </div>
          )
        ) : (
          !isSpectatorMode && (
            <button onClick={handleStandUp} style={{ background: '#ef4444', color: '#fff', border: 'none', padding: isMobile ? '5px 9px' : '10px 20px', borderRadius: isMobile ? '16px' : '20px', fontWeight: 'bold', cursor: 'pointer', boxShadow: '0 4px 10px rgba(0,0,0,0.5)', transition: '0.2s', display: 'flex', alignItems: 'center', gap: isMobile ? '3px' : '8px', fontSize: isMobile ? '0.66rem' : '0.9rem', whiteSpace: 'nowrap' }}>
              <Icons.Exit /> {isMobile ? 'Levantarse' : 'Levantarse (Espectador)'}
            </button>
          )
        )}
        {/* 🔥 MINIATURA DE LA JUGADA (5-dic tarde, petición del usuario): anclada
            a ESTA fila — aparece SIEMPRE justo DEBAJO DE LOS ICONOS (☰ 🔊 💬 /
            Levantarse), en móvil y en escritorio. Vive dentro del flujo (sin
            portal ni position:fixed): imposible que desaparezca por capas. */}
        {(() => {
          const myBest = (myCards.length > 0 && state.communityCards.length >= 3)
            ? getBestHandFrontend(myCards, state.communityCards, gameType)
            : null;
          if (!myBest) return null;
          return (
            <div style={{ position: 'absolute', top: '100%', left: 0, marginTop: '8px', display: 'flex', alignItems: 'center', gap: '1px', background: 'rgba(16, 20, 28, 0.94)', padding: '2px 5px', borderRadius: '5px', border: '1px solid rgba(255,215,0,0.5)', boxShadow: '0 3px 8px rgba(0,0,0,0.8)', zIndex: 9999, whiteSpace: 'nowrap' }}>
              <span style={{ color: '#F5E663', fontWeight: '900', fontSize: isMobile ? '0.55rem' : '0.62rem', padding: '0 3px' }}>{myBest.name}</span>
              {myBest.cards.map((c, i) => <PlayingCard key={i} cardString={c} width={isMobile ? '13px' : '16px'} height={isMobile ? '18px' : '22px'} />)}
            </div>
          );
        })()}
      </div>

      {/* MENÚ LATERAL FLOTANTE */}
      {isSidebarOpen && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.7)', zIndex: 1000, display: 'flex' }} onClick={() => setIsSidebarOpen(false)}>
          <div style={{ width: '280px', height: '100%', background: '#1A1C23', borderRight: '1px solid #333', display: 'flex', flexDirection: 'column' }} onClick={(e) => e.stopPropagation()}>

            <div className="sidebar-item sidebar-item-back" onClick={() => { setIsSidebarOpen(false); if (onMinimize) onMinimize(); }}>
              <span className="sidebar-item-icon"><Icons.Back /></span> Volver al vestíbulo
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', paddingTop: '5px' }}>
              <div className="sidebar-item sidebar-item-exit" onClick={() => { setIsSidebarOpen(false); setShowExitConfirm(true); }}>
                <span className="sidebar-item-icon"><Icons.Exit /></span> Tabla de salida
              </div>
              <div className="sidebar-item" onClick={handleRefresh}>
                <span className="sidebar-item-icon"><Icons.Refresh /></span> Refrescar
              </div>
              <div className="sidebar-item" onClick={toggleFullScreen}>
                <span className="sidebar-item-icon"><Icons.Fullscreen /></span> Pantalla completa
              </div>
              <div className="sidebar-item" onClick={() => { setIsSidebarOpen(false); setIsSettingsOpen(true); }}>
                <span className="sidebar-item-icon"><Icons.Settings /></span> Ajustes de Mesa
              </div>
            </div>

          </div>
        </div>
      )}

      {/* INFO DE LA MESA
          🔥 (4-dic PM): BARRA SUPERIOR COMPLETA — el banner ya no es un cuadro
          en la esquina: ocupa TODO el ancho superior (nombre a la izquierda,
          variante + ciegas + jugadores + reloj a la derecha) */}
      <div className="table-info-box" style={{ position: 'absolute', top: 0, left: 0, right: 0, zIndex: 100, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', background: 'linear-gradient(180deg, rgba(11,18,32,0.97), rgba(7,11,22,0.97))', borderBottom: '1px solid rgba(212,175,55,0.55)', boxShadow: '0 4px 14px rgba(0,0,0,0.6)', padding: isMobile ? '5px 12px' : '8px 18px' }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', minWidth: 0 }}>
          <h2 style={{ margin: 0, color: '#D4AF37', fontSize: isMobile ? '0.9rem' : '1.2rem', fontWeight: '900', whiteSpace: 'nowrap' }}>RoyalBET</h2>
          <span style={{ color: '#9fb3c8', fontSize: isMobile ? '0.62rem' : '0.82rem', fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{tableName}</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: isMobile ? '8px' : '14px', flexWrap: 'wrap', justifyContent: 'flex-end' }}>
          <span style={{
            padding: isMobile ? '1px 7px' : '2px 10px', borderRadius: '10px',
            fontSize: isMobile ? '0.58rem' : '0.72rem', fontWeight: 'bold',
            background: isOmaha ? 'rgba(59,130,246,0.18)' : (isShortDeck ? 'rgba(168,85,247,0.18)' : 'rgba(0,230,118,0.12)'),
            border: isOmaha ? '1px solid rgba(59,130,246,0.55)' : (isShortDeck ? '1px solid rgba(168,85,247,0.55)' : '1px solid rgba(0,230,118,0.45)'),
            color: isOmaha ? '#60a5fa' : (isShortDeck ? '#c084fc' : '#00e676'),
            letterSpacing: '0.4px', whiteSpace: 'nowrap'
          }}>
            {gameTypeLabel}
          </span>
          <span style={{ color: '#fff', fontSize: isMobile ? '0.62rem' : '0.85rem', whiteSpace: 'nowrap' }}>
            {isTournament
              ? <span style={{ color: '#00e676' }}>Nv.{state.blindLevel || 1} · {state.smallBlind}/{state.bigBlind}</span>
              : isPractice ? <span style={{ color: '#00e676' }}>Freeroll</span> : <span style={{ color: '#00e676' }}>{state.smallBlind}/{state.bigBlind} NTX-20</span>}
          </span>
          <span className="players" style={{ color: '#aaa', fontSize: isMobile ? '0.6rem' : '0.8rem', whiteSpace: 'nowrap' }}>
            {isTournament
              ? `Vivos: ${state.seats.filter(p => p !== null && p.chips > 0).length}`
              : `👥 ${state.seats.filter(p => p).length} / ${state.seats.length}`}
          </span>
          {isMyTurn && (
            <span style={{ color: turnTime > 15 ? '#00e676' : '#ef4444', fontSize: isMobile ? '0.85rem' : '1.1rem', fontWeight: 'bold', animation: turnTime <= 10 ? 'pulse-ring 1s infinite' : 'none' }}>
              ⏱️ {turnTime}s
            </span>
          )}
        </div>
      </div>

      {/* ALERTAS CENTRALES — 🔥 FIX móvil: antes top 80px y el banner "Ganó:"
          quedaba solapado por la caja de información (top-derecha) */}
      <div style={{ position: 'absolute', top: isMobile ? '196px' : '80px', width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '5px', zIndex: 50, pointerEvents: 'none' }}>
        {error && <span style={{ color: '#fff', fontWeight: 'bold', background: 'rgba(211, 47, 47, 0.9)', padding: '5px 15px', borderRadius: '15px' }}>{error}</span>}
        {winnerMsg && <span style={{ color: '#000', fontWeight: 'bold', background: 'rgba(0, 230, 118, 0.9)', padding: '5px 15px', borderRadius: '15px' }}>{winnerMsg}</span>}
        {blindMsg && <span style={{ color: '#fff', fontWeight: 'bold', background: 'rgba(59, 130, 246, 0.9)', padding: '5px 15px', borderRadius: '15px' }}>{blindMsg}</span>}
      </div>

      {/* CONTENEDOR PRINCIPAL DE LA MESA */}
      <div style={{ flex: 1, display: 'flex', justifyContent: 'center', alignItems: 'center', position: 'relative', overflow: 'hidden' }}>

        {/* 🔥 MÓVIL: mesa fluida que ocupa la pantalla (sin transform:scale hack)
            🔥 MTT móvil (captura 12-dic): en retrato la mesa es MÁS ALTA y REDONDA */}
        <div className="table-wrapper" style={{ position: 'relative', ...(isMobile ? { width: '96vw', maxWidth: '520px', height: 'min(64vh, 520px)' } : { width: 'min(1000px, 94vw)', height: 'min(550px, calc(100vh - 230px))' }) }}>

          {/* 🔥 MTT (capturas 12-dic): mesa idéntica a MTT Sports — rail ANTRACITA
              con textura de fieltro oscuro, paño VERDE con luz radial, doble logo
              de marca de agua, texto de la sala al centro y mazo rojo del dealer */}
          <div style={{
            position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
            background: 'linear-gradient(180deg, #2b2e35 0%, #20222a 55%, #17181e 100%)',
            borderRadius: isMobile ? '190px' : '275px',
            border: isMobile ? '5px solid #101116' : '8px solid #101116',
            boxShadow: '0 40px 80px rgba(0,0,0,1), 0 10px 30px rgba(0,0,0,0.8), inset 0 2px 3px rgba(255,255,255,0.10), inset 0 -6px 14px rgba(0,0,0,0.65)'
          }}>
            {/* Textura de fieltro del rail (textura real de MTT: rail-texture.png) */}
            <div style={{
              position: 'absolute', inset: 0, borderRadius: 'inherit',
              backgroundImage: `url(${import.meta.env.BASE_URL || '/'}mtt/img/rail-texture.png)`,
              backgroundSize: '340px', opacity: 0.5, mixBlendMode: 'overlay',
              pointerEvents: 'none',
            }} />
            <div style={{
              width: '100%', height: '100%',
              background: 'linear-gradient(180deg, #34373f 0%, #24262e 100%)',
              borderRadius: isMobile ? '182px' : '267px',
              padding: isMobile ? '4px' : '6px',
              boxSizing: 'border-box',
              position: 'relative',
            }}>
              {/* Línea de acento dorada fina entre rail y paño (detalle MTT) */}
              <div style={{
                width: '100%', height: '100%',
                borderRadius: isMobile ? '176px' : '260px',
                border: '1.5px solid rgba(212,175,55,0.35)',
                background: isOmaha
                  ? 'radial-gradient(ellipse at center, #2b6fae 0%, #1a4a7d 45%, #0d2c50 100%)'
                  : (isShortDeck
                    ? 'radial-gradient(ellipse at center, #5b3a8e 0%, #3c2568 45%, #1d1035 100%)'
                    : 'radial-gradient(ellipse at center, #3a9c68 0%, #256d45 45%, #145233 100%)'),
                boxShadow: 'inset 0 0 100px rgba(0,0,0,0.55), inset 0 0 26px rgba(0,0,0,0.4), inset 0 4px 16px rgba(255,255,255,0.10)',
                position: 'relative',
                overflow: 'hidden'
              }}>
                {/* Textura del paño (patrón real de MTT con palos, baja opacidad) */}
                <div style={{
                  position: 'absolute', inset: 0,
                  backgroundImage: `url(${import.meta.env.BASE_URL || '/'}mtt/img/felt-pattern.png)`,
                  backgroundSize: '520px', opacity: 0.18, mixBlendMode: 'overlay',
                  pointerEvents: 'none',
                }} />
                {/* 🔥 VISUAL: haz de luz del dealer hacia el centro (como MTT) */}
                <div style={{
                  position: 'absolute', top: '-6%', left: '50%', transform: 'translateX(-50%)',
                  width: isMobile ? '42%' : '30%', height: '62%',
                  background: 'linear-gradient(180deg, rgba(255,255,255,0.12) 0%, rgba(255,255,255,0.03) 55%, transparent 100%)',
                  clipPath: 'polygon(42% 0%, 58% 0%, 100% 100%, 0% 100%)',
                  pointerEvents: 'none', opacity: 0.55,
                }} />
                {/* 🔥 VISUAL: halo suave detrás de las cartas comunitarias */}
                <div style={{
                  position: 'absolute', top: '40%', left: '50%', transform: 'translate(-50%, -50%)',
                  width: isMobile ? '60%' : '52%', height: isMobile ? '38%' : '42%',
                  borderRadius: '50%',
                  background: 'radial-gradient(ellipse at center, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.035) 45%, transparent 70%)',
                  pointerEvents: 'none'
                }} />
                {/* 🔥 MTT: doble logo de marca de agua — en RETRATO móvil va uno
                    ARRIBA y otro ABAJO del centro (como la app real de MTT) */}
                {[{ left: '13%', mt: '26%' }, { right: '13%', mt: '58%' }].map((pos, i) => (
                  <div key={i} style={{
                    position: 'absolute', top: isMobile ? pos.mt : '38%', ...pos,
                    color: 'rgba(255,255,255,0.13)', textAlign: 'center',
                    fontWeight: '900', fontStyle: 'italic',
                    fontSize: isMobile ? '1.15rem' : '3.2rem', lineHeight: 0.95,
                    letterSpacing: isMobile ? '1px' : '6px', userSelect: 'none', pointerEvents: 'none',
                    textShadow: '0 2px 6px rgba(0,0,0,0.25)', whiteSpace: 'nowrap',
                  }}>
                    ROYALBET<br />
                    <span style={{ fontSize: isMobile ? '0.72rem' : '2rem', letterSpacing: isMobile ? '3px' : '12px', fontWeight: '700' }}>SPORTS</span>
                  </div>
                ))}
                {/* 🔥 MTT: texto de la sala al centro (Players / Blinds / mesa) */}
                <div style={{
                  position: 'absolute', top: '52%', left: '50%', transform: 'translate(-50%, -50%)',
                  textAlign: 'center', color: 'rgba(9, 44, 26, 0.55)',
                  fontWeight: 'bold', userSelect: 'none', pointerEvents: 'none', whiteSpace: 'nowrap',
                }}>
                  <div style={{ fontSize: isMobile ? '0.6rem' : '0.85rem' }}>Players {SEAT_COUNT} - Max</div>
                  <div style={{ fontSize: isMobile ? '0.6rem' : '0.85rem' }}>Blinds: {state.smallBlind}/{state.bigBlind}</div>
                  <div style={{ fontSize: isMobile ? '0.72rem' : '1.05rem' }}>{gameTypeLabel.replace(' · 4 cartas', '')} {state.smallBlind}/{state.bigBlind} {isTournament ? 'MTT' : 'NTX-20'}</div>
                </div>
                {/* 🔥 MTT: mazo rojo del dealer (dorso real) a la derecha de la línea superior */}
                <div style={{
                  position: 'absolute', top: isMobile ? '9%' : '8%', left: '58%',
                  display: 'flex', zIndex: 4, pointerEvents: 'none',
                }}>
                  {[2, 1, 0].map(i => (
                    <div key={i} style={{
                      width: isMobile ? '26px' : '42px', height: isMobile ? '36px' : '58px',
                      marginLeft: i > 0 ? `-${isMobile ? '22px' : '36px'}` : 0,
                      backgroundImage: `url(${import.meta.env.BASE_URL || '/'}mtt/img/card-back.png)`,
                      backgroundSize: '100% 100%',
                      borderRadius: '4px',
                      boxShadow: '0 3px 8px rgba(0,0,0,0.6)',
                    }} />
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* CARTEL DE ESPERANDO JUGADORES */}
          {state.phase === 'waiting' && mySeatIndex !== -1 && state.seats.filter(p => p !== null).length < 2 && (
            <div style={{
              position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)',
              background: 'rgba(0,0,0,0.85)', padding: '20px 40px', borderRadius: '15px',
              border: '1px solid #D4AF37', color: '#D4AF37', textAlign: 'center', zIndex: 10,
              boxShadow: '0 10px 30px rgba(0,0,0,0.8)'
            }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 'bold' }}>Esperando Jugadores...</h3>
              <p style={{ margin: '5px 0 0 0', color: '#ccc', fontSize: '0.9rem' }}>El juego comenzará cuando haya 2 o más jugadores.</p>
            </div>
          )}

          {/* POT Y CARTAS COMUNITARIAS
              🔥 VISUAL: POT UNIFICADO — antes había un marcador "Pot" arriba y
              una torre de fichas debajo que tapaba las cartas. Ahora las fichas
              viven EN FILA dentro del mismo marcador (hasta 2 filas de 6). */}
          <div style={{ position: 'absolute', top: '40%', left: '50%', transform: 'translate(-50%, -50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 5 }}>
            <PotDisplay amount={state.pot} isMobile={isMobile} />
            <div style={{ display: 'flex', gap: isMobile ? '4px' : '8px', minHeight: isMobile ? '62px' : '110px', marginTop: isMobile ? '6px' : '10px' }}>
              {state.communityCards.map((card, i) => <PlayingCard key={i} cardString={card} width={isMobile ? '44px' : '85px'} height={isMobile ? '60px' : '115px'} animate={true} />)}
            </div>
          </div>

          {/* 🔥 MTT: CAPA DE EFECTOS — emojis y regalos animados sobre la mesa */}
          {tableFx.map(fx => {
            if (fx.kind === 'gift') {
              return (
                <div key={fx.id} style={{
                  position: 'absolute', top: '42%', left: '50%', zIndex: 60, pointerEvents: 'none',
                  display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px',
                  animation: 'giftFxBurst 2.9s ease-out forwards',
                }}>
                  <span style={{ fontSize: isMobile ? '2.6rem' : '3.6rem', lineHeight: 1, filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.7))' }}>{fx.emoji}</span>
                  <span style={{ background: 'rgba(10,14,18,0.9)', border: '1px solid #D4AF37', color: '#fff', fontSize: '0.72rem', padding: '3px 10px', borderRadius: '12px', whiteSpace: 'nowrap' }}>
                    {fx.username}
                  </span>
                </div>
              );
            }
            const vs = fx.visualSeat;
            if (vs == null) return null;
            const pos = (isMobile ? mobileSeatPositions : seatPositions)[vs] || { top: '50%', left: '50%' };
            const style = { ...pos };
            if (!style.transform) style.transform = 'translate(-50%, -50%)';
            else style.transform = style.transform + ' translate(-50%, -50%)';
            return (
              <div key={fx.id} style={{
                position: 'absolute', zIndex: 70, pointerEvents: 'none',
                display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '2px',
                animation: 'emoteFxPop 2.5s ease-out forwards',
                ...style,
              }}>
                <span style={{ fontSize: isMobile ? '1.9rem' : '2.5rem', lineHeight: 1, filter: 'drop-shadow(0 5px 12px rgba(0,0,0,0.75))' }}>{fx.emoji}</span>
                <span style={{ color: '#cfd8e3', fontSize: '0.62rem', fontWeight: 600, textShadow: '0 2px 4px rgba(0,0,0,0.9)', whiteSpace: 'nowrap' }}>{fx.username}</span>
              </div>
            );
          })}

          {/* Banner de regalo (MTT: aviso para toda la mesa) */}
          {giftBanner && (
            <div style={{
              position: 'absolute', top: '9%', left: '50%', zIndex: 80, pointerEvents: 'none',
              background: 'linear-gradient(90deg, rgba(20,26,34,0.95), rgba(30,38,48,0.95))',
              border: '1px solid rgba(212,175,55,0.55)', borderRadius: '20px',
              padding: '7px 18px', whiteSpace: 'nowrap', maxWidth: '92%',
              animation: 'giftBannerIn 3.4s ease-out forwards',
            }}>
              <span style={{ color: '#e2b04a', fontWeight: 'bold', fontSize: '0.82rem' }}>{giftBanner.text}</span>
            </div>
          )}

          {/* 🔥 MTT: destello dorado "WIN" sobre el asiento del ganador (showdown) */}
          {isShowdown && animationsEnabled && (showdownData?.winners || []).map((w, wi) => {
            const rIdx = state.seats.findIndex(p => p?.username === w.username);
            const vs = visualSeatFor(rIdx);
            if (vs == null) return null;
            const pos = (isMobile ? mobileSeatPositions : seatPositions)[vs] || { top: '50%', left: '50%' };
            const st = { ...pos }; st.transform = (st.transform ? st.transform + ' ' : '') + 'translate(-50%, -50%)';
            return (
              <div key={`win-${wi}-${w.username}`} style={{ position: 'absolute', zIndex: 85, pointerEvents: 'none', animation: 'winBurstPop 0.5s ease-out both', ...st }}>
                <div style={{
                  background: 'radial-gradient(circle, rgba(255,215,0,0.30), rgba(255,215,0,0) 72%)',
                  borderRadius: '50%', width: isMobile ? '66px' : '88px', height: isMobile ? '66px' : '88px',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  boxShadow: '0 0 26px rgba(255,193,7,0.55)',
                }}>
                  <span style={{ color: '#ffd700', fontWeight: '900', fontSize: isMobile ? '0.95rem' : '1.25rem', textShadow: '0 2px 6px rgba(120,70,0,0.9)', letterSpacing: '2px' }}>WIN</span>
                </div>
              </div>
            );
          })}

          {/* 🔥 MTT: mensaje de resultado de la mano (ganas/pierdes), visible hasta la próxima mano */}
          {isShowdown && mySeatIndex !== -1 && (
            <div style={{
              position: 'absolute', top: '17%', left: '50%', transform: 'translateX(-50%)', zIndex: 86, pointerEvents: 'none',
              background: iAmWinner ? 'linear-gradient(90deg, rgba(18,74,42,0.95), rgba(28,104,58,0.95))' : 'linear-gradient(90deg, rgba(88,24,24,0.95), rgba(126,34,34,0.95))',
              border: `1px solid ${iAmWinner ? 'rgba(124,255,0,0.5)' : 'rgba(239,68,68,0.55)'}`,
              borderRadius: '18px', padding: '8px 20px', whiteSpace: 'nowrap', maxWidth: '90%',
            }}>
              <span style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.85rem' }}>
                {iAmWinner ? '🏆 ¡Ganaste la mano!' : '😮 Perdiste la mano — suerte en la próxima'}
              </span>
            </div>
          )}

          {/* 🔊 MTT: píldora para activar el sonido (clon de "click to enable sound") */}
          {soundGate && (
            <div onClick={() => { setSoundGate(false); try { soundEngineRef.current?.click(); } catch (e) {} }} style={{
              position: 'absolute', bottom: '17%', left: '50%', transform: 'translateX(-50%)', zIndex: 90,
              background: 'rgba(10,12,16,0.92)', border: '1px solid #3a4552', borderRadius: '10px',
              padding: '7px 16px', cursor: 'pointer', whiteSpace: 'nowrap', maxWidth: '92%',
            }}>
              <span style={{ color: '#cfd8e3', fontSize: '0.78rem' }}>🔊 Debido a las restricciones del navegador, haz clic para activar el sonido.</span>
            </div>
          )}

          {/* JUGADORES */}
          {Array.from({ length: state.seats.length }).map((_, visualIndex) => {
            const totalSeats = state.seats.length;
            const realIndex = (offset + visualIndex) % totalSeats;
            const player = state.seats[realIndex];
            const pos = (isMobile ? mobileSeatPositions : seatPositions)[visualIndex] || {};
            const betPos = (isMobile ? mobileBetPositions : betPositions)[visualIndex] || {};
            const isTurn = player?.socketId === state.currentTurn;
            const isMe = player?.socketId === mySocketId;
            const showdownPlayer = isShowdown ? showdownData.all.find(p => p.username === player?.username) : null;
            const isWinner = isShowdown ? showdownData.winners.some(w => w.username === player?.username) : false;

            // 🔥 (5-dic NOCHE, petición del usuario): MI asiento VUELVE a la mesa
            // en móvil — antes se ocultaba (se veían solo 8 asientos y mi
            // identidad vivía en un portal inferior que fallaba). Ahora el seat
            // se pinta como los demás: cartas en abanico desde el asiento y
            // avatar solo cuando no hay cartas — en MÓVIL y en ESCRITORIO.

            const avatarUrl = player?.avatar_url ? player.avatar_url : `https://api.dicebear.com/7.x/adventurer/svg?seed=${player?.username || 'player'}`;

            // 🔥 (5-dic tarde, petición del usuario): UNA SOLA regla de asiento
            // para TODOS (mío y rivales), en móvil y escritorio:
            // · durante la mano el asiento muestra las CARTAS EN ABANICO en el
            //   lugar del avatar (mías reveladas, rivales boca abajo)
            // · en el showdown, el abanico con las cartas reveladas
            // · el avatar SOLO se muestra cuando el jugador no tiene cartas
            const showMyCardsFan = isMe && myCards.length > 0 && isHandInProgress && !isBroke && !isSpectatorMode;
            const rivalFanActive = !isMe && !!player && realIndex !== mySeatIndex && isHandInProgress && player.status !== 'folded' && player.chips > 0;
            const seatRevealedFan = isShowdown && !!showdownPlayer;
            const seatShowsFan = showMyCardsFan || rivalFanActive || seatRevealedFan;

            // 🔥 REGLAS: número de cartas ocultas de un rival = cartas en mano
            // de la variante (4 en Omaha, 2 en Hold'em/Short Deck)
            const rivalHiddenCards = Array.from({ length: holeCardsCount });

            return (
              <div key={visualIndex}>

                {/* ASIENTO — 🔥 MTT: bounce-in real al sentarse un jugador */}
                <div
                  style={{
                    position: 'absolute', ...pos, zIndex: 20, display: 'flex', flexDirection: 'column', alignItems: 'center',
                    animation: sitFxSeats[visualIndex] && animationsEnabled ? 'mttBounceIn 0.7s cubic-bezier(0.215, 0.61, 0.355, 1) both' : undefined,
                  }}
                >
                  {player ? (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: player.status === 'folded' ? 0.4 : 1, transition: 'all 0.2s' }}>

                      {/* 🔥 MTT (capturas 12-dic): píldora de ACCIÓN/POSICIÓN encima
                          del asiento — Fold / Check / All-In / Small Blind / Big Blind */}
                      {(() => {
                        let pill = null;
                        if (player.status === 'folded') pill = { t: 'Fold', c: '#e8eaee' };
                        else if (player.status === 'all-in') pill = { t: 'All-In', c: '#ff5c5c' };
                        else if (isHandInProgress && state.communityCards.length === 0 && player.currentBet > 0) {
                          const total = state.seats.length;
                          const sbIdx = (state.dealerIndex + 1) % total;
                          const bbIdx = (state.dealerIndex + 2) % total;
                          if (realIndex === sbIdx) pill = { t: 'Small Blind', c: '#e8eaee' };
                          else if (realIndex === bbIdx) pill = { t: 'Big Blind', c: '#e8eaee' };
                        }
                        if (!pill) return null;
                        return (
                          <div style={{
                            position: 'absolute', top: '-24px', left: '50%', transform: 'translateX(-50%)', zIndex: 24,
                            background: 'rgba(14, 16, 20, 0.92)', border: pill.t === 'All-In' ? '1px solid rgba(255,92,92,0.5)' : '1px solid rgba(255,255,255,0.14)',
                            color: pill.c, fontWeight: 'bold', fontSize: isMobile ? '0.6rem' : '0.78rem',
                            padding: '2px 12px', borderRadius: '14px', whiteSpace: 'nowrap',
                            boxShadow: '0 4px 10px rgba(0,0,0,0.6)',
                          }}>{pill.t}</div>
                        );
                      })()}

                      {/* 🔥 RANURA DEL ASIENTO (5-dic tarde): abanico EN LUGAR del
                          avatar mientras haya cartas — mías reveladas, rivales
                          boca abajo, y en el showdown las reveladas de cada uno.
                          El avatar SOLO vuelve cuando el jugador no tiene cartas.
                          🔥 (5-dic tarde PM): asientos más COMPACTOS (petición:
                          eran tan grandes que tapaban la píldora de apuesta). */}
                      <div style={{ position: 'relative', order: 0 }}>
                        {/* 🔥 R12: abanico LADO A LADO (flex) — el esquema viejo
                            (offsets absolutos de 18-26px sobre cartas de 58px)
                            dejaba la segunda carta casi tapada. Ahora cada carta
                              muestra ~2/3: solape suave + giro leve, PC y móvil. */}
                        {seatShowsFan ? (
                          <div style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center', width: isMobile ? '72px' : '104px', height: isMobile ? '50px' : '68px', zIndex: 15 }}>
                            {seatRevealedFan ? (
                              showdownPlayer.cards.map((c, i, arr) => (
                                <PlayingCard key={i} cardString={c} width={arr.length > 2 ? (isMobile ? '20px' : '30px') : (isMobile ? '26px' : '40px')} height={arr.length > 2 ? (isMobile ? '29px' : '43px') : (isMobile ? '37px' : '55px')}
                                  style={{ marginLeft: i === 0 ? 0 : (arr.length > 2 ? (isMobile ? -8 : -11) : (isMobile ? -8 : -12)), transform: `rotate(${(i - (arr.length - 1) / 2) * 6}deg)`, zIndex: i }} reveal={true} />
                              ))
                            ) : !isMe ? (
                              rivalHiddenCards.map((_, i, arr) => (
                                <PlayingCard key={i} hidden width={arr.length > 2 ? (isMobile ? '24px' : '34px') : (isMobile ? '30px' : '44px')} height={arr.length > 2 ? (isMobile ? '34px' : '48px') : (isMobile ? '42px' : '60px')}
                                  style={{ marginLeft: i === 0 ? 0 : (arr.length > 2 ? (isMobile ? -9 : -12) : (isMobile ? -10 : -14)), transform: `rotate(${(i - (arr.length - 1) / 2) * 6}deg)`, zIndex: i }} animate={true} />
                              ))
                            ) : (
                              myCards.map((c, i, arr) => (
                                <PlayingCard key={i} cardString={c} width={arr.length > 2 ? (isMobile ? '28px' : '44px') : (isMobile ? '38px' : '58px')} height={arr.length > 2 ? (isMobile ? '40px' : '61px') : (isMobile ? '52px' : '78px')}
                                  style={{ marginLeft: i === 0 ? 0 : (arr.length > 2 ? (isMobile ? -10 : -14) : (isMobile ? -12 : -18)), transform: `rotate(${(i - (arr.length - 1) / 2) * 6}deg)`, zIndex: i }} animate={true} />
                              ))
                            )}
                          </div>
                        ) : (
                          <>
                            <div style={{
                              width: isMobile ? '44px' : '64px', height: isMobile ? '44px' : '64px', borderRadius: '50%', background: '#111',
                              // 🔥 MTT (capturas 12-dic): anillo VERDE NEÓN para rivales,
                              // DORADO para MÍ cuando es mi turno
                              border: isWinner ? '3px solid #e2b04a' : (isTurn ? `3px solid ${isMe ? '#e2b04a' : '#7CFF00'}` : '3px solid #26282e'),
                              display: 'flex', justifyContent: 'center', alignItems: 'center',
                              boxShadow: isWinner ? '0 0 25px rgba(226, 176, 74, 0.8)' : (isTurn ? `0 0 20px ${isMe ? '#e2b04a' : '#7CFF00'}` : '0 10px 20px rgba(0,0,0,0.9)'),
                              position: 'relative', overflow: 'hidden', zIndex: 2,
                              animation: sitFxSeats[visualIndex] && animationsEnabled ? 'mttSitGlow 1.2s ease-out 1' : undefined,
                            }}>
                              <img src={avatarUrl} alt="avatar" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                              {/* 🔥 MTT: contador de segundos DENTRO del avatar en turno */}
                              {isTurn && !seatShowsFan && (
                                <div style={{
                                  position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
                                  background: 'rgba(0,0,0,0.45)', color: '#fff', fontWeight: '900',
                                  fontSize: isMobile ? '1.05rem' : '1.5rem', textShadow: '0 2px 5px rgba(0,0,0,0.9)', zIndex: 4,
                                }}>{turnTime}</div>
                              )}
                            </div>
                            {isTurn && !isShowdown && (
                              <svg style={{ position: 'absolute', top: '-5px', left: '-5px', width: isMobile ? '54px' : '74px', height: isMobile ? '54px' : '74px', transform: 'rotate(-90deg)', zIndex: 3 }}>
                                <circle cx={isMobile ? 27 : 37} cy={isMobile ? 27 : 37} r={isMobile ? 24 : 33} stroke={isMe ? '#e2b04a' : '#7CFF00'} strokeWidth="4" fill="none" strokeDasharray={isMobile ? 151 : 207} strokeDashoffset={(isMobile ? 151 : 207) - (turnTime / 50) * (isMobile ? 151 : 207)} style={{ transition: 'stroke-dashoffset 1s linear', filter: `drop-shadow(0 0 5px ${isMe ? '#e2b04a' : '#7CFF00'})` }} />
                              </svg>
                            )}
                          </>
                        )}

                        {/* El botón de DEALER vive en la ranura: se ve igual sobre
                            el avatar o sobre el abanico de cartas */}
                        {realIndex === state.dealerIndex && (
                          <div style={{ position: 'absolute', bottom: '-5px', right: '-5px', background: '#fff', color: '#000', borderRadius: '50%', width: isMobile ? '18px' : '24px', height: isMobile ? '18px' : '24px', fontSize: isMobile ? '0.6rem' : '0.85rem', fontWeight: 'bold', display: 'flex', justifyContent: 'center', alignItems: 'center', border: '2px solid #000', zIndex: 21 }}>D</div>
                        )}
                      </div>

                      {/* Caja de Nombre y Fichas — 🔥 MTT (capturas 12-dic): píldora
                          negra translúcida, nombre blanco y STACK en AMARILLO */}
                      <div style={{ order: 1, background: 'rgba(12, 13, 17, 0.88)', color: '#fff', fontSize: isMobile ? '0.58rem' : '0.78rem', padding: isMobile ? '2px 6px' : '3px 9px', borderRadius: isMobile ? '6px' : '8px', marginTop: isMobile ? '-8px' : '-10px', width: 'auto', minWidth: isMobile ? '54px' : '76px', textAlign: 'center', border: isTurn ? `1px solid ${isMe ? '#e2b04a' : 'rgba(124,255,0,0.7)'}` : '1px solid rgba(255,255,255,0.10)', zIndex: 20, display: 'flex', flexDirection: 'column', alignItems: 'center', boxShadow: '0 4px 8px rgba(0,0,0,0.8)' }}>
                        <span className={isTurn ? 'seat-name-turn' : undefined} style={{ fontWeight: 'bold', color: isTurn ? '#fff' : '#d6d9de', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: isMobile ? '52px' : '72px' }}>{player.username}</span>
                        <span style={{ color: '#ffd966', fontWeight: '900', fontSize: isMobile ? '0.66rem' : '0.9rem' }}>{player.chips}</span>
                      </div>

                      {/* 🔥 (5-dic tarde): la miniatura de la jugada ya NO va en el
                          asiento (chocaba con la caja y con el botón ⌃ del panel) —
                          vive SOLO bajo la fila de iconos de arriba a la izquierda */}

                      {/* 🔥 REGLAS: recordatorio de Omaha sobre MIS cartas (zona libre
                          del paño; debajo de las cartas se cortaba con el borde) */}
                      {isMe && isOmaha && myCards.length > 0 && !isBroke && !isSpectatorMode && !isMobile && (
                        <div style={{
                          position: 'absolute', top: '-30px', left: '50%', transform: 'translateX(-50%)',
                          whiteSpace: 'nowrap', background: 'rgba(11,18,32,0.92)', border: '1px solid rgba(59,130,246,0.55)',
                          color: '#60a5fa', fontSize: '0.68rem', fontWeight: 'bold', padding: '2px 10px', borderRadius: '10px', zIndex: 25
                        }}>
                          Usa exactamente 2 de tus 4 cartas
                        </div>
                      )}

                    </div>
                  ) : (
                    <div
                      onClick={() => !isBuyingIn && handleSeatClick(realIndex)}
                      style={{
                        width: isMobile ? '40px' : '64px', height: isMobile ? '40px' : '64px', borderRadius: '50%', background: '#1a1c21',
                        border: '2px solid #34373f', display: 'flex', justifyContent: 'center', alignItems: 'center',
                        cursor: (mySeatIndex !== -1 || isBuyingIn) ? 'default' : 'pointer',
                        boxShadow: 'inset 0 4px 10px rgba(0,0,0,0.8)', transition: 'all 0.2s', pointerEvents: 'auto', zIndex: 30
                      }}
                      onMouseOver={(e) => { if (mySeatIndex === -1 && !isBuyingIn) e.currentTarget.style.border = '2px solid #e2b04a'; }}
                      onMouseOut={(e) => { if (mySeatIndex === -1 && !isBuyingIn) e.currentTarget.style.border = '2px solid #34373f'; }}
                    >
                      <span style={{ fontSize: isMobile ? '1.2rem' : '2rem', color: '#4d525c', fontWeight: '300', userSelect: 'none' }}>+</span>
                    </div>
                  )}
                </div>

                {player && player.currentBet > 0 && (
                  /* 🔥 VISUAL (estilo Governor of Poker): fichas + UNA píldora
                     oscura con el monto (la píldora integrada de ChipStack,
                     debajo de las fichas). La píldora extra a la derecha se
                     eliminó: se duplicaba el monto ("10 / 10") y quedaba
                     oculta tras la caja de nombre o el avatar del asiento. */
                  <div style={{ position: 'absolute', ...betPos, zIndex: 45 }}>
                    <ChipStack amount={player.currentBet} small={isMobile} />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* ZONA INFERIOR: CHAT + BOTONES (solo escritorio) */}
      {!isMobile && (
      <div style={{ position: 'absolute', bottom: '20px', left: '20px', zIndex: 100, display: 'flex', flexDirection: 'column', gap: '10px' }}>

        <button onClick={() => { setIsHistoryOpen(!isHistoryOpen); setIsChatOpen(false); }} style={{ alignSelf: 'flex-start', background: '#0B1220', color: '#fff', border: '1px solid #333', padding: '6px 12px', borderRadius: '5px', cursor: 'pointer', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '5px' }}>📜 Historial</button>

        {isHistoryOpen && (handHistoryList.length > 0 || handHistory) && (
          <div style={{ width: '300px', background: '#0B1220', border: '1px solid #333', borderRadius: '8px', display: 'flex', flexDirection: 'column', boxShadow: '0 10px 30px rgba(0,0,0,0.9)' }}>
            <div style={{ padding: '10px 15px', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: '#1B1C24', borderTopLeftRadius: '8px', borderTopRightRadius: '8px' }}>
              <h4 style={{ margin: 0, color: '#D4AF37', fontSize: '0.9rem', fontWeight: 'bold' }}>Manos anteriores</h4>
              <button onClick={() => setIsHistoryOpen(false)} style={{ background: 'transparent', border: 'none', color: '#888', cursor: 'pointer', fontSize: '1.2rem' }}>✕</button>
            </div>
            <div style={{ padding: '10px', maxHeight: '260px', overflowY: 'auto' }}>
              {/* 🔥 (4-dic PM): LISTA COMPLETA de manos terminadas (la más nueva primero) */}
              {handHistoryList.map((h, idx) => (
                <div key={idx} style={{ background: 'rgba(212, 175, 55, 0.07)', padding: '7px 8px', borderRadius: '6px', marginBottom: '6px', border: '1px solid rgba(212, 175, 55, 0.25)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                    <span style={{ color: '#9fb3c8', fontSize: '0.7rem', fontWeight: 'bold' }}>Mano #{h.num}</span>
                    <span style={{ color: '#D4AF37', fontSize: '0.72rem', fontWeight: 'bold' }}>Bote {h.pot}</span>
                  </div>
                  {h.community && h.community.length > 0 && (
                    <div style={{ display: 'flex', gap: '2px', marginBottom: '4px' }}>
                      {h.community.map((c, i) => <PlayingCard key={i} cardString={c} width="16px" height="22px" />)}
                    </div>
                  )}
                  {h.winners && h.winners.map((w, wIdx) => {
                    // 🔥 (5-dic NOCHE): mostrar la REGLA ganadora (Carta Alta,
                    // Pareja, Doble Pareja...) y las 5 CARTAS de la jugada — no
                    // solo las 2 hole cards. Si el backend viejo no manda el
                    // combo, se calcula en el frontend con la comunidad guardada.
                    const calc = getBestHandFrontend(w.cards || [], (h.community || []), gameType);
                    const comboName = (w.combo && w.combo.name) || (calc && calc.name) || '';
                    const comboCards = (w.combo && w.combo.cards) || w.handCards || (calc && calc.cards) || w.cards || [];
                    return (
                    <div key={wIdx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px' }}>
                      <span style={{ color: '#D4AF37', fontSize: '0.75rem', fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>🏆 {w.username}{comboName ? ` · ${comboName}` : ''}</span>
                      <div style={{ display: 'flex', gap: '2px', background: 'rgba(0,0,0,0.5)', padding: '2px 4px', borderRadius: '4px' }}>
                        {comboCards.map((c, i) => <PlayingCard key={i} cardString={c} width="15px" height="21px" />)}
                      </div>
                    </div>
                    );
                  })}
                </div>
              ))}
              {/* Mano en curso / fallback: la última recibida por evento */}
              {handHistoryList.length === 0 && handHistory && handHistory.winners && handHistory.winners.map((w, idx) => {
                const calc = getBestHandFrontend(w.cards || [], (handHistory.community || state.communityCards || []), gameType);
                const comboName = (w.combo && w.combo.name) || (calc && calc.name) || '';
                const comboCards = (w.combo && w.combo.cards) || w.handCards || (calc && calc.cards) || w.cards || [];
                return (
                <div key={idx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(212, 175, 55, 0.1)', padding: '8px', borderRadius: '6px', marginBottom: '5px', border: '1px solid rgba(212, 175, 55, 0.3)' }}>
                  <span style={{ color: '#D4AF37', fontSize: '0.85rem', fontWeight: 'bold' }}>🏆 {w.username}{comboName ? ` · ${comboName}` : ''}</span>
                  <div style={{ display: 'flex', gap: '4px', background: 'rgba(0,0,0,0.5)', padding: '3px 6px', borderRadius: '4px' }}>
                    {comboCards.map((c, i) => <PlayingCard key={i} cardString={c} width="20px" height="28px" />)}
                  </div>
                </div>
                );
              })}
            </div>
          </div>
        )}

        {isChatOpen && (
          <div style={{ width: '260px', height: '160px', background: 'rgba(11, 18, 32, 0.9)', border: '1px solid #333', borderRadius: '8px', display: 'flex', flexDirection: 'column', padding: '10px' }}>
            <div style={{ flex: 1, overflowY: 'auto', color: '#ccc', fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '5px' }}>
              {renderFrasesRapidas()}
              {chatMessages.map((msg, i) => (<div key={i}><span style={{ color: msg.type === 'system' ? '#3b82f6' : '#D4AF37', fontWeight: 'bold' }}>{msg.user}:</span> {msg.text}</div>))}
              <div ref={chatEndRef} />
            </div>
            <form onSubmit={sendChatMessage} style={{ display: 'flex', gap: '5px', marginTop: '5px' }}>
              <input type="text" value={chatInput} onChange={(e) => setChatInput(e.target.value)} placeholder="Di algo..." style={{ flex: 1, background: '#1B1C24', border: '1px solid #333', color: '#fff', padding: '6px', borderRadius: '4px', outline: 'none', fontSize: '0.8rem' }} />
              <button type="submit" style={{ background: '#D4AF37', border: 'none', color: '#000', padding: '0 12px', borderRadius: '4px', fontWeight: 'bold', cursor: 'pointer' }}>➤</button>
            </form>
          </div>
        )}

        {!isChatOpen && <button onClick={() => { setIsChatOpen(true); setIsHistoryOpen(false); }} style={{ alignSelf: 'flex-start', background: '#0B1220', color: '#fff', border: '1px solid #333', padding: '6px 12px', borderRadius: '5px', cursor: 'pointer', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '5px' }}>💬 Chat</button>}
      </div>
      )}

      {/* 🔥 MÓVIL: chat como cajón a pantalla completa desde la izquierda */}
      {isMobile && isChatOpen && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)', zIndex: 900 }} onClick={() => setIsChatOpen(false)}>
          <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: '82vw', maxWidth: '340px', background: '#0B1220', borderRight: '1px solid #333', display: 'flex', flexDirection: 'column' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ padding: '12px 14px', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: '#1B1C24' }}>
              <h4 style={{ margin: 0, color: '#D4AF37', fontSize: '0.9rem', fontWeight: 'bold' }}>💬 Chat de la mesa</h4>
              <button onClick={() => setIsChatOpen(false)} style={{ background: 'transparent', border: 'none', color: '#888', cursor: 'pointer', fontSize: '1.2rem' }}>✕</button>
            </div>
            <div style={{ flex: 1, overflowY: 'auto', padding: '10px 14px', color: '#ccc', fontSize: '0.82rem', display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {renderFrasesRapidas()}
              {chatMessages.map((msg, i) => (<div key={i}><span style={{ color: msg.type === 'system' ? '#3b82f6' : '#D4AF37', fontWeight: 'bold' }}>{msg.user}:</span> {msg.text}</div>))}
              <div ref={chatEndRef} />
            </div>
            <form onSubmit={sendChatMessage} style={{ display: 'flex', gap: '6px', padding: '10px', borderTop: '1px solid #333', paddingBottom: 'calc(10px + env(safe-area-inset-bottom))' }}>
              <input type="text" value={chatInput} onChange={(e) => setChatInput(e.target.value)} placeholder="Di algo..." style={{ flex: 1, background: '#1B1C24', border: '1px solid #333', color: '#fff', padding: '10px', borderRadius: '8px', outline: 'none', fontSize: '0.85rem' }} />
              <button type="submit" style={{ background: '#D4AF37', border: 'none', color: '#000', padding: '0 16px', borderRadius: '8px', fontWeight: 'bold', cursor: 'pointer' }}>➤</button>
            </form>
          </div>
        </div>
      )}

      {/* 🔥 MÓVIL: tus cartas SIEMPRE visibles sobre el panel de acciones.
          Antes desaparecían justo cuando llegaba tu turno (el momento en que
          más las necesitas). El offset se adapta a la altura del panel.
          🔥 VISUAL: durante tu turno se alinean a la IZQUIERDA para no tapar
          la caja de fichas del rival de abajo-centro. */}
      {/* 🔥 (5-dic tarde): la miniatura de la jugada se movió DENTRO de la fila
          de iconos (top-left-menu) para que aparezca siempre debajo de ellos.
          El portal a document.body se eliminó: en el navegador real no llegaba
          a verse y en el asiento chocaba con la caja y con el botón ⌃. */}
      {/* 🔥 (5-dic NOCHE): el PORTAL móvil (holder + identidad en la esquina
          inferior) se ELIMINÓ — era frágil (desaparecía sin cartas o si el
          portal fallaba) y escondía mi asiento de la mesa. Ahora mi asiento
          vive EN LA MESA como los demás: abanico de cartas desde el asiento,
          avatar cuando no hay cartas, caja de nombre/fichas debajo y la
          insignia de la jugada junto a la caja. 9 asientos siempre visibles. */}

      {/* PANEL DE APUESTAS */}
      <div ref={actionPanelRef} className="action-panel" style={{ position: 'absolute', bottom: isMobile ? 0 : '20px', right: isMobile ? 0 : '20px', left: isMobile ? 0 : 'auto', zIndex: 100, display: 'flex', flexDirection: 'column', gap: isMobile ? '5px' : '8px', width: isMobile ? '100%' : '360px', padding: isMobile ? '0 8px calc(6px + env(safe-area-inset-bottom))' : '0', background: 'transparent', borderTop: 'none', borderRadius: '0' }}>

        {!isMobile && isHandInProgress && !isBroke && mySeatIndex !== -1 && !isSpectatorMode && (
          /* 🔥 MTT (capturas 12-dic): botones de sizing en BIG BLINDS —
             2BB 3BB 4BB 5BB 6BB y All-In, cajas oscuras con texto blanco */
          <div style={{ display: 'flex', gap: '6px', justifyContent: 'flex-end', flexWrap: 'wrap' }}>
            {[2, 3, 4, 5, 6].map(mult => {
              const amt = Math.min((state.bigBlind || 1) * mult, me ? me.chips + me.currentBet : 0);
              const off = !isMyTurn || amt < minValidRaise;
              return (
                <button key={mult} className="mtt-sizing" disabled={off}
                  onClick={() => { setRaiseAmount(Math.max(amt, minValidRaise)); setShowManualBet(true); playSound('click'); }}
                  style={{ flex: 1, fontSize: isMobile ? '0.7rem' : '0.8rem' }}>
                  {mult} BB
                </button>
              );
            })}
            <button className="mtt-sizing" disabled={!isMyTurn}
              onClick={() => { setRaiseAmount(me ? me.chips + me.currentBet : 0); setShowManualBet(true); playSound('click'); }}
              style={{ flex: 1, color: '#ffd966', fontWeight: 'bold', fontSize: isMobile ? '0.7rem' : '0.8rem' }}>
              All-In
            </button>
          </div>
        )}

        {!isMobile && isHandInProgress && !isBroke && mySeatIndex !== -1 && !isSpectatorMode && (
          /* 🔥 MTT: slider con AGARRADERA BLANCA + caja del monto a la derecha */
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(20, 22, 28, 0.94)', padding: isMobile ? '6px 8px' : '10px', borderRadius: '10px', border: '1px solid rgba(255,255,255,0.10)' }}>
            <button onClick={() => setRaiseAmount(prev => Math.max(minValidRaise, prev - (state.bigBlind || 1)))} style={{ width: isMobile ? '32px' : '34px', height: isMobile ? '32px' : '30px', background: '#26282e', color: '#fff', border: '1px solid rgba(255,255,255,0.10)', borderRadius: '7px', cursor: 'pointer', fontWeight: 'bold' }}>-</button>
            <input className="mtt-slider" type="range" value={raiseAmount} onChange={e => { setRaiseAmount(Number(e.target.value)); setShowManualBet(true); }} min={minValidRaise} step={state.bigBlind || 1} max={me ? me.chips + me.currentBet : 100} disabled={!isMyTurn} style={{ flex: 1 }} />
            <button onClick={() => setRaiseAmount(prev => Math.min(me ? me.chips + me.currentBet : 100, prev + (state.bigBlind || 1)))} style={{ width: isMobile ? '32px' : '34px', height: isMobile ? '32px' : '30px', background: '#26282e', color: '#fff', border: '1px solid rgba(255,255,255,0.10)', borderRadius: '7px', cursor: 'pointer', fontWeight: 'bold' }}>+</button>
            {!isMobile ? (
              <input type="number" value={raiseAmount} onChange={e => { setRaiseAmount(Number(e.target.value)); setShowManualBet(true); }} style={{ width: isMobile ? '58px' : '70px', background: '#14161b', color: '#fff', border: '1px solid rgba(255,255,255,0.14)', padding: '6px', borderRadius: '7px', textAlign: 'center', fontWeight: 'bold' }} />
            ) : (
              <button disabled={!isMyTurn} onClick={() => { playSound('chipBet'); action('raise', actualRaiseAmount); }} style={{ padding: '7px 12px', background: isMyTurn ? 'linear-gradient(180deg, #e2b04a, #b48521)' : '#1a1a1a', color: isMyTurn ? '#000' : '#444', border: 'none', borderRadius: '8px', fontWeight: 'bold', fontSize: '0.78rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', whiteSpace: 'nowrap' }}>
                {toCall > 0 ? `Subir ${actualRaiseAmount}` : `Apostar ${actualRaiseAmount}`}
              </button>
            )}
          </div>
        )}

        {isMobile && isHandInProgress && !isBroke && mySeatIndex !== -1 && !isSpectatorMode && (
          <>
          {/* 🔥 PANEL COMPACTO (5-dic tarde, petición del usuario): dos filas
              bajas en vez de la columna de 4 muy alta — ARRIBA los botones
              principales y DEBAJO los porcentajes en chips de una línea; el
              slider fino vive tras el botón ⌃ (ya no flota sobre la mesa
              chocando con mi asiento). Altura total ~90px en vez de ~330px. */}
          <div style={{ display: 'flex', gap: '5px' }}>
            <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound('fold'); action('fold'); }} style={{ flex: '0.85', height: '46px', background: isMyTurn ? 'linear-gradient(180deg, #d05a52, #a53c35)' : '#12151c', color: isMyTurn ? '#fff' : '#555', border: 'none', borderRadius: '9px', fontWeight: 'bold', fontSize: '0.85rem', cursor: isMyTurn ? 'pointer' : 'not-allowed' }}>No ir</button>
            <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound(toCall > 0 ? 'call' : 'check'); action(toCall > 0 ? 'call' : 'check'); }} style={{ flex: '1.1', height: '46px', background: isMyTurn ? 'linear-gradient(180deg, #4a94d8, #2e6fae)' : '#12151c', color: isMyTurn ? '#fff' : '#555', border: 'none', borderRadius: '9px', fontWeight: 'bold', fontSize: '0.85rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', whiteSpace: 'nowrap' }}>
              {toCall > 0 ? <span><span style={{ color: '#cfd8e3' }}>Igualar </span><span style={{ color: '#ffd966' }}>{toCall}</span></span> : 'Pasar'}
            </button>
            <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound('chipBet'); action('raise', actualRaiseAmount); }} style={{ flex: '1.3', height: '46px', background: isMyTurn ? 'linear-gradient(180deg, #e0a53f, #b5822a)' : '#1a1a1a', color: isMyTurn ? '#fff' : '#444', border: 'none', borderRadius: '9px', fontWeight: 'bold', fontSize: '0.8rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', whiteSpace: 'nowrap' }}>
              {toCall > 0 ? `Subir ${actualRaiseAmount}` : `Apostar ${actualRaiseAmount}`}
            </button>
            <button className="action-btn" disabled={!isMyTurn} onClick={() => { const stack = me ? me.chips + me.currentBet : 0; if (!stack) return; playSound('chipBet'); action('raise', stack); }} style={{ flex: '0.8', height: '46px', background: isMyTurn ? 'rgba(16,20,28,0.92)' : '#12151c', color: isMyTurn ? '#ffd966' : '#555', border: isMyTurn ? '1px solid rgba(255,217,102,0.5)' : '1px solid #2d3748', borderRadius: '9px', fontWeight: 'bold', fontSize: '0.8rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', whiteSpace: 'nowrap' }}>All-In</button>
          </div>
          <div style={{ display: 'flex', gap: '5px', alignItems: 'stretch' }}>
            {(() => {
              const stack = me ? me.chips + me.currentBet : 0;
              const bb = state.bigBlind || 2;
              const isPreflop = state.communityCards.length === 0;
              const raw = isPreflop ? [
                { label: 'Pot',  amt: state.pot + toCall * 2 },
                { label: '4 CG', amt: bb * 4 },
                { label: '3 CG', amt: bb * 3 },
                { label: '2 CG', amt: bb * 2 },
              ] : [
                { label: '100%', amt: state.pot + toCall * 2 },
                { label: '75%',  amt: Math.ceil(toCall + (state.pot + toCall) * 0.75) },
                { label: '50%',  amt: Math.ceil(toCall + (state.pot + toCall) * 0.5) },
                { label: '33%',  amt: Math.ceil(toCall + (state.pot + toCall) * 0.33) },
              ];
              return raw.map((o, oi) => {
                const amt = Math.min(o.amt, stack);
                const isAllIn = o.amt > stack;
                const off = !isMyTurn || (amt < minValidRaise && !isAllIn);
                return (
                  <button key={oi} disabled={off} onClick={() => { if (off) return; const send = Math.max(amt, Math.min(minValidRaise, stack)); playSound('chipBet'); action('raise', Math.min(send, stack)); }} style={{ flex: 1, height: '30px', minWidth: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '3px', padding: '0 2px', background: off ? '#12151c' : 'rgba(16,20,28,0.92)', border: '1px solid #2d3748', borderRadius: '8px', cursor: off ? 'default' : 'pointer', opacity: off ? 0.75 : 1, overflow: 'hidden' }}>
                    <span style={{ background: '#000', color: off ? '#555' : '#fff', fontSize: '0.55rem', fontWeight: 'bold', padding: '1px 4px', borderRadius: '3px', whiteSpace: 'nowrap' }}>{o.label}</span>
                    <span style={{ color: off ? '#4a5560' : '#F5C542', fontSize: '0.62rem', fontWeight: '900', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{isAllIn ? 'AI' : amt}</span>
                  </button>
                );
              });
            })()}
            <button onClick={() => setShowFinePanel(v => !v)} title="Ajuste fino de apuesta" style={{ flex: '0 0 34px', height: '30px', background: 'rgba(16,20,28,0.9)', border: '1px solid #2d3748', borderRadius: '8px', color: '#9fb3c8', fontSize: '0.8rem', cursor: 'pointer', lineHeight: 1 }}>{showFinePanel ? '⌄' : '⌃'}</button>
          </div>
          {showFinePanel && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(11,18,32,0.95)', padding: '6px 8px', borderRadius: '8px', border: '1px solid #2d3748' }}>
              <button onClick={() => setRaiseAmount(prev => Math.max(minValidRaise, prev - (state.bigBlind || 1)))} style={{ width: '32px', height: '32px', background: '#333', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}>-</button>
              <input type="range" value={raiseAmount} onChange={e => { setRaiseAmount(Number(e.target.value)); setShowManualBet(true); }} min={minValidRaise} step={state.bigBlind || 1} max={me ? me.chips + me.currentBet : 100} disabled={!isMyTurn} style={{ flex: 1, accentColor: '#D4AF37' }} />
              <button onClick={() => setRaiseAmount(prev => Math.min(me ? me.chips + me.currentBet : 100, prev + (state.bigBlind || 1)))} style={{ width: '32px', height: '32px', background: '#333', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}>+</button>
              <button disabled={!isMyTurn} onClick={() => { playSound('chipBet'); action('raise', actualRaiseAmount); }} style={{ padding: '7px 12px', background: isMyTurn ? 'linear-gradient(180deg, #e2b04a, #b48521)' : '#1a1a1a', color: isMyTurn ? '#000' : '#444', border: 'none', borderRadius: '8px', fontWeight: 'bold', fontSize: '0.78rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', whiteSpace: 'nowrap' }}>
                {toCall > 0 ? `Subir ${actualRaiseAmount}` : `Apostar ${actualRaiseAmount}`}
              </button>
            </div>
          )}
          </>
        )}

        <div style={{ display: 'flex', gap: isMobile ? '6px' : '8px' }}>
          {isSpectatorMode ? (
            <span style={{ color: '#D4AF37', fontWeight: 'bold', width: '100%', textAlign: 'center', background: '#0B1220', padding: '15px', borderRadius: '8px', border: '1px solid #D4AF37' }}>Modo Espectador 👁️</span>
          ) : mySeatIndex === -1 ? (
            <span style={{ color: '#888', fontWeight: 'bold', width: '100%', textAlign: 'center', background: '#0B1220', padding: '15px', borderRadius: '8px' }}>Toma asiento para jugar</span>
          ) : isBroke ? (
            <span style={{ color: '#ef4444', fontWeight: 'bold', width: '100%', textAlign: 'center', background: '#0B1220', padding: '15px', borderRadius: '8px' }}>Sin fichas - Eliminado</span>
          ) : !isHandInProgress ? (
            <span style={{ color: '#888', fontWeight: 'bold', width: '100%', textAlign: 'center', background: '#0B1220', padding: '15px', borderRadius: '8px' }}>Esperando nueva mano...</span>
          ) : !isMobile ? (
            /* 🔥 MTT (capturas 12-dic): botones GRANDES — Fold ROJO, Call AZUL
               (monto debajo) y Raise NARANJA (monto debajo) */
            <>
              <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound('fold'); action('fold'); }} style={{ flex: 1, padding: '6px 0', minHeight: '56px', background: isMyTurn ? 'linear-gradient(180deg, #d05a52 0%, #a53c35 100%)' : '#1a1c21', color: isMyTurn ? '#fff' : '#444', border: 'none', borderRadius: '10px', fontWeight: 'bold', fontSize: '1rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: isMyTurn ? '0 4px 12px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.25)' : 'none' }}>
                <span>Pasar</span>
                <span style={{ fontSize: '0.66rem', fontWeight: '600', opacity: 0.85 }}>Fold</span>
              </button>
              <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound(toCall > 0 ? 'call' : 'check'); action(toCall > 0 ? 'call' : 'check'); }} style={{ flex: 1.25, padding: '6px 0', minHeight: '56px', background: isMyTurn ? 'linear-gradient(180deg, #4a94d8 0%, #2e6fae 100%)' : '#1a1c21', color: isMyTurn ? '#fff' : '#444', border: 'none', borderRadius: '10px', fontWeight: 'bold', fontSize: '1rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: isMyTurn ? '0 4px 12px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.25)' : 'none' }}>
                <span>{toCall > 0 ? 'Igualar' : 'Pasar turno'}</span>
                <span style={{ fontSize: '0.72rem', fontWeight: '700', color: isMyTurn ? '#ffd966' : '#444' }}>{toCall > 0 ? toCall : 'Check'}</span>
              </button>
              <button className="action-btn" disabled={!isMyTurn} onClick={() => { playSound('chipBet'); action('raise', actualRaiseAmount); }} style={{ flex: 1.25, padding: '6px 0', minHeight: '56px', background: isMyTurn ? 'linear-gradient(180deg, #e0a53f 0%, #b5822a 100%)' : '#1a1c21', color: isMyTurn ? '#fff' : '#444', border: 'none', borderRadius: '10px', fontWeight: 'bold', fontSize: '1rem', cursor: isMyTurn ? 'pointer' : 'not-allowed', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: isMyTurn ? '0 4px 12px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.25)' : 'none' }}>
                <span>{toCall > 0 ? 'Subir' : 'Apostar'}</span>
                <span style={{ fontSize: '0.72rem', fontWeight: '700', color: isMyTurn ? '#fff' : '#444' }}>{actualRaiseAmount}</span>
              </button>
            </>
          ) : null}
        </div>
      </div>

      {/* ⚙️ MODAL DE AJUSTES DE MESA */}
      {isSettingsOpen && (
        <div
          onClick={() => setIsSettingsOpen(false)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.85)', zIndex: 99999, display: 'flex', justifyContent: 'center', alignItems: 'center', backdropFilter: 'blur(8px)' }}
        >
          <div
            onClick={e => e.stopPropagation()}
            style={{ background: '#171b24', padding: '30px', borderRadius: '14px', width: '440px', maxWidth: '92vw', border: '1px solid #2d3748', boxShadow: '0 20px 50px rgba(0,0,0,0.9)', animation: 'settingsPop 0.25s ease-out' }}
          >
            <h2 style={{ color: '#D4AF37', margin: '0 0 5px 0', fontSize: '1.4rem', textAlign: 'center', fontWeight: '900' }}>
              ⚙️ Ajustes de Mesa
            </h2>
            <p style={{ color: '#718096', fontSize: '0.8rem', textAlign: 'center', margin: '0 0 20px 0' }}>
              Configura sonidos y efectos visuales
            </p>

            {/* 🔊 Sonido */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '15px 0', borderBottom: '1px solid #2d3748' }}>
              <div>
                <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.95rem' }}>🔊 Efectos de sonido</div>
                <div style={{ color: '#718096', fontSize: '0.78rem', marginTop: '3px' }}>Cartas, fichas, turnos y victoria</div>
              </div>
              <div
                onClick={toggleSound}
                className="settings-toggle"
                style={{ background: soundEnabled ? '#10b981' : '#4a5568' }}
              >
                <div className="settings-toggle-circle" style={{ left: soundEnabled ? '25px' : '3px' }} />
              </div>
            </div>

            {/* 🔉 Volumen */}
            <div style={{ padding: '15px 0', borderBottom: '1px solid #2d3748', opacity: soundEnabled ? 1 : 0.4 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', color: '#fff', fontWeight: 'bold', marginBottom: '10px', fontSize: '0.95rem' }}>
                <span>🔉 Volumen</span>
                <span style={{ color: '#D4AF37' }}>{Math.round(volume * 100)}%</span>
              </div>
              <input
                type="range" min={0} max={1} step={0.05} value={volume}
                disabled={!soundEnabled}
                onChange={e => handleVolumeChange(Number(e.target.value))}
                style={{ width: '100%', accentColor: '#D4AF37' }}
              />
              <button
                onClick={() => soundEngineRef.current?.turnAlert()}
                disabled={!soundEnabled}
                style={{ marginTop: '10px', padding: '6px 14px', background: '#2d3748', color: '#fff', border: 'none', borderRadius: '6px', cursor: soundEnabled ? 'pointer' : 'not-allowed', fontSize: '0.78rem', fontWeight: 'bold' }}
              >
                ▶ Probar sonido
              </button>
            </div>

            {/* ✨ Animaciones */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '15px 0' }}>
              <div>
                <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.95rem' }}>✨ Animaciones y efectos</div>
                <div style={{ color: '#718096', fontSize: '0.78rem', marginTop: '3px' }}>Reparto de cartas, fichas, confetti</div>
              </div>
              <div
                onClick={toggleAnimations}
                className="settings-toggle"
                style={{ background: animationsEnabled ? '#10b981' : '#4a5568' }}
              >
                <div className="settings-toggle-circle" style={{ left: animationsEnabled ? '25px' : '3px' }} />
              </div>
            </div>

            <button
              onClick={() => setIsSettingsOpen(false)}
              style={{ width: '100%', marginTop: '20px', padding: '13px', background: 'linear-gradient(180deg, #D4AF37 0%, #b48521 100%)', color: '#000', border: 'none', borderRadius: '8px', fontWeight: 'bold', fontSize: '1rem', cursor: 'pointer' }}
            >
              Cerrar
            </button>
          </div>
        </div>
      )}

      {/* MODAL DE ELIMINACIÓN / SIN FICHAS */}
      {showBustModal && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.85)', backdropFilter: 'blur(5px)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 9999 }}>
          <div style={{ background: 'linear-gradient(180deg, #1A1C23 0%, #0d0f14 100%)', border: '1px solid #333', borderRadius: '15px', width: '420px', padding: '30px', textAlign: 'center', boxShadow: '0 20px 50px rgba(0,0,0,0.9)' }}>

            <h2 style={{ color: '#fff', fontSize: '1.4rem', marginBottom: '10px', marginTop: 0, fontWeight: 'bold' }}>
              {isTournament ? '☠️ Eliminado del Torneo' : (isPractice ? 'Liquidación de Fichas' : 'Sin Saldo en Mesa')}
            </h2>
            <p style={{ color: '#aaa', fontSize: '0.9rem', marginBottom: '20px' }}>
              {isTournament
                ? 'Te has quedado sin fichas de torneo. Puedes seguir viendo la mesa como espectador o salir al lobby.'
                : isPractice
                ? 'Te has quedado sin fichas en la Sala de Práctica.'
                : 'Te has quedado sin saldo en esta mesa. Tu saldo actual es de 0 NTX-20.'}
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>

              {!isPractice && !isTournament && (
                <button
                  onClick={() => {
                    setShowBustModal(false);
                    setSelectedSeat(mySeatIndex);
                    setBuyInAmount(minBuyIn);
                    setShowBuyInModal(true);
                  }}
                  style={{ padding: '15px', background: 'linear-gradient(180deg, #D4AF37 0%, #b48521 100%)', color: '#000', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold', fontSize: '1rem' }}
                >
                  Comprar más (NTX-20)
                </button>
              )}

              <button
                onClick={() => {
                  setShowBustModal(false);
                  setIsSpectatorMode(true);
                }}
                style={{ padding: '15px', background: '#1B1C24', color: '#fff', border: '1px solid #444', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold', fontSize: '1rem' }}
              >
                Quedarme de Espectador 👁️
              </button>

              <button
                onClick={() => {
                  setShowBustModal(false);
                  executeLeaveTable();
                }}
                style={{ padding: '15px', background: '#E67E22', color: '#fff', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold', fontSize: '1rem' }}
              >
                Salir al Lobby 🚪
              </button>

            </div>
          </div>
        </div>
      )}

      {/* 🔥 R5: pantalla de carga al salir de la mesa — al terminar recarga sola y trae el saldo actualizado */}
      {showLoadingExit && (
        <div style={{ position: 'fixed', inset: 0, background: 'radial-gradient(circle at 50% 40%, #16181d 0%, #0b0e14 70%)', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', zIndex: 999999 }}>
          <style>{'@keyframes rbSpin{to{transform:rotate(360deg)}}'}</style>
          <div style={{ width: '70px', height: '70px', borderRadius: '50%', border: '6px solid #1f2937', borderTopColor: '#D4AF37', animation: 'rbSpin 1s linear infinite' }} />
          <p style={{ color: '#D4AF37', marginTop: '18px', fontWeight: 'bold', letterSpacing: '1px', margin: '18px 0 0 0' }}>{isSpectatorMode ? 'Saliendo de la mesa…' : 'Cobrando y saliendo de la mesa…'}</p>
          <p style={{ color: '#718096', fontSize: '0.8rem', margin: '6px 0 0 0' }}>Actualizando tu saldo</p>
        </div>
      )}

      {/* MODAL DE CONFIRMACIÓN PARA SALIR */}
      {showExitConfirm && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.75)', backdropFilter: 'blur(5px)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 9999 }}>
          <div style={{ background: '#1A1C23', border: '1px solid #333', borderRadius: '10px', width: '380px', padding: '30px', textAlign: 'center', boxShadow: '0 20px 50px rgba(0,0,0,0.9)' }}>
            <h2 style={{ color: '#fff', fontSize: '1.3rem', marginBottom: '15px', marginTop: 0, fontWeight: 'bold' }}>Confirmar para salir</h2>
            <p style={{ color: '#ccc', fontSize: '0.95rem', marginBottom: '25px', lineHeight: '1.4' }}>
              {isTournament
                ? '¿Confirmas abandonar el torneo? PERDERÁS todas tus fichas de torneo y ya no podrás volver a entrar.'
                : '¿Confirmas el regreso al vestíbulo? Saldrá de la habitación inmediatamente después de la confirmación.'}
            </p>
            <div style={{ display: 'flex', gap: '15px', justifyContent: 'center' }}>
              <button
                onClick={() => setShowExitConfirm(false)}
                style={{ flex: 1, padding: '12px', background: '#333', color: '#fff', border: 'none', borderRadius: '6px', fontSize: '1rem', fontWeight: 'bold', cursor: 'pointer' }}
              >
                Cancelar
              </button>
              <button
                onClick={executeLeaveTable}
                style={{ flex: 1, padding: '12px', background: '#27AE60', color: '#fff', border: 'none', borderRadius: '6px', fontSize: '1rem', fontWeight: 'bold', cursor: 'pointer' }}
              >
                Seguro
              </button>
            </div>
          </div>
        </div>
      )}

      {/* 🏆 MTT: MODAL DE PODIO FINAL DEL TORNEO */}
      {tournamentFinished && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.88)', backdropFilter: 'blur(6px)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 99999 }}>
          <div style={{ background: 'linear-gradient(180deg, #1A1C23 0%, #0d0f14 100%)', border: '1px solid #D4AF37', borderRadius: '16px', width: '420px', maxWidth: '92vw', padding: '30px', textAlign: 'center', boxShadow: '0 20px 60px rgba(0,0,0,0.9), 0 0 40px rgba(212,175,55,0.15)', animation: 'settingsPop 0.3s ease-out' }}>
            <h2 style={{ color: '#D4AF37', fontSize: '1.5rem', margin: '0 0 5px', fontWeight: '900' }}>
              {tournamentFinished.practice ? '🎉 ¡FIN DEL TORNEO!' : '🏆 TORNEO FINALIZADO'}
            </h2>
            {tournamentFinished.title && <p style={{ color: '#718096', fontSize: '0.85rem', margin: '0 0 18px' }}>{tournamentFinished.title}</p>}
            {tournamentFinished.prizePool > 0 && (
              <p style={{ color: '#00e676', fontWeight: 'bold', margin: '0 0 18px' }}>Prize pool: {tournamentFinished.prizePool} NTX-20</p>
            )}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '20px' }}>
              {(tournamentFinished.podium || []).map((p) => (
                <div key={p.position} style={{
                  display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                  background: p.position === 1 ? 'rgba(212,175,55,0.12)' : 'rgba(255,255,255,0.04)',
                  border: p.position === 1 ? '1px solid rgba(212,175,55,0.5)' : '1px solid #2d3748',
                  borderRadius: '10px', padding: '12px 16px'
                }}>
                  <span style={{ color: '#fff', fontWeight: 'bold' }}>
                    {p.position === 1 ? '🥇' : p.position === 2 ? '🥈' : '🥉'} {p.position}º · {p.username}
                  </span>
                  {p.prize ? <span style={{ color: '#00e676', fontWeight: 'bold' }}>{p.prize} NTX-20</span> : <span style={{ color: '#718096' }}>-</span>}
                </div>
              ))}
            </div>
            <button
              onClick={() => { setTournamentFinished(null); onExitRef.current && onExitRef.current(); }}
              style={{ width: '100%', padding: '14px', background: 'linear-gradient(180deg, #D4AF37 0%, #b48521 100%)', color: '#000', border: 'none', borderRadius: '8px', fontWeight: 'bold', fontSize: '1rem', cursor: 'pointer' }}
            >
              Volver al lobby
            </button>
          </div>
        </div>
      )}

      {/* MODAL COMPRAR FICHAS */}
      {!isPractice && showBuyInModal && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.85)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 200, backdropFilter: 'blur(5px)' }}>
          <div style={{ background: '#1a1d24', padding: '25px 35px', borderRadius: '12px', width: '400px', border: '1px solid #333', boxShadow: '0 20px 50px rgba(0,0,0,0.9)' }}>
            <h2 style={{ color: '#fff', margin: '0 0 5px 0', fontSize: '1.5rem', textAlign: 'center' }}>Comprar Fichas</h2>
            <p style={{ color: '#888', margin: '0 0 20px 0', fontSize: '0.9rem', textAlign: 'center' }}>Saldo: {Number(userBalance || 0).toFixed(2)} NTX</p>
            <input type="range" min={minBuyIn} max={maxBuyIn} value={buyInAmount} onChange={(e) => setBuyInAmount(Number(e.target.value))} style={{ width: '100%', accentColor: '#D4AF37' }} />
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '10px', color: '#D4AF37', fontWeight: 'bold' }}>
              <span>{minBuyIn}</span><span style={{ fontSize: '1.2rem' }}>{buyInAmount}</span><span>{maxBuyIn}</span>
            </div>
            <div style={{ display: 'flex', gap: '10px', marginTop: '25px' }}>
              <button onClick={() => { setShowBuyInModal(false); setSelectedSeat(null); }} disabled={isBuyingIn} style={{ flex: 1, padding: '12px', background: '#333', color: '#fff', border: 'none', borderRadius: '6px', cursor: isBuyingIn ? 'not-allowed' : 'pointer', fontWeight: 'bold' }}>Cancelar</button>
              <button onClick={confirmBuyIn} disabled={buyInAmount > userBalance || isBuyingIn} style={{ flex: 1, padding: '12px', background: (buyInAmount > userBalance || isBuyingIn) ? '#222' : 'linear-gradient(180deg, #D4AF37 0%, #b48521 100%)', color: (buyInAmount > userBalance || isBuyingIn) ? '#555' : '#000', border: 'none', borderRadius: '6px', fontWeight: 'bold', cursor: (buyInAmount > userBalance || isBuyingIn) ? 'not-allowed' : 'pointer' }}>
                {isBuyingIn ? 'Procesando...' : 'Pagar'}
              </button>
            </div>
            {/* 🔥 R5: explicación clara — nunca apretar el botón a ciegas */}
            {!isBuyingIn && buyInAmount > userBalance && (
              <p style={{ color: '#e53e3e', fontSize: '0.8rem', textAlign: 'center', margin: '10px 0 0 0' }}>
                Saldo insuficiente ({Number(userBalance || 0).toFixed(2)} NTX). Recarga en la Billetera para seguir jugando.
              </p>
            )}
          </div>
        </div>
      )}

      {/* 🔥 MTT: botones de EMOJIS y REGALOS + selectores estilo Mall.
          En escritorio quedan a la IZQUIERDA del panel de acciones; en móvil
          sobre el panel. Los pickers usan grid de 5 columnas como MTT. */}
      <div style={{ position: 'fixed', bottom: isMobile ? panelH + 24 : '30px', right: isMobile ? '14px' : '420px', zIndex: 9501, display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
        {/* 🎁 REGALOS */}
        <div style={{ position: 'relative' }}>
          {showGiftPicker && (
            <div style={{
              position: 'absolute', bottom: '55px', right: 0, width: '272px', background: 'rgba(16,18,22,0.97)',
              border: '1px solid #2d3748', borderRadius: '14px', padding: '12px', boxShadow: '0 10px 30px rgba(0,0,0,0.8)',
              animation: 'settingsPop 0.2s ease-out', maxHeight: '300px', overflowY: 'auto',
            }}>
              <div style={{ color: '#e2b04a', fontWeight: 'bold', fontSize: '0.78rem', marginBottom: '8px', textAlign: 'center' }}>Envía un regalo a la mesa</div>
              {ownedGifts.length === 0 ? (
                <div style={{ color: '#888', fontSize: '0.78rem', textAlign: 'center', padding: '8px' }}>
                  Sin regalos todavía. Cómpralos en la Tienda 🎁
                </div>
              ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '6px' }}>
                  {ownedGifts.map(g => (
                    <button key={g.id} onClick={() => sendGift(g)} title={`${g.name} (x${g.qty})`}
                      style={{ position: 'relative', background: '#12141a', border: '1px solid #2d3748', borderRadius: '10px', fontSize: '1.5rem', padding: '9px 0', cursor: 'pointer', lineHeight: 1 }}>
                      {g.icon || g.value}
                      <span style={{ position: 'absolute', top: '-4px', right: '-2px', background: '#0f3d26', color: '#00e676', borderRadius: '9px', fontSize: '9px', fontWeight: 'bold', padding: '1px 5px' }}>{g.qty}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
          <button
            onClick={() => { setShowGiftPicker(v => !v); setShowEmotePicker(false); }}
            style={{ width: '44px', height: '44px', borderRadius: '50%', background: '#1a1d24', border: '1px solid #2d3748', fontSize: '1.25rem', cursor: 'pointer', boxShadow: '0 4px 14px rgba(0,0,0,0.6)' }}
            title="Regalos"
          >
            🎁
          </button>
        </div>
        {/* 😀 EMOJIS */}
        <div style={{ position: 'relative' }}>
          {showEmotePicker && (
            <div style={{
              position: 'absolute', bottom: '55px', right: 0, width: '272px', background: 'rgba(16,18,22,0.97)',
              border: '1px solid #2d3748', borderRadius: '14px', padding: '12px', boxShadow: '0 10px 30px rgba(0,0,0,0.8)',
              animation: 'settingsPop 0.2s ease-out', maxHeight: '300px', overflowY: 'auto',
            }}>
              {ownedEmotes.length === 0 ? (
                <div style={{ color: '#888', fontSize: '0.78rem', textAlign: 'center', padding: '8px' }}>Sin emojis todavía. Cómpralos en la Tienda 😀</div>
              ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '6px' }}>
                  {ownedEmotes.map(e => (
                    <button key={e.id} onClick={() => sendEmote(e.value)} title={e.name}
                      style={{ background: '#12141a', border: '1px solid #2d3748', borderRadius: '10px', fontSize: '1.5rem', padding: '9px 0', cursor: 'pointer', lineHeight: 1 }}>
                      {e.value}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
          <button
            onClick={() => { setShowEmotePicker(v => !v); setShowGiftPicker(false); }}
            style={{ width: '44px', height: '44px', borderRadius: '50%', background: '#1a1d24', border: '1px solid #2d3748', fontSize: '1.3rem', cursor: 'pointer', boxShadow: '0 4px 14px rgba(0,0,0,0.6)' }}
            title="Emojis"
          >
            😀
          </button>
        </div>
      </div>
    </div>
  );
}