const express = require('express');
const router = express.Router();
const pool = require('../db');
const { verifyToken, requireSuperAdmin } = require('../middlewares/auth');
const { requireInternal } = require('../middlewares/internalAuth');
const { crearNotificacion } = require('../utils/notifications');

// ═══════════════════════════════════════════════════════════════════
// 🏆 RONDA 16 (13-dic): TORNEOS CLASIFICATORIOS (estilo ClubGG)
// - El admin crea la tabla de clasificación: título, periodo (inicio~fin)
//   y premio NTX-20 para el 1er puesto.
// - Los puntos = NTX-20 NETO ganado en las mesas CASH durante el periodo
//   (delta de fichas por mano; el motor de poker lo reporta por
//   endpoint interno con X-Internal-Token).
// - Burbuja flotante en el lobby + tabla de posiciones en vivo.
// - Cron (60s): al terminar el tiempo, el premio se acredita AUTOMÁTICO
//   al jugador que está más arriba y se le notifica.
// ═══════════════════════════════════════════════════════════════════

// 🔥 Tablas auto-creadas al arrancar (no hace falta re-importar init_db.sql)
let tablesReady = null;
async function ensureTables() {
    if (!tablesReady) {
        tablesReady = (async () => {
            await pool.query(`CREATE TABLE IF NOT EXISTS leaderboard_tournaments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(120) NOT NULL,
                prize_ntx DECIMAL(18,2) NOT NULL DEFAULT 0,
                start_at DATETIME NOT NULL,
                end_at DATETIME NOT NULL,
                status ENUM('active','finished','cancelled') DEFAULT 'active',
                awarded_user_id INT NULL,
                awarded_username VARCHAR(60) NULL,
                awarded_points DECIMAL(18,2) NULL,
                created_by INT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )`);
            await pool.query(`CREATE TABLE IF NOT EXISTS leaderboard_scores (
                tournament_id INT NOT NULL,
                user_id INT NOT NULL,
                username VARCHAR(60) NOT NULL,
                points DECIMAL(18,2) DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (tournament_id, user_id)
            )`);
        })().catch(e => { tablesReady = null; throw e; });
    }
    return tablesReady;
}
ensureTables().catch(e => console.error('tournaments ensureTables:', e.message));

const activeWindow = "status = 'active' AND NOW() >= start_at AND NOW() <= end_at";

// ─────────────────────────────────────────────────────────────────
// GET /api/tournaments/active → torneo activo (para la burbuja del lobby)
// ─────────────────────────────────────────────────────────────────
router.get('/tournaments/active', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const [rows] = await pool.query(
            `SELECT id, name, prize_ntx, start_at, end_at, status FROM leaderboard_tournaments
             WHERE ${activeWindow} ORDER BY end_at ASC LIMIT 1`
        );
        const [now] = await pool.query('SELECT NOW() AS server_time');
        res.json({ tournament: rows[0] || null, server_time: now[0].server_time });
    } catch (error) {
        console.error('tournaments active GET:', error.message);
        res.status(500).json({ error: 'Error al cargar el torneo clasificatorio' });
    }
});

// ─────────────────────────────────────────────────────────────────
// GET /api/tournaments/leaderboard → tabla de posiciones en vivo + mi puesto
// ─────────────────────────────────────────────────────────────────
router.get('/tournaments/leaderboard', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const [rows] = await pool.query(
            `SELECT id, name, prize_ntx, start_at, end_at, status,
                    awarded_user_id, awarded_username, awarded_points
             FROM leaderboard_tournaments
             WHERE status = 'active' OR (status = 'finished' AND end_at >= NOW() - INTERVAL 1 DAY)
             ORDER BY (status = 'active') DESC, end_at DESC LIMIT 1`
        );
        const t = rows[0] || null;
        const [now] = await pool.query('SELECT NOW() AS server_time');
        if (!t) return res.json({ tournament: null, server_time: now[0].server_time });

        const [top] = await pool.query(
            `SELECT user_id, username, points FROM leaderboard_scores
             WHERE tournament_id = ? ORDER BY points DESC, updated_at ASC LIMIT 50`,
            [t.id]
        );
        top.forEach((r, i) => { r.position = i + 1; r.points = Number(r.points); });

        let me = null;
        const [mine] = await pool.query(
            `SELECT user_id, username, points FROM leaderboard_scores
             WHERE tournament_id = ? AND user_id = ? LIMIT 1`,
            [t.id, req.user.id]
        );
        if (mine[0]) {
            const [ahead] = await pool.query(
                `SELECT COUNT(*) AS n FROM leaderboard_scores
                 WHERE tournament_id = ? AND points > ?`,
                [t.id, mine[0].points]
            );
            me = { position: ahead[0].n + 1, points: Number(mine[0].points), username: mine[0].username };
        }
        res.json({ tournament: t, top, me, server_time: now[0].server_time });
    } catch (error) {
        console.error('tournaments leaderboard GET:', error.message);
        res.status(500).json({ error: 'Error al cargar la clasificación' });
    }
});

