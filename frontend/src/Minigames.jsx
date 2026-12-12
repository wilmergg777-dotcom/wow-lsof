import { useState, useRef, useEffect, useCallback } from 'react';

// ============================================================
// 🎮 Minigames.jsx — RONDA 3: Pachinko + Crash del Corsario 🎮
// Estilo oscuro tipo MTT (panel derecho, sliders, chips de historial).
// El resultado SIEMPRE lo decide el servidor (/api/games/...);
// el canvas solo anima lo que el servidor devolvió.
// ============================================================
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:3000';

const authHeaders = () => {
  const token = localStorage.getItem('token');
  return { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) };
};

// ---------- utilidades visuales ----------
const chipStyle = (mult) => ({
  padding: '5px 12px', borderRadius: '8px', fontSize: '0.8rem', fontWeight: 'bold', whiteSpace: 'nowrap',
  background: mult >= 2 ? 'rgba(0,230,118,0.14)' : '#151a24',
  color: mult >= 2 ? '#00e676' : (mult >= 1.5 ? '#ffd54f' : '#8fa1b8'),
  border: mult >= 2 ? '1px solid rgba(0,230,118,0.35)' : '1px solid #232a38',
});
const sliderStyle = {
  width: '100%', height: '4px', borderRadius: '2px', outline: 'none',
  background: 'linear-gradient(90deg,#00e676,#f59e0b,#ef4444)', WebkitAppearance: 'none',
};
const panelBox = { background: '#11151d', border: '1px solid #232a38', borderRadius: '12px', padding: '14px', marginBottom: '12px' };
const labelStyle = { color: '#8fa1b8', fontSize: '0.78rem', fontWeight: 'bold', marginBottom: '6px', textTransform: 'uppercase', letterSpacing: '0.5px' };

