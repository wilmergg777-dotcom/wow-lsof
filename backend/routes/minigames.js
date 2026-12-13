// ============================================================
// 🎮 minigames.js — RONDA 3: Pachinko + Crash del Corsario 🎮
// ============================================================
// Juegos de azar con RNG del SERVIDOR (el cliente solo anima).
// Saldos en wallets.balance_ntx. Historial en minigames_history.
//   * Pachinko: camino binomial (50/50 por fila) -> distribución
//     centrada; los multiplicadores se normalizan por tabla para
//     dejar un margen de la casa del 4-5% en cualquier nº de filas.
//   * Crash: punto de crash = 0.98 / (1 - u) capado a 500x, así el
//     2% de las rondas crashea en x1.00 y el margen de la casa ~2%.
const express = require('express');
const router = express.Router();
const pool = require('../db');
const { verifyToken } = require('../middlewares/auth');
const { betLimiter } = require('../middlewares/rateLimiter');

// ---------- utilidades de saldo ----------
async function deduct(userId, amount) {
    const [r] = await pool.query(
        'UPDATE wallets SET balance_ntx = balance_ntx - ? WHERE user_id = ? AND balance_ntx >= ?',
        [amount, userId, amount]
    );
    return r.affectedRows === 1;
}
async function credit(userId, amount) {
    if (amount <= 0) return;
    await pool.query('UPDATE wallets SET balance_ntx = balance_ntx + ? WHERE user_id = ?', [amount, userId]);
}
async function logGame(userId, game, bet, payout, multiplier, meta) {
    await pool.query(
        'INSERT INTO minigames_history (user_id, game, bet, payout, multiplier, meta) VALUES (?, ?, ?, ?, ?, ?)',
        [userId, game, bet, payout, multiplier || null, meta ? JSON.stringify(meta) : null]
    );
}

// ---------- PACHINKO ----------
// Multiplicadores por dificultad calculados sobre la distancia al borde:
// mult(e) = floorMult + edgeMult * e^k, con e=0 en el centro y e=1 en el borde.
// Después se reescala toda la tabla para que el EV sea el objetivo (margen casa).
const PACHINKO_CONFIG = {
    low:    { floor: 0.40, edge: 5.0,  k: 3.0, targetEV: 0.96 },
    medium: { floor: 0.30, edge: 9.0,  k: 3.5, targetEV: 0.95 },
    high:   { floor: 0.20, edge: 29.0, k: 4.0, targetEV: 0.95 },
    expert: { floor: 0.10, edge: 119.0, k: 5.0, targetEV: 0.94 },
};

function pachinkoTable(difficulty, rows) {
    const cfg = PACHINKO_CONFIG[difficulty] || PACHINKO_CONFIG.medium;
    const buckets = rows + 1;
    const center = (buckets - 1) / 2;
    const raw = [];
    for (let i = 0; i < buckets; i++) {
        const e = Math.abs(i - center) / center; // 0 centro, 1 borde
        raw.push(cfg.floor + cfg.edge * Math.pow(e, cfg.k));
    }
    // Normalizar EV con la distribución binomial rows choose i / 2^rows
    let ev = 0;
    let comb = 1;
    for (let i = 0; i < buckets; i++) {
        ev += (comb / Math.pow(2, rows)) * raw[i];
        comb = (comb * (rows - i)) / (i + 1);
    }
    const scale = cfg.targetEV / ev;
    return raw.map(m => Math.max(0.01, Math.round(m * scale * 100) / 100));
}