// ─────────────────────────────────────────────────────────────────
// INTERNO (motor poker) → puntos por mano: deltas NETOS de fichas
// ─────────────────────────────────────────────────────────────────
router.post('/poker/internal/leaderboard-hand', requireInternal, async (req, res) => {
    try {
        const { deltas } = req.body || {};
        if (!Array.isArray(deltas) || !deltas.length) return res.json({ ok: true, updated: 0 });
        await ensureTables();
        const [active] = await pool.query(`SELECT id FROM leaderboard_tournaments WHERE ${activeWindow}`);
        let updated = 0;
        for (const t of active) {
            for (const d of deltas) {
                if (!d || !d.userId || typeof d.delta !== 'number' || d.delta === 0) continue;
                await pool.query(
                    `INSERT INTO leaderboard_scores (tournament_id, user_id, username, points)
                     VALUES (?, ?, ?, ?)
                     ON DUPLICATE KEY UPDATE points = points + VALUES(points),
                                            username = VALUES(username)`,
                    [t.id, d.userId, String(d.username || 'Jugador').slice(0, 60), d.delta]
                );
                updated++;
            }
        }
        res.json({ ok: true, updated });
    } catch (error) {
        console.error('leaderboard-hand:', error.message);
        res.status(500).json({ error: 'Error al registrar puntos' });
    }
});

// ─────────────────────────────────────────────────────────────────
// ADMIN: crear / listar / terminar / cancelar
// ─────────────────────────────────────────────────────────────────
router.post('/tournaments/admin/create', verifyToken, requireSuperAdmin, async (req, res) => {
    try {
        await ensureTables();
        const { name, prize_ntx, start_at, end_at } = req.body || {};
        const title = String(name || '').trim();
        const prize = Number(prize_ntx);
        if (!title || title.length > 120) return res.status(400).json({ error: 'El título es obligatorio (máx. 120)' });
        if (!Number.isFinite(prize) || prize <= 0) return res.status(400).json({ error: 'Premio NTX-20 inválido' });
        const ini = new Date(start_at), fin = new Date(end_at);
        if (isNaN(ini.getTime()) || isNaN(fin.getTime())) return res.status(400).json({ error: 'Fechas del periodo inválidas' });
        if (fin <= ini) return res.status(400).json({ error: 'El fin del periodo debe ser posterior al inicio' });

        const [exists] = await pool.query(`SELECT id, name, end_at FROM leaderboard_tournaments WHERE status = 'active' LIMIT 1`);
        if (exists[0]) return res.status(400).json({ error: `Ya hay una clasificatoria activa: "${exists[0].name}". Termina o cancela esa antes de crear otra.` });

        const [r] = await pool.query(
            `INSERT INTO leaderboard_tournaments (name, prize_ntx, start_at, end_at, status, created_by)
             VALUES (?, ?, ?, ?, 'active', ?)`,
            [title, prize, ini, fin, req.user.id]
        );
        res.json({ message: `Clasificatoria "${title}" creada — premio ${prize} NTX-20`, id: r.insertId });
    } catch (error) {
        console.error('tournaments create:', error.message);
        res.status(500).json({ error: 'Error al crear la clasificatoria' });
    }
});

router.get('/tournaments/admin/list', verifyToken, requireSuperAdmin, async (req, res) => {
    try {
        await ensureTables();
        const [rows] = await pool.query(
            `SELECT t.*, (SELECT COUNT(*) FROM leaderboard_scores s WHERE s.tournament_id = t.id) AS players,
                    (SELECT s.points FROM leaderboard_scores s WHERE s.tournament_id = t.id ORDER BY s.points DESC, s.updated_at ASC LIMIT 1) AS top_points
             FROM leaderboard_tournaments t ORDER BY t.id DESC LIMIT 30`
        );
        const [now] = await pool.query('SELECT NOW() AS server_time');
        res.json({ tournaments: rows, server_time: now[0].server_time });
    } catch (error) {
        console.error('tournaments list:', error.message);
        res.status(500).json({ error: 'Error al listar clasificatorias' });
    }
});

