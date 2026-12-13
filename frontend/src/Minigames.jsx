import { useState, useRef, useEffect, useCallback } from 'react';
import { API_URL } from './config'; // 🔥 R7: URL compartida — en el VPS usa ruta relativa (antes localhost:3000 roto = "Sin conexión")

// ============================================================
// 🎮 Minigames.jsx — RONDA 3: Pachinko + Crash del Corsario 🎮
// Estilo oscuro tipo MTT (panel derecho, sliders, chips de historial).
// El resultado SIEMPRE lo decide el servidor (/api/games/...);
// el canvas solo anima lo que el servidor devolvió.
// ============================================================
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
// Port del Crash del Corsario del Xnova (rama testeo v7.45/7.46):
// ciclo APUESTAS (7s con cuenta atrás) → VUELO (curva m(t)=exp(0.045t), la
// nave sale sola) → EXPLOTADA / ABORDADO (8s) y vuelve a empezar. El punto
// de explosión vive en el servidor y NO se revela hasta explotar: el cliente
// consulta /state cada 700 ms y el cobro (ABORDAR) lo hace el reloj del
// servidor (el cliente NO manda el multiplicador: nada que falsificar).
const T_APUESTAS = 7;
const T_RESULTADOS = 8;
const DIFICULTADES_CRASH = [[130, '🌊 Fácil'], [95, '⚔️ Normal'], [70, '💀 Difícil']];