router.post('/games/pachinko/play', verifyToken, betLimiter, async (req, res) => {
    try {
        const difficulty = String(req.body.difficulty || 'medium');
        const rows = Math.min(16, Math.max(8, parseInt(req.body.rows, 10) || 12));
        const balls = Math.min(100, Math.max(1, parseInt(req.body.balls, 10) || 1));
        const bet = Math.min(1000, Math.max(1, parseFloat(req.body.bet) || 0));
        if (!PACHINKO_CONFIG[difficulty]) return res.status(400).json({ error: 'Dificultad invalida' });
        const totalBet = Math.round(bet * balls * 100) / 100;
        if (!(await deduct(req.user.id, totalBet))) {
            return res.status(400).json({ error: 'Saldo insuficiente' });
        }
        const table = pachinkoTable(difficulty, rows);
        const center = rows / 2;
        const landings = [];
        let totalPayout = 0;
        for (let b = 0; b < balls; b++) {
            let pos = 0;
            const path = [];
            for (let r = 0; r < rows; r++) {
                const right = Math.random() < 0.5;
                if (right) pos++;
                path.push(right ? 1 : 0);
            }
            const mult = table[pos];
            totalPayout += mult * bet;
            landings.push({ pos, mult, path });
        }
        totalPayout = Math.round(totalPayout * 100) / 100;
        await credit(req.user.id, totalPayout);
        await logGame(req.user.id, 'pachinko', totalBet, totalPayout, Math.round((totalPayout / totalBet) * 100) / 100, { difficulty, rows, balls, landings: landings.map(l => l.pos) });
        const [w] = await pool.query('SELECT balance_ntx FROM wallets WHERE user_id = ?', [req.user.id]);
        res.json({ landings, table, totalBet, totalPayout, balance: w[0]?.balance_ntx });
    } catch (error) {
        console.error('pachinko:', error);
        res.status(500).json({ error: 'Error interno del juego' });
    }
});

// ---------- CRASH DEL CORSARIO ----------
const crashRounds = new Map(); // roundId -> {userId, bet, crashPoint, settled, ts}
function newRoundId() { return require('crypto').randomBytes(12).toString('hex'); }

// ---------- CRASH: curva m(t) = exp(0.045t) ----------
// Port de la idea del Crash del Corsario del Xnova (rama testeo v7.45/7.46):
//   * El punto de explosión se decide en el SERVIDOR al lanzar la ronda y
//     NO se revela hasta que explota (nada que falsificar en el cliente).
//   * El cobro (ABORDAR) se hace contra el RELOJ del servidor: el cliente
//     NO manda el multiplicador.
//   * Dificultad balanceable (como gamedu_config crash_dificultad, def 95):
//     <100 más difícil, 100 neutral, >100 más fácil. Rango 30..300.
const CURVA_K = 0.045;
const CRASH_CAP_X100 = 10000; // explosión máxima 100.00x

function tCrashSeg(x100) {
    return Math.log(Math.max(1, x100) / 100) / CURVA_K;
}
function multX100Ahora(round) {
    const t = Math.max(0, (Date.now() - round.launchAt) / 1000);
    return Math.floor(100 * Math.exp(CURVA_K * t));
}
function tirarCrashX100(dificultad) {
    const dif = Math.min(300, Math.max(30, parseInt(dificultad, 10) || 95));
    const u = Math.random();
    let x100 = Math.floor((97.0 / Math.max(0.0001, 1.0 - u)) * (dif / 100.0));
    if (x100 < 100) x100 = 100; // nunca menos de 1.00x
    return Math.min(CRASH_CAP_X100, x100);
}
async function explotarRonda(round) {
    round.settled = true;
    await logGame(round.userId, 'crash', round.bet, 0, round.crashX100 / 100, { crashPoint: round.crashX100 / 100, action: 'crashed' });
}

router.post('/games/crash/start', verifyToken, betLimiter, async (req, res) => {
    try {
        const bet = Math.min(1000, Math.max(1, parseFloat(req.body.bet) || 0));
        if (!(await deduct(req.user.id, bet))) {
            return res.status(400).json({ error: 'Saldo insuficiente' });
        }
        const crashX100 = tirarCrashX100(req.body.difficulty);
        const roundId = newRoundId();
        const launchAt = Date.now();
        crashRounds.set(roundId, { userId: req.user.id, bet, crashX100, settled: false, launchAt, ts: launchAt });
        // Limpieza de rondas viejas (>10 min) como perdidas abandonadas
        for (const [id, r] of crashRounds) {
            if (Date.now() - r.ts > 10 * 60 * 1000 && !r.settled) {
                await explotarRonda(r);
                crashRounds.delete(id);
            }
        }
        const [w] = await pool.query('SELECT balance_ntx FROM wallets WHERE user_id = ?', [req.user.id]);
        res.json({ roundId, bet, launchAt, now: Date.now(), balance: w[0]?.balance_ntx });
    } catch (error) {
        console.error('crash/start:', error);
        res.status(500).json({ error: 'Error interno del juego' });
    }
});