// Entrega el premio AHORA al líder actual y marca finished (manual o interno del cron)
async function finalizarTorneo(t, { manual = false } = {}) {
    const [top] = await pool.query(
        `SELECT user_id, username, points FROM leaderboard_scores
         WHERE tournament_id = ? AND points > 0 ORDER BY points DESC, updated_at ASC LIMIT 1`,
        [t.id]
    );
    if (top[0]) {
        await pool.query('UPDATE wallets SET balance_ntx = balance_ntx + ? WHERE user_id = ?', [t.prize_ntx, top[0].user_id]);
        await pool.query(
            `UPDATE leaderboard_tournaments SET status = 'finished', awarded_user_id = ?, awarded_username = ?, awarded_points = ? WHERE id = ?`,
            [top[0].user_id, top[0].username, top[0].points, t.id]
        );
        await crearNotificacion(
            top[0].user_id,
            `🏆 ¡Ganaste la clasificatoria "${t.name}"!`,
            manual
                ? `El administrador cerró el torneo y terminaste 1º con ${Number(top[0].points)} puntos. Premio: ${Number(t.prize_ntx)} NTX-20 ya acreditado en tu billetera.`
                : `El tiempo terminó y quedaste 1º con ${Number(top[0].points)} puntos. Premio: ${Number(t.prize_ntx)} NTX-20 ya acreditado en tu billetera.`,
            'success'
        );
        return { awarded: top[0].username, points: Number(top[0].points) };
    }
    await pool.query(`UPDATE leaderboard_tournaments SET status = 'finished', awarded_points = 0 WHERE id = ?`, [t.id]);
    return { awarded: null };
}

router.post('/tournaments/admin/finish', verifyToken, requireSuperAdmin, async (req, res) => {
    try {
        await ensureTables();
        const { id } = req.body || {};
        const [rows] = await pool.query(`SELECT * FROM leaderboard_tournaments WHERE id = ? AND status = 'active'`, [id]);
        if (!rows[0]) return res.status(400).json({ error: 'Torneo no encontrado o ya finalizado' });
        const out = await finalizarTorneo(rows[0], { manual: true });
        res.json(out.awarded
            ? { message: `Premio de ${Number(rows[0].prize_ntx)} NTX-20 entregado a ${out.awarded} (${out.points} pts)` }
            : { message: 'Torneo finalizado — sin puntos suficientes, no hay ganador' });
    } catch (error) {
        console.error('tournaments finish:', error.message);
        res.status(500).json({ error: 'Error al finalizar' });
    }
});

router.post('/tournaments/admin/cancel', verifyToken, requireSuperAdmin, async (req, res) => {
    try {
        await ensureTables();
        const { id } = req.body || {};
        const [r] = await pool.query(`UPDATE leaderboard_tournaments SET status = 'cancelled' WHERE id = ? AND status = 'active'`, [id]);
        if (!r.affectedRows) return res.status(400).json({ error: 'Torneo no encontrado o ya finalizado' });
        res.json({ message: 'Clasificatoria cancelada — no se entregó premio ni se devolvieron puntos' });
    } catch (error) {
        console.error('tournaments cancel:', error.message);
        res.status(500).json({ error: 'Error al cancelar' });
    }
});

// ─────────────────────────────────────────────────────────────────
// 🔥 CRON (60s): cuando el tiempo se acaba → premio automático al 1º
// ─────────────────────────────────────────────────────────────────
async function cronFinalizarClasificatorias() {
    try {
        await ensureTables();
        const [expired] = await pool.query(`SELECT * FROM leaderboard_tournaments WHERE status = 'active' AND end_at <= NOW()`);
        for (const t of expired) {
            const out = await finalizarTorneo(t, { manual: false });
            console.log(`[clasificatoria] "${t.name}" finalizada — premio ${Number(t.prize_ntx)} NTX-20 → ${out.awarded || 'sin ganador'}`);
        }
    } catch (e) {
        console.error('[clasificatoria] cron:', e.message);
    }
}
setInterval(cronFinalizarClasificatorias, 60 * 1000);
setTimeout(cronFinalizarClasificatorias, 15 * 1000);

module.exports = router;