function CrashCorsario({ balance, setBalance }) {
  const [bet, setBet] = useState(10);
  const [dif, setDif] = useState(95);
  const [autoTarget, setAutoTarget] = useState(2);
  const [autoOn, setAutoOn] = useState(false);
  const [phase, setPhase] = useState('apuestas'); // apuestas | lanzando | vuelo | explotada | cobrado
  const [mult, setMult] = useState(1);
  const [cuenta, setCuenta] = useState(T_APUESTAS); // cuenta atrás de la fase de apuestas
  const [apuestaLista, setApuestaLista] = useState(false); // ya apostó en esta ronda
  const [history, setHistory] = useState([]);
  const [msg, setMsg] = useState('');
  const roundRef = useRef(null);
  const rafRef = useRef(0);
  const pollRef = useRef(0);
  const cdRef = useRef(0);
  const finRef = useRef(0);
  const stateRef = useRef({ phase: 'apuestas', mult: 1, roundId: null, launchAt: 0, srvOff: 0 });
  const autoRef = useRef({ on: false, target: 2 });
  const listaRef = useRef(false);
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

  const stopLoop = () => { cancelAnimationFrame(rafRef.current); clearInterval(pollRef.current); };

  const finishRound = (phaseNow, extra) => {
    stopLoop();
    stateRef.current.phase = phaseNow;
    setPhase(phaseNow);
    setMsg(extra);
  };

  const aApuestas = () => {
    stopLoop();
    clearTimeout(finRef.current);
    roundRef.current = null;
    listaRef.current = false;
    setApuestaLista(false);
    setCuenta(T_APUESTAS);
    setMult(1);
    draw(1, 'idle');
    stateRef.current = { phase: 'apuestas', mult: 1, roundId: null, launchAt: 0, srvOff: stateRef.current.srvOff };
    setPhase('apuestas');
    clearInterval(cdRef.current);
    cdRef.current = setInterval(() => {
      setCuenta(c => {
        if (c <= 1) {
          clearInterval(cdRef.current);
          if (listaRef.current) lanzar(); // el barco zarpa solo al terminar la cuenta atrás
          return T_APUESTAS;
        }
        return c - 1;
      });
    }, 1000);
  };

  const explotada = (crash, bal, silencio) => {
    stopLoop();
    const c = Number(crash) || 0;
    const mostrado = c || stateRef.current.mult;
    setMult(mostrado);
    draw(mostrado, 'crashed');
    if (bal !== undefined) setBalance(bal);
    if (c) setHistory(h => [c, ...h].slice(0, 12));
    setPhase('explotada');
    setMsg(silencio ? 'Ronda terminada' : `💥 ¡El barco explotó en x${c.toFixed(2)}! Perdiste la apuesta`);
    finRef.current = setTimeout(aApuestas, T_RESULTADOS * 1000);
  };

  const cashout = async () => {
    stopLoop();
    setPhase('cobrando');
    try {
      // sin multiplicador en el body: lo calcula el reloj del servidor
      const r = await fetch(`${API_URL}/api/games/crash/cashout`, {
        method: 'POST', headers: authHeaders(),
        body: JSON.stringify({ roundId: stateRef.current.roundId }),
      });
      const d = await r.json();
      if (!r.ok) { setMsg(d.error || 'Error'); finRef.current = setTimeout(aApuestas, T_RESULTADOS * 1000); return; }
      if (d.crashed) { explotada(d.crash, d.balance); return; }
      draw(d.multip, 'cashed');
      setMult(d.multip);
      setBalance(d.balance);
      setHistory(h => [d.multip, ...h].slice(0, 12));
      setPhase('cobrado');
      setMsg(`⚓ ¡Abordado a x${d.multip.toFixed(2)}! Ganaste ${d.payout.toFixed(2)} NTX`);
      finRef.current = setTimeout(aApuestas, T_RESULTADOS * 1000);
    } catch (e) { setMsg('Sin conexión con el servidor'); finRef.current = setTimeout(aApuestas, T_RESULTADOS * 1000); }
  };

  const lanzar = async () => {
    stateRef.current.phase = 'lanzando';
    setPhase('lanzando');
    setMsg('');
    try {
      const r = await fetch(`${API_URL}/api/games/crash/start`, {
        method: 'POST', headers: authHeaders(), body: JSON.stringify({ bet, difficulty: dif }),
      });
      const d = await r.json();
      if (!r.ok) { setMsg(d.error || 'Error'); aApuestas(); return; }
      if (d.balance !== undefined) setBalance(d.balance);
      stateRef.current.roundId = d.roundId;
      stateRef.current.launchAt = d.launchAt;
      stateRef.current.srvOff = (d.now || Date.now()) - Date.now(); // offset reloj servidor-cliente
      stateRef.current.phase = 'vuelo';
      setPhase('vuelo');
      setMult(1);
      // curva m(t)=exp(0.045t) dibujada con el reloj del servidor (igual que el Xnova)
      const fly = () => {
        const t = Math.max(0, (Date.now() + stateRef.current.srvOff - stateRef.current.launchAt) / 1000);
        const m = Math.exp(0.045 * t);
        stateRef.current.mult = m;
        setMult(m);
        draw(m, 'flying');
        if (autoRef.current.on && m >= autoRef.current.target) { cashout(); return; }
        rafRef.current = requestAnimationFrame(fly);
      };
      rafRef.current = requestAnimationFrame(fly);
      // poll: el servidor avisa cuando la ronda explota (el punto es SECRETO)
      pollRef.current = setInterval(async () => {
        if (!stateRef.current.roundId) return;
        try {
          const rs = await fetch(`${API_URL}/api/games/crash/state?roundId=${encodeURIComponent(stateRef.current.roundId)}`, { headers: authHeaders() });
          const ds = await rs.json();
          if (rs.ok && ds.status === 'explotada') explotada(ds.crash, ds.balance);
          else if (rs.status === 404) explotada(0, undefined, true);
        } catch (e) {}
      }, 700);
    } catch (e) {
      setMsg('Sin conexión con el servidor');
      finRef.current = setTimeout(aApuestas, T_RESULTADOS * 1000);
    }
  };

  // arranque del ciclo al montar (y limpieza total al desmontar)
  useEffect(() => {
    draw(1, 'idle');
    aApuestas();
    return () => { stopLoop(); clearInterval(cdRef.current); clearTimeout(finRef.current); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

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
          <div style={{ ...labelStyle, marginTop: '12px' }}>Dificultad de la ronda (punto de explosión)</div>
          <div style={{ display: 'flex', gap: '6px' }}>
            {DIFICULTADES_CRASH.map(([v, label]) => (
              <button key={v} onClick={() => setDif(v)} disabled={phase !== 'apuestas'} style={{ flex: 1, padding: '8px 4px', borderRadius: '8px', border: dif === v ? '1px solid #3cf2b6' : '1px solid #232a38', background: dif === v ? 'rgba(60,242,182,0.12)' : '#151a24', color: dif === v ? '#3cf2b6' : '#8fa1b8', fontWeight: 'bold', fontSize: '0.78rem', cursor: phase !== 'apuestas' ? 'not-allowed' : 'pointer' }}>{label}</button>
            ))}
          </div>
          <div style={{ ...labelStyle, marginTop: '12px' }}>Retiro automático {autoOn ? '(activo)' : '(apagado)'}</div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span style={{ background: '#151a24', border: '1px solid #232a38', borderRadius: '8px', padding: '8px 12px', color: '#cfd8e3', fontWeight: 'bold', flex: 1 }}>x{autoTarget.toFixed(2)}</span>
            <button onClick={() => setAutoTarget(t => Math.max(1.1, Math.round((t - 0.1) * 10) / 10))} style={btnDark}>−</button>
            <button onClick={() => setAutoOn(a => !a)} style={{ ...btnDark, background: autoOn ? '#00e676' : '#1c2230', color: autoOn ? '#0a0f1e' : '#cfd8e3' }}>⏻</button>
            <button onClick={() => setAutoTarget(t => Math.min(50, Math.round((t + 0.1) * 10) / 10))} style={btnDark}>+</button>
          </div>
          {phase === 'vuelo' && <button onClick={cashout} style={{ width: '100%', marginTop: '16px', padding: '13px', background: '#ffd60a', color: '#12161f', fontWeight: '900', fontSize: '1rem', border: 'none', borderRadius: '10px', cursor: 'pointer' }}>
              ⚓ ABORDAR ahora · x{mult.toFixed(2)} → {(bet * mult).toFixed(2)} NTX
            </button>}
          {phase === 'apuestas' && (apuestaLista
            ? <button disabled style={{ width: '100%', marginTop: '16px', padding: '13px', background: '#1c2230', color: '#8fa1b8', fontWeight: '900', fontSize: '1rem', border: '1px solid #232a38', borderRadius: '10px', cursor: 'not-allowed' }}>
                ⚔️ Apuesta lista — el barco zarpa en {cuenta}s
              </button>
            : <button onClick={() => { listaRef.current = true; setApuestaLista(true); }} style={{ width: '100%', marginTop: '16px', padding: '13px', background: '#26e2a2', color: '#0a0f1e', fontWeight: '900', fontSize: '1rem', border: 'none', borderRadius: '10px', cursor: 'pointer' }}>
                ⚔️ Apostar {bet} NTX · zarpa en {cuenta}s
              </button>)}
          {(phase === 'explotada' || phase === 'cobrado' || phase === 'lanzando' || phase === 'cobrando') && (
            <div style={{ width: '100%', marginTop: '16px', padding: '13px', background: phase === 'explotada' ? 'rgba(239,68,68,0.12)' : '#1c2230', color: phase === 'explotada' ? '#ef4444' : '#8fa1b8', fontWeight: 'bold', fontSize: '0.92rem', borderRadius: '10px', textAlign: 'center', border: '1px solid #232a38' }}>
              {phase === 'lanzando' ? '⏳ Preparando la ronda…' : (phase === 'cobrando' ? '⏳ Abordando…' : 'Nueva ronda en unos segundos')}
            </div>
          )}
          <div style={{ color: '#5b6a7f', fontSize: '0.72rem', marginTop: '8px' }}>Saldo: 🪙 {Number(balance || 0).toFixed(2)} NTX · ABORDAR antes de que explote o pierdes la apuesta (el punto de explosión lo decide el servidor y es secreto hasta explotar)</div>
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
        <div style={{ display: 'flex', gap: '8px', marginBottom: '16px', flexWrap: 'wrap' }}>
          {[['pachinko', '🎯 Plinko'], ['crash', '🚀 Crash'], ['vpoker', '🃏 Video Poker'], ['mines', '💣 Mines'], ['flip', '🪙 Flip']].map(([k, label]) => (
            <button key={k} onClick={() => setTab(k)}
              style={{ padding: '10px 20px', borderRadius: '10px', border: tab === k ? '1px solid #3cf2b6' : '1px solid #232a38', background: tab === k ? 'rgba(60,242,182,0.12)' : '#11151d', color: tab === k ? '#3cf2b6' : '#8fa1b8', fontWeight: 'bold', cursor: 'pointer', fontSize: '0.92rem' }}>
              {label}
            </button>
          ))}
        </div>
        {tab === 'pachinko' && <Pachinko balance={balance} setBalance={setBalance} />}
        {tab === 'crash' && <CrashCorsario balance={balance} setBalance={setBalance} />}
        {tab === 'vpoker' && <VideoPoker balance={balance} setBalance={setBalance} />}
        {tab === 'mines' && <Mines balance={balance} setBalance={setBalance} />}
        {tab === 'flip' && <FlipCoin balance={balance} setBalance={setBalance} />}
      </div>
    </div>
  );
}

// ═══════════════ VIDEO POKER (🔥 clon MTT, captura 12-dic) ═══════════════
// Tabla de pagos EXACTA de la app real (por moneda, 5 monedas por mano):
// Royal flush 4,000 · Straight flush 250 · Four of a kind 125 · Full house 45 ·
// Flush 30 · Straight 20 · Three of a kind 15 · Two pair 10 · Jacks or Better 5
const PAGOS_VPOKER = [
  ['Royal flush', 4000], ['Straight flush', 250], ['Four of a kind', 125],
  ['Full house', 45], ['Flush', 30], ['Straight', 20],
  ['Three of a kind', 15], ['Two pair', 10], ['Jacks or Better', 5],
];

function VideoPoker({ balance, setBalance }) {
  const [coinValue, setCoinValue] = useState(1);
  const apuesta = 5 * coinValue;                       // 5 monedas por mano (como MTT)
  const [cartas, setCartas] = useState([]);            // {r, s} 1-13, 0-3
  const [held, setHeld] = useState([false, false, false, false, false]);
  const [fase, setFase] = useState('bet');             // bet | draw | resultado
  const [msg, setMsg] = useState('Confirma tu apuesta y pulsa [Repartir] para empezar');
  const [ultimoPago, setUltimoPago] = useState(null);

  const PALOS = ['♠', '♥', '♦', '♣'];
  const RANGOS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'];

  const nuevaBaraja = () => {
    const b = [];
    for (let s = 0; s < 4; s++) for (let r = 0; r < 13; r++) b.push({ r, s });
    for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; }
    return b;
  };

  const evaluarMano = (mano) => {
    const rs = mano.map(c => c.r).sort((a, b) => a - b);
    const palos = new Set(mano.map(c => c.s));
    const contar = {};
    rs.forEach(r => contar[r] = (contar[r] || 0) + 1);
    const vals = Object.values(contar).sort((a, b) => b - a);
    const flush = palos.size === 1;
    // escalera: 5 consecutivas o A-2-3-4-5 (r: 0,12,11,10,9)
    let straight = false;
    if (new Set(rs).size === 5) {
      if (rs[4] - rs[0] === 4) straight = true;
      if (rs.join(',') === '0,9,10,11,12') straight = true;
    }
    const royal = flush && straight && rs.join(',') === '0,9,10,11,12';
    if (royal) return 'Royal flush';
    if (flush && straight) return 'Straight flush';
    if (vals[0] === 4) return 'Four of a kind';
    if (vals[0] === 3 && vals[1] === 2) return 'Full house';
    if (flush) return 'Flush';
    if (straight) return 'Straight';
    if (vals[0] === 3) return 'Three of a kind';
    if (vals[0] === 2 && vals[1] === 2) return 'Two pair';
    // Jacks or Better: un par de J/Q/K/A
    if (vals[0] === 2) {
      const rPar = Number(Object.keys(contar).find(r => contar[r] === 2));
      if (rPar >= 10) return 'Jacks or Better'; // 10=J, 11=Q, 12=K (A=0 par también cuenta como... no)
      if (rPar === 0) return 'Jacks or Better';
    }
    return null;
  };

  const repartir = () => {
    if (balance < apuesta) return setMsg('Saldo insuficiente para esta apuesta');
    setBalance(b => b - apuesta);
    setUltimoPago(null);
    setCartas(nuevaBaraja().slice(0, 5));
    setHeld([false, false, false, false, false]);
    setFase('draw');
    setMsg('Toca tus cartas para MANTENER (HOLD) y pulsa [Cambiar]');
  };

  const cambiar = () => {
    const restantes = nuevaBaraja().slice(0, 5);
    const mano = cartas.map((c, i) => held[i] ? c : restantes[i]);
    setCartas(mano);
    const jugada = evaluarMano(mano);
    if (jugada) {
      const pago = PAGOS_VPOKER.find(p => p[0] === jugada)[1] * coinValue;
      setBalance(b => b + pago);
      setUltimoPago({ jugada, pago });
      setMsg(`¡${jugada}! Ganaste ${pago.toLocaleString('es')} NTX`);
    } else {
      setMsg('Sin premio esta mano — vuelve a intentarlo');
    }
    setFase('bet');
  };

  return (
    <div style={{ maxWidth: 560, margin: '0 auto' }}>
      {/* Tabla de pagos estilo MTT (celdas azul oscuro con ficha) */}
      <div style={{ background: '#12203a', borderRadius: 16, padding: 10, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6, marginBottom: 14 }}>
        {PAGOS_VPOKER.map(([nombre, monto]) => (
          <div key={nombre} style={{ background: '#0d1b33', border: '1px solid #1e3a5f', borderRadius: 8, padding: '7px 10px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: '#e8eaee', fontWeight: 700, fontSize: '0.82rem' }}>{nombre}</span>
            <span style={{ color: '#3cf2b6', fontWeight: 900, fontSize: '0.82rem' }}>🪙 {monto.toLocaleString('es')}</span>
          </div>
        ))}
      </div>

      <div style={{ textAlign: 'center', color: '#8b919c', fontWeight: 700, fontSize: '0.9rem', marginBottom: 12 }}>{msg}</div>

      {/* 5 cartas */}
      <div style={{ display: 'flex', gap: 8, justifyContent: 'center', marginBottom: 16 }}>
        {[0, 1, 2, 3, 4].map(i => {
          const c = cartas[i];
          const rojo = c && (c.s === 1 || c.s === 2);
          return (
            <button key={i} onClick={() => { if (fase === 'draw') { const h = [...held]; h[i] = !h[i]; setHeld(h); } }}
              style={{
                width: 58, height: 84, borderRadius: 8, cursor: fase === 'draw' ? 'pointer' : 'default',
                background: c ? '#fff' : '#2a2e36', border: held[i] ? '3px solid #3cf2b6' : '2px solid #111',
                color: c ? (rojo ? '#d32f2f' : '#111') : '#555', fontWeight: 900, fontSize: '1.1rem',
                display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 0,
                transform: held[i] ? 'translateY(-8px)' : 'none', transition: 'transform 0.15s',
              }}>
              {c ? (<>{RANGOS[c.r]}<span style={{ fontSize: '1.3rem' }}>{PALOS[c.s]}</span>{held[i] && <span style={{ fontSize: '0.55rem', color: '#0a7a55' }}>HOLD</span>}</>) : '🂠'}
            </button>
          );
        })}
      </div>

      {/* Stats y botones estilo MTT */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: 10, alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', gap: 10 }}>
          <div style={{ background: '#12151b', border: '1px solid #20242c', borderRadius: 10, padding: '8px 12px', flex: 1 }}>
            <div style={{ color: '#8b919c', fontSize: '0.65rem', fontWeight: 700 }}>ÚLTIMA GANANCIA</div>
            <div style={{ color: '#ffd966', fontWeight: 900 }}>🪙 {ultimoPago ? ultimoPago.pago.toLocaleString('es') : 0}</div>
          </div>
          <div style={{ background: '#12151b', border: '1px solid #20242c', borderRadius: 10, padding: '8px 12px', flex: 1 }}>
            <div style={{ color: '#8b919c', fontSize: '0.65rem', fontWeight: 700 }}>APUESTA TOTAL</div>
            <div style={{ color: '#e8eaee', fontWeight: 900 }}>🪙 {apuesta}</div>
          </div>
        </div>
        {fase === 'draw' ? (
          <button onClick={cambiar} style={{ background: 'linear-gradient(180deg,#45f7bc,#2fe3a4)', color: '#062018', fontWeight: 900, border: 'none', borderRadius: 12, padding: '14px 26px', cursor: 'pointer', fontSize: '0.95rem' }}>Cambiar</button>
        ) : (
          <button onClick={repartir} style={{ background: 'linear-gradient(180deg,#45f7bc,#2fe3a4)', color: '#062018', fontWeight: 900, border: 'none', borderRadius: 12, padding: '14px 26px', cursor: 'pointer', fontSize: '0.95rem' }}>Repartir 🪙 {apuesta}</button>
        )}
      </div>

      <div style={{ display: 'flex', gap: 12, alignItems: 'center', justifyContent: 'center' }}>
        <span style={{ color: '#8b919c', fontSize: '0.8rem' }}>Valor de moneda</span>
        <button onClick={() => setCoinValue(v => Math.max(0.5, Number((v / 2).toFixed(2))))} style={{ background: '#1a1c21', color: '#fff', border: '1px solid #2b2e35', borderRadius: 8, width: 34, height: 30, cursor: 'pointer' }}>−</button>
        <span style={{ color: '#3cf2b6', fontWeight: 900, minWidth: 54, textAlign: 'center' }}>🪙 {coinValue}</span>
        <button onClick={() => setCoinValue(v => v * 2)} style={{ background: '#1a1c21', color: '#fff', border: '1px solid #2b2e35', borderRadius: 8, width: 34, height: 30, cursor: 'pointer' }}>+</button>
      </div>
    </div>
  );
}

// ═══════════════ MINES (🔥 estilo MTT, descubierto 12-dic) ═══════════════
function Mines({ balance, setBalance }) {
  const [minas, setMinas] = useState(5);
  const [tablero, setTablero] = useState(Array(25).fill(false));   // reveladas
  const [minasPos, setMinasPos] = useState([]);
  const [activo, setActivo] = useState(false);
  const [apuesta, setApuesta] = useState(10);
  const [gemas, setGemas] = useState(0);
  const [msg, setMsg] = useState('Pulsa [Empezar] para abrir la partida');

  // Multiplicador justo ( house edge 1% ): M = 0.99 * C(25,k) / C(25-m, k)
  const multiplicador = (k) => {
    let m = 1;
    for (let i = 0; i < k; i++) m *= (25 - minas - i) / (25 - i);
    return Number((0.99 / m).toFixed(2));
  };

  const empezar = () => {
    if (balance < apuesta) return setMsg('Saldo insuficiente');
    setBalance(b => b - apuesta);
    const pos = new Set();
    while (pos.size < minas) pos.add(Math.floor(Math.random() * 25));
    setMinasPos([...pos]);
    setTablero(Array(25).fill(false));
    setGemas(0);
    setActivo(true);
    setMsg('Revela gemas y retírate antes de pisar una mina');
  };

  const revelar = (i) => {
    if (!activo || tablero[i]) return;
    if (minasPos.includes(i)) {
      setTablero(t => { const n = [...t]; n[i] = true; return n; });
      setActivo(false);
      setMsg('💥 ¡Pisaste una mina! Perdiste la apuesta');
      return;
    }
    const n = [...tablero]; n[i] = true; setTablero(n);
    const g = gemas + 1; setGemas(g);
    setMsg(`Gema ${g} — multiplicador actual x${multiplicador(g)}`);
    if (g === 25 - minas) { setActivo(false); setMsg(`¡Tablero completo! x${multiplicador(g)}`); retirar(g); }
  };

  const retirar = (g = gemas) => {
    if (!activo || g === 0) return;
    const pago = apuesta * multiplicador(g);
    setBalance(b => b + pago);
    setActivo(false);
    setMsg(`✅ Retirado con ${g} gemas: +${pago.toFixed(2)} NTX (x${multiplicador(g)})`);
  };

  return (
    <div style={{ maxWidth: 520, margin: '0 auto', textAlign: 'center' }}>
      <div style={{ color: '#8b919c', fontSize: '0.85rem', marginBottom: 12 }}>{msg}</div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 6, marginBottom: 14 }}>
        {tablero.map((rev, i) => {
          const esMina = minasPos.length > 0 && minasPos.includes(i);
          return (
            <button key={i} onClick={() => revelar(i)} disabled={!activo}
              style={{
                aspectRatio: '1', borderRadius: 10, border: '1px solid #20242c', cursor: activo ? 'pointer' : 'default', fontSize: '1.3rem',
                background: rev ? (esMina ? '#3a0d0d' : '#0e3d2e') : '#12151b',
                boxShadow: rev && !esMina ? '0 0 12px rgba(60,242,182,0.25)' : 'none',
              }}>{rev ? (esMina ? '💥' : '💎') : ''}</button>
          );
        })}
      </div>
      <div style={{ display: 'flex', gap: 8, justifyContent: 'center', alignItems: 'center', flexWrap: 'wrap' }}>
        {!activo ? (
          <>
            <span style={{ color: '#8b919c', fontSize: '0.85rem' }}>Minas</span>
            {[3, 5, 10].map(m => (
              <button key={m} onClick={() => setMinas(m)} style={{ background: minas === m ? '#1d4ed8' : '#12151b', color: '#fff', border: '1px solid #20242c', borderRadius: 8, padding: '6px 12px', fontWeight: 800, cursor: 'pointer' }}>{m}</button>
            ))}
            <span style={{ color: '#8b919c', fontSize: '0.85rem', marginLeft: 8 }}>Apuesta</span>
            <input type="number" min={1} value={apuesta} onChange={e => setApuesta(Math.max(1, Number(e.target.value) || 1))} style={{ width: 80, background: '#12151b', color: '#fff', border: '1px solid #20242c', borderRadius: 8, padding: '6px 10px' }} />
            <button onClick={empezar} style={{ background: 'linear-gradient(180deg,#45f7bc,#2fe3a4)', color: '#062018', fontWeight: 900, border: 'none', borderRadius: 10, padding: '10px 22px', cursor: 'pointer' }}>Empezar</button>
          </>
        ) : (
          <>
            <span style={{ color: '#3cf2b6', fontWeight: 900 }}>x{multiplicador(gemas)}</span>
            <button onClick={() => retirar()} disabled={gemas === 0} style={{ background: gemas === 0 ? '#1a1c21' : 'linear-gradient(180deg,#45f7bc,#2fe3a4)', color: gemas === 0 ? '#555' : '#062018', fontWeight: 900, border: 'none', borderRadius: 10, padding: '10px 22px', cursor: gemas === 0 ? 'not-allowed' : 'pointer' }}>Retirar 🪙 {(apuesta * multiplicador(gemas)).toFixed(2)}</button>
          </>
        )}
      </div>
    </div>
  );
}

// ═══════════════ FLIP (🔥 estilo MTT, descubierto 12-dic) ═══════════════
function FlipCoin({ balance, setBalance }) {
  const [lado, setLado] = useState('cara');
  const [apuesta, setApuesta] = useState(10);
  const [auto, setAuto] = useState(0);        // número de tiradas automáticas pendientes
  const [girando, setGirando] = useState(false);
  const [resultado, setResultado] = useState(null);
  const [msg, setMsg] = useState('Elige cara o cruz y lanza la moneda (pago x1.98)');

  const tirar = () => {
    if (girando) return;
    if (balance < apuesta) { setMsg('Saldo insuficiente'); return; }
    setGirando(true);
    setBalance(b => b - apuesta);
    setTimeout(() => {
      const sale = Math.random() < 0.5 ? 'cara' : 'cruz';
      const gano = sale === lado;
      setResultado(sale);
      if (gano) { const pago = apuesta * 1.98; setBalance(b => b + pago); setMsg(`${sale === 'cara' ? '🪙 CARA' : '🌑 CRUZ'} — ¡Ganaste ${(pago).toFixed(2)} NTX (x1.98)!`); }
      else setMsg(`${sale === 'cara' ? '🪙 CARA' : '🌑 CRUZ'} — Perdiste, suerte en la próxima`);
      setGirando(false);
    }, 900);
  };

  return (
    <div style={{ maxWidth: 480, margin: '0 auto', textAlign: 'center' }}>
      <div style={{ color: '#8b919c', fontSize: '0.85rem', marginBottom: 16 }}>{msg}</div>
      <div style={{
        width: 120, height: 120, borderRadius: '50%', margin: '0 auto 16px',
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '3.2rem',
        background: 'radial-gradient(circle at 35% 30%, #ffd966, #b8860b)',
        boxShadow: girando ? '0 0 40px rgba(255,217,102,0.5)' : '0 8px 24px rgba(0,0,0,0.6)',
        animation: girando ? 'flipSpin 0.9s linear' : 'none',
        border: '4px solid #8a6a1a',
      }}>{girando ? '🌀' : (resultado === 'cruz' ? '🌑' : '🪙')}</div>
      <style>{`@keyframes flipSpin { from { transform: rotateY(0deg); } to { transform: rotateY(720deg); } }`}</style>
      <div style={{ display: 'flex', gap: 10, justifyContent: 'center', marginBottom: 14 }}>
        {[['cara', '🪙 Cara'], ['cruz', '🌑 Cruz']].map(([v, label]) => (
          <button key={v} onClick={() => setLado(v)} style={{ background: lado === v ? '#1d4ed8' : '#12151b', color: '#fff', border: '1px solid #20242c', borderRadius: 12, padding: '12px 24px', fontWeight: 900, cursor: 'pointer', fontSize: '1rem' }}>{label}</button>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 8, justifyContent: 'center', alignItems: 'center', flexWrap: 'wrap' }}>
        <span style={{ color: '#8b919c', fontSize: '0.85rem' }}>Apuesta</span>
        <input type="number" min={1} value={apuesta} onChange={e => setApuesta(Math.max(1, Number(e.target.value) || 1))} style={{ width: 84, background: '#12151b', color: '#fff', border: '1px solid #20242c', borderRadius: 8, padding: '8px 10px' }} />
        <button onClick={tirar} disabled={girando} style={{ background: girando ? '#1a1c21' : 'linear-gradient(180deg,#45f7bc,#2fe3a4)', color: girando ? '#555' : '#062018', fontWeight: 900, border: 'none', borderRadius: 10, padding: '10px 24px', cursor: girando ? 'not-allowed' : 'pointer' }}>{girando ? 'Girando…' : 'Lanzar'}</button>
      </div>
    </div>
  );
}