// ═══════════════════════ PACHINKO ═══════════════════════
function Pachinko({ balance, setBalance }) {
  const [difficulty, setDifficulty] = useState('medium');
  const [rows, setRows] = useState(12);
  const [balls, setBalls] = useState(1);
  const [bet, setBet] = useState(10);
  const [history, setHistory] = useState([]);   // chips de multiplicadores recientes
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const canvasRef = useRef(null);
  const animRef = useRef(0);

  // Tablero: fila i tiene i+1 clavos; huecos inferiores = rows+1
  const drawBoard = useCallback((flyingBalls, highlight) => {
    const cv = canvasRef.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    // fondo
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0d1118'); bg.addColorStop(1, '#131a26');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    const topY = 30, botY = H - 52, stepY = (botY - topY) / rows;
    const gapX = W / (rows + 2);
    // clavos
    for (let r = 0; r < rows; r++) {
      const count = r + 2;
      const y = topY + r * stepY;
      for (let i = 0; i < count; i++) {
        const x = W / 2 + (i - (count - 1) / 2) * gapX;
        ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fillStyle = '#e8edf4'; ctx.fill();
      }
    }
    // cubetas inferiores con multiplicadores (los pinta el servidor en la respuesta)
    const table = highlight?.table;
    for (let i = 0; i <= rows; i++) {
      const x = W / 2 + (i - rows / 2) * gapX;
      const mult = table ? table[i] : null;
      const hot = highlight && highlight.pos === i;
      ctx.fillStyle = hot ? '#ffd54f' : (mult && mult >= 1 ? 'rgba(0,230,118,0.25)' : 'rgba(239,68,68,0.20)');
      ctx.fillRect(x - gapX / 2 + 3, botY + 6, gapX - 6, 26);
      ctx.fillStyle = hot ? '#1a1206' : (mult && mult >= 1 ? '#9fe8c4' : '#e6a2a2');
      ctx.font = `bold ${gapX > 34 ? 12 : 10}px sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText(mult != null ? `${mult}x` : '?', x, botY + 24);
    }
    // bolas en vuelo
    (flyingBalls || []).forEach(b => {
      ctx.beginPath(); ctx.arc(b.x, b.y, 7, 0, Math.PI * 2);
      const g = ctx.createRadialGradient(b.x - 2, b.y - 2, 1, b.x, b.y, 7);
      g.addColorStop(0, '#fff7d6'); g.addColorStop(1, '#e2b04a');
      ctx.fillStyle = g; ctx.shadowColor = '#e2b04a'; ctx.shadowBlur = 8;
      ctx.fill(); ctx.shadowBlur = 0;
    });
  }, [rows]);

  const animateLandings = (landings, table) => {
    cancelAnimationFrame(animRef.current);
    const cv = canvasRef.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const topY = 30, botY = H - 52, stepY = (botY - topY) / rows;
    const gapX = W / (rows + 2);
    const t0 = performance.now();
    const BALL_MS = rows * 70, STAG = 130;
    const flying = landings.map((l, idx) => ({ ...l, start: idx * STAG }));
    const tick = (now) => {
      const el = now - t0;
      const active = [];
      let doneAll = true;
      flying.forEach((f, idx) => {
        const p = Math.min(1, (el - f.start) / BALL_MS);
        if (p < 0) { doneAll = false; return; }
        if (p < 1) doneAll = false;
        // recorrer el camino: cada fila suma 0/1 columna
        let col = 0;
        const stepFloat = p * rows;
        const step = Math.min(rows, Math.floor(stepFloat));
        for (let r = 0; r < step; r++) col += f.path[r];
        const y = topY + step * stepY;
        const rem = stepFloat - step;
        const nxt = step < rows ? (f.path[step] ? 1 : 0) : 0;
        const x = W / 2 + (col + nxt * rem - rows / 2) * gapX;
        active.push({ x, y: Math.min(y + rem * stepY, botY + 10) });
        if (p >= 1 && idx === flying.length - 1) return;
      });
      drawBoard(active, { table, pos: undefined });
      if (!doneAll) animRef.current = requestAnimationFrame(tick);
    };
    animRef.current = requestAnimationFrame(tick);
  };

  useEffect(() => { drawBoard([]); return () => cancelAnimationFrame(animRef.current); }, [rows, drawBoard]);

  const play = async () => {
    if (busy) return;
    setBusy(true); setMsg('');
    try {
      const r = await fetch(`${API_URL}/api/games/pachinko/play`, {
        method: 'POST', headers: authHeaders(),
        body: JSON.stringify({ difficulty, rows, balls, bet }),
      });
      const d = await r.json();
      if (!r.ok) { setMsg(d.error || 'Error'); return; }
      setBalance(d.balance);
      animateLandings(d.landings, d.table);
      const avg = (d.totalPayout / d.totalBet).toFixed(2);
      setHistory(h => [parseFloat(avg), ...h].slice(0, 12));
      setMsg(d.totalPayout >= d.totalBet ? `🎉 Ganaste ${d.totalPayout.toFixed(2)} NTX (${avg}x)` : `Payout: ${d.totalPayout.toFixed(2)} NTX (${avg}x)`);
    } catch (e) { setMsg('Sin conexión con el servidor'); }
    finally { setBusy(false); }
  };

  return (
    <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
      <div style={{ flex: '1 1 420px', minWidth: '320px' }}>
        <div style={{ display: 'flex', gap: '6px', overflowX: 'auto', padding: '8px', background: '#0d1118', borderRadius: '10px', marginBottom: '8px' }}>
          {history.length === 0 && <span style={{ color: '#5b6a7f', fontSize: '0.78rem' }}>Sin jugadas aún</span>}
          {history.map((m, i) => <span key={i} style={chipStyle(m)}>{m}x</span>)}
        </div>
        <canvas ref={canvasRef} width={460} height={520} style={{ width: '100%', maxWidth: '520px', borderRadius: '12px', border: '1px solid #232a38' }} />
        {msg && <div style={{ color: '#ffd54f', fontWeight: 'bold', marginTop: '8px', fontSize: '0.9rem' }}>{msg}</div>}
      </div>
      <div style={{ flex: '0 0 280px', minWidth: '260px' }}>
        <div style={panelBox}>
          <div style={labelStyle}>Monto de apuesta</div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span style={{ background: '#151a24', border: '1px solid #232a38', borderRadius: '8px', padding: '8px 12px', color: '#00e676', fontWeight: 'bold', flex: 1 }}>🪙 {bet}</span>
            <button onClick={() => setBet(b => Math.max(1, b - 5))} style={btnDark}>−</button>
            <button onClick={() => setBet(b => Math.min(1000, b + 5))} style={btnDark}>+</button>
          </div>
          <div style={{ ...labelStyle, marginTop: '12px' }}>Dificultad</div>
          <div style={{ display: 'flex', background: '#151a24', borderRadius: '8px', overflow: 'hidden' }}>
            {['low', 'medium', 'high', 'expert'].map(d => (
              <button key={d} onClick={() => setDifficulty(d)}
                style={{ flex: 1, padding: '8px 0', background: difficulty === d ? '#e2b04a' : 'transparent', color: difficulty === d ? '#12161f' : '#8fa1b8', border: 'none', fontWeight: 'bold', cursor: 'pointer', textTransform: 'capitalize', fontSize: '0.82rem' }}>
                {d === 'low' ? 'Baja' : d === 'medium' ? 'Media' : d === 'high' ? 'Alta' : 'Experto'}
              </button>
            ))}
          </div>
          <div style={{ ...labelStyle, marginTop: '12px' }}>Filas · {rows}</div>
          <input type="range" min="8" max="16" value={rows} onChange={e => setRows(+e.target.value)} style={sliderStyle} />
          <div style={{ ...labelStyle, marginTop: '12px' }}>Bolas · {balls}</div>
          <input type="range" min="1" max="100" value={balls} onChange={e => setBalls(+e.target.value)} style={sliderStyle} />
          <button onClick={play} disabled={busy}
            style={{ width: '100%', marginTop: '16px', padding: '13px', background: busy ? '#7a6420' : '#ffd60a', color: '#12161f', fontWeight: '900', fontSize: '1rem', border: 'none', borderRadius: '10px', cursor: busy ? 'wait' : 'pointer' }}>
            {busy ? 'Lanzando...' : ` Apostar ${bet * balls} NTX`}
          </button>
          <div style={{ color: '#5b6a7f', fontSize: '0.72rem', marginTop: '8px' }}>Saldo: 🪙 {Number(balance || 0).toFixed(2)} NTX · Máximo justo: el servidor sortea cada camino</div>
        </div>
      </div>
    </div>
  );
}
const btnDark = { width: '38px', height: '38px', background: '#1c2230', color: '#cfd8e3', border: '1px solid #2d3748', borderRadius: '8px', fontSize: '1.1rem', cursor: 'pointer' };

// ═══════════════ CRASH DEL CORSARIO ═══════════════
function CrashCorsario({ balance, setBalance }) {
  const [bet, setBet] = useState(10);
  const [autoTarget, setAutoTarget] = useState(2);
  const [autoOn, setAutoOn] = useState(false);
  const [phase, setPhase] = useState('idle'); // idle | flying | crashed | cashed
  const [mult, setMult] = useState(1);
  const [history, setHistory] = useState([]);
  const [msg, setMsg] = useState('');
  const roundRef = useRef(null);
  const rafRef = useRef(0);
  const t0Ref = useRef(0);
  const stateRef = useRef({ phase: 'idle', mult: 1, roundId: null });
  const canvasRef = useRef(null);

  const draw = useCallback((m, phaseNow) => {
    const cv = canvasRef.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a0f1e'); bg.addColorStop(1, '#0d1b2e');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    // estrellas
    for (let i = 0; i < 40; i++) {
      const x = (i * 97 + (m * 13) % 89) % W, y = (i * 53) % (H * 0.6);
      ctx.fillStyle = 'rgba(255,255,255,0.5)';
      ctx.fillRect(x, y, 1.6, 1.6);
    }
    // mar al fondo (horizonte corsario) y barco
    const seaY = H - 34;
    ctx.fillStyle = '#0a1626'; ctx.fillRect(0, seaY, W, H - seaY);
    ctx.strokeStyle = 'rgba(0,230,118,0.35)'; ctx.beginPath();
    ctx.moveTo(0, seaY); ctx.lineTo(W, seaY); ctx.stroke();
    // anillo central con el multiplicador (estilo MTT)
    const cx = W / 2, cy = H / 2 - 6;
    const rad = Math.min(110, 62 + Math.min(m, 3) * 16);
    ctx.beginPath(); ctx.arc(cx, cy, rad, -Math.PI / 2, -Math.PI / 2 + Math.min(Math.PI * 2, Math.log(m + 0.99) * 2));
    ctx.lineWidth = 6;
    ctx.strokeStyle = phaseNow === 'crashed' ? '#ef4444' : '#26e2a2';
    ctx.shadowColor = ctx.strokeStyle; ctx.shadowBlur = 18; ctx.stroke(); ctx.shadowBlur = 0;
    ctx.fillStyle = phaseNow === 'crashed' ? '#ef4444' : (phaseNow === 'cashed' ? '#ffd60a' : '#ffffff');
    ctx.font = '900 44px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText(`x${m.toFixed(2)}`, cx, cy + 14);
    // barco gaviota decorativo
    ctx.font = '22px serif'; ctx.fillStyle = '#e2b04a';
    ctx.fillText('⚓', W - 34, seaY - 8);
  }, []);

  const stopLoop = () => cancelAnimationFrame(rafRef.current);

  const finishRound = (phaseNow, extra) => {
    stopLoop();
    stateRef.current.phase = phaseNow;
    setPhase(phaseNow);
    setMsg(extra);
  };

  const loop = () => {
    const t = performance.now() - t0Ref.current;
    const m = Math.exp(t * 0.00025);
    setMult(m);
    stateRef.current.mult = m;
    draw(m, 'flying');
    if (autoOn && m >= autoTarget && stateRef.current.phase === 'flying') {
      cashout(autoTarget);
      return;
    }
    rafRef.current = requestAnimationFrame(loop);
  };

  const play = async () => {
    if (stateRef.current.phase === 'flying') return;
    setMsg('');
    try {
      const r = await fetch(`${API_URL}/api/games/crash/start`, {
        method: 'POST', headers: authHeaders(), body: JSON.stringify({ bet }),
      });
      const d = await r.json();
      if (!r.ok) { setMsg(d.error || 'Error'); return; }
      setBalance(b => b); // saldo se descuenta; se actualiza al cerrar
      roundRef.current = d.roundId;
      stateRef.current = { phase: 'flying', mult: 1, roundId: d.roundId };
      setPhase('flying'); setMult(1);
      t0Ref.current = performance.now();
      stopLoop();
      rafRef.current = requestAnimationFrame(loop);
    } catch (e) { setMsg('Sin conexión con el servidor'); }
  };

  const cashout = async (mOverride) => {
    const m = mOverride || stateRef.current.mult;
    stopLoop();
    stateRef.current.phase = 'closing';
    try {
      const r = await fetch(`${API_URL}/api/games/crash/cashout`, {
        method: 'POST', headers: authHeaders(),
        body: JSON.stringify({ roundId: stateRef.current.roundId, multiplier: Math.floor(m * 100) / 100 }),
      });
      const d = await r.json();
      if (!r.ok) { finishRound('idle', d.error || 'Error'); return; }
      setBalance(d.balance);
      setHistory(h => [d.crashPoint, ...h].slice(0, 12));
      if (d.crashed) {
        setMult(d.crashPoint);
        draw(d.crashPoint, 'crashed');
        finishRound('crashed', `💥 ¡El barco explotó en x${d.crashPoint.toFixed(2)}! Perdiste la apuesta`);
      } else {
        draw(m, 'cashed');
        finishRound('cashed', `⚓ ¡Retirado en x${m.toFixed(2)}! Ganaste ${d.payout.toFixed(2)} NTX`);
      }
    } catch (e) { finishRound('idle', 'Sin conexión'); }
  };

  useEffect(() => {
    draw(1, 'idle');
    return stopLoop;
  }, [draw]);

  return (
    <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
      <div style={{ flex: '1 1 420px', minWidth: '320px' }}>
        <div style={{ display: 'flex', gap: '6px', overflowX: 'auto', padding: '8px', background: '#0d1118', borderRadius: '10px', marginBottom: '8px' }}>
          {history.length === 0 && <span style={{ color: '#5b6a7f', fontSize: '0.78rem' }}>Sin rondas aún</span>}
          {history.map((m, i) => <span key={i} style={chipStyle(m)}>{m.toFixed ? m.toFixed(2) : m}x</span>)}
        </div>
        <canvas ref={canvasRef} width={520} height={340} style={{ width: '100%', maxWidth: '560px', borderRadius: '12px', border: '1px solid #232a38' }} />
        {msg && <div style={{ color: phase === 'crashed' ? '#ef4444' : '#ffd54f', fontWeight: 'bold', marginTop: '8px', fontSize: '0.9rem' }}>{msg}</div>}
      </div>
      <div style={{ flex: '0 0 280px', minWidth: '260px' }}>
        <div style={panelBox}>
          <div style={labelStyle}>Monto de apuesta</div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span style={{ background: '#151a24', border: '1px solid #232a38', borderRadius: '8px', padding: '8px 12px', color: '#00e676', fontWeight: 'bold', flex: 1 }}>🪙 {bet}</span>
            <button onClick={() => setBet(b => Math.max(1, b - 5))} style={btnDark}>−</button>
            <button onClick={() => setBet(b => Math.min(1000, b + 5))} style={btnDark}>+</button>
          </div>
          <div style={{ ...labelStyle, marginTop: '12px' }}>Retiro automático {autoOn ? '' : '(apagado)'}</div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span style={{ background: '#151a24', border: '1px solid #232a38', borderRadius: '8px', padding: '8px 12px', color: '#cfd8e3', fontWeight: 'bold', flex: 1 }}>x{autoTarget.toFixed(2)}</span>
            <button onClick={() => setAutoOn(a => !a)} style={{ ...btnDark, background: autoOn ? '#00e676' : '#1c2230', color: autoOn ? '#0a0f1e' : '#cfd8e3' }}>⏻</button>
          </div>
          {phase === 'flying'
            ? <button onClick={() => cashout()} style={{ width: '100%', marginTop: '16px', padding: '13px', background: '#ffd60a', color: '#12161f', fontWeight: '900', fontSize: '1rem', border: 'none', borderRadius: '10px', cursor: 'pointer' }}>
                ⚓ ¡Retirarse ahora! x{mult.toFixed(2)} → {(bet * mult).toFixed(2)} NTX
              </button>
            : <button onClick={play} style={{ width: '100%', marginTop: '16px', padding: '13px', background: '#26e2a2', color: '#0a0f1e', fontWeight: '900', fontSize: '1rem', border: 'none', borderRadius: '10px', cursor: 'pointer' }}>
                🏴‍☠️ Apostar {bet} NTX
              </button>}
          <div style={{ color: '#5b6a7f', fontSize: '0.72rem', marginTop: '8px' }}>Saldo: 🪙 {Number(balance || 0).toFixed(2)} NTX · Si no te retiras antes del crash, pierdes la apuesta</div>
        </div>
      </div>
    </div>
  );
}

// ═══════════════ HUB (pestañas estilo MTT) ═══════════════
export default function Minigames({ user, balance, setBalance, onBack }) {
  const [tab, setTab] = useState('pachinko');
  return (
    <div style={{ minHeight: '100vh', background: '#080b11', color: '#e8edf4', padding: 'clamp(12px, 3vw, 28px)' }}>
      <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', marginBottom: '18px', flexWrap: 'wrap' }}>
          <button onClick={onBack} style={{ background: '#1c2230', color: '#cfd8e3', border: '1px solid #2d3748', borderRadius: '8px', padding: '8px 14px', cursor: 'pointer' }}>← Volver</button>
          <h1 style={{ margin: 0, fontSize: 'clamp(1.3rem, 4vw, 1.9rem)', fontWeight: '900' }}>🎮 Mini Juegos</h1>
          <span style={{ marginLeft: 'auto', background: '#11151d', border: '1px solid #232a38', borderRadius: '20px', padding: '7px 14px', color: '#00e676', fontWeight: 'bold', fontSize: '0.9rem' }}>🪙 {Number(balance || 0).toFixed(2)}</span>
        </div>
        <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
          {[['pachinko', '🎯 Pachinko'], ['crash', '🏴‍☠️ Crash del Corsario']].map(([k, label]) => (
            <button key={k} onClick={() => setTab(k)}
              style={{ padding: '10px 20px', borderRadius: '10px', border: tab === k ? '1px solid #e2b04a' : '1px solid #232a38', background: tab === k ? 'rgba(226,176,74,0.12)' : '#11151d', color: tab === k ? '#ffd60a' : '#8fa1b8', fontWeight: 'bold', cursor: 'pointer', fontSize: '0.92rem' }}>
              {label}
            </button>
          ))}
        </div>
        {tab === 'pachinko'
          ? <Pachinko balance={balance} setBalance={setBalance} />
          : <CrashCorsario balance={balance} setBalance={setBalance} />}
      </div>
    </div>
  );
}