// Estado de la ronda para el poll del cliente (como mode=estado en el Xnova):
// el multiplicador devuelto es el del reloj del servidor, capado justo debajo
// del punto secreto. Cuando la ronda explota SE REVELA el punto.
router.get('/games/crash/state', verifyToken, async (req, res) => {
    try {
        const round = crashRounds.get(String(req.query.roundId || ''));
        if (!round || round.userId !== req.user.id) return res.status(404).json({ error: 'Ronda no encontrada' });
        if (round.settled) return res.json({ status: 'cerrada' });
        const tCrashMs = round.launchAt + tCrashSeg(round.crashX100) * 1000;
        if (Date.now() >= tCrashMs) {
            await explotarRonda(round);
            const [w] = await pool.query('SELECT balance_ntx FROM wallets WHERE user_id = ?', [req.user.id]);
            return res.json({ status: 'explotada', crash: round.crashX100 / 100, balance: w[0]?.balance_ntx });
        }
        const mult = Math.min(multX100Ahora(round) / 100, round.crashX100 / 100 - 0.01);
        res.json({ status: 'vuelo', mult });
    } catch (error) {
        console.error('crash/state:', error);
        res.status(500).json({ error: 'Error interno del juego' });
    }
});

// ABORDAR: el multiplicador lo calcula el SERVIDOR con su reloj
// (el cliente no manda el multiplicador: nada que falsificar).
router.post('/games/crash/cashout', verifyToken, betLimiter, async (req, res) => {
    try {
        const round = crashRounds.get(String(req.body.roundId || ''));
        if (!round || round.userId !== req.user.id) return res.status(404).json({ error: 'Ronda no encontrada' });
        if (round.settled) return res.status(400).json({ error: 'Ronda ya cerrada' });
        const tCrashMs = round.launchAt + tCrashSeg(round.crashX100) * 1000;
        const mult = multX100Ahora(round) / 100;
        if (Date.now() >= tCrashMs || mult >= round.crashX100 / 100) {
            // Llegó tarde: la nave explotó antes del abordaje
            await explotarRonda(round);
            const [w] = await pool.query('SELECT balance_ntx FROM wallets WHERE user_id = ?', [req.user.id]);
            return res.json({ crashed: true, crash: round.crashX100 / 100, payout: 0, balance: w[0]?.balance_ntx });
        }
        const payout = Math.floor(round.bet * mult * 100) / 100;
        await credit(req.user.id, payout);
        round.settled = true;
        await logGame(req.user.id, 'crash', round.bet, payout, mult, { crashPoint: round.crashX100 / 100, action: 'cashout' });
        const [w] = await pool.query('SELECT balance_ntx FROM wallets WHERE user_id = ?', [req.user.id]);
        res.json({ crashed: false, multip: mult, crashPoint: round.crashX100 / 100, payout, balance: w[0]?.balance_ntx });
    } catch (error) {
        console.error('crash/cashout:', error);
        res.status(500).json({ error: 'Error interno del juego' });
    }
});

// ---------- historial compartido de los dos minijuegos ----------
router.get('/games/minigames/history', verifyToken, async (req, res) => {
    try {
        const [rows] = await pool.query(
            'SELECT game, bet, payout, multiplier, played_at FROM minigames_history WHERE user_id = ? ORDER BY played_at DESC LIMIT 20',
            [req.user.id]
        );
        res.json(rows);
    } catch (error) {
        res.status(500).json({ error: 'Error al cargar historial' });
    }
});

module.exports = router;
