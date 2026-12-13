const express = require('express');
const router = express.Router();
const pool = require('../db');
const { verifyToken, requireAdmin } = require('../middlewares/auth');
const { crearNotificacion } = require('../utils/notifications');

// ═══════════════════════════════════════════════════════════════════
// 🎧 RONDA 17 (13-dic): SISTEMA DE SOPORTE (copiado de la idea de la
// rama `tienda` del usuario: soporte.php / soporte-nuevo.php / admin)
// - 3 tipos: soporte (dudas), bug (fallos), sugerencia (ideas)
// - Límite de tickets ABIERTOS por tipo: soporte 5, bug 10, sugerencia 5
//   (se aplica en el SERVIDOR; cerrar/liberar un ticket libera el cupo)
// - Estados: abierto → revision → resuelto → cerrado (+ prioridad)
// - Conversación por ticket: usuario ↔ equipo (respuestas destacadas)
// - Si el usuario responde en uno resuelto/cerrado → se REABRE
// - Notificaciones al buzón en ambas direcciones
// ═══════════════════════════════════════════════════════════════════

let tablesReady = null;
async function ensureTables() {
    if (!tablesReady) {
        tablesReady = (async () => {
            await pool.query(`CREATE TABLE IF NOT EXISTS support_tickets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                username VARCHAR(60) NOT NULL,
                tipo ENUM('soporte','bug','sugerencia') DEFAULT 'soporte',
                asunto VARCHAR(120) NOT NULL,
                estado ENUM('abierto','revision','resuelto','cerrado') DEFAULT 'abierto',
                prioridad ENUM('baja','normal','alta') DEFAULT 'normal',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_support_user (user_id, tipo),
                INDEX idx_support_estado (estado)
            )`);
            await pool.query(`CREATE TABLE IF NOT EXISTS support_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ticket_id INT NOT NULL,
                user_id INT NOT NULL,
                es_equipo TINYINT(1) DEFAULT 0,
                mensaje TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_support_msg (ticket_id)
            )`);
        })().catch(e => { tablesReady = null; throw e; });
    }
    return tablesReady;
}
ensureTables().catch(e => console.error('support ensureTables:', e.message));

const TIPOS = {
    soporte:    { label: 'Soporte',     plural: 'tickets de soporte', max: 5 },
    bug:        { label: 'Bug',         plural: 'reportes de bug',    max: 10 },
    sugerencia: { label: 'Sugerencia',  plural: 'sugerencias',        max: 5 },
};
const isOpen = "estado IN ('abierto','revision')";

// ───────────────────────── USUARIO ─────────────────────────
router.get('/support/tickets', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const tipo = TIPOS[req.query.tipo] ? req.query.tipo : 'soporte';
        const [rows] = await pool.query(
            `SELECT id, tipo, asunto, estado, prioridad, created_at, updated_at
             FROM support_tickets WHERE user_id = ? AND tipo = ? ORDER BY updated_at DESC LIMIT 50`,
            [req.user.id, tipo]
        );
        const [counts] = await pool.query(
            `SELECT tipo, COUNT(*) AS abiertos FROM support_tickets
             WHERE user_id = ? AND ${isOpen} GROUP BY tipo`,
            [req.user.id]
        );
        const abiertos = { soporte: 0, bug: 0, sugerencia: 0 };
        counts.forEach(c => { abiertos[c.tipo] = c.abiertos; });
        res.json({ tickets: rows, abiertos, max: TIPOS[tipo].max });
    } catch (error) {
        console.error('support list:', error.message);
        res.status(500).json({ error: 'Error al cargar tus tickets' });
    }
});

router.post('/support/tickets', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const { tipo, asunto, mensaje } = req.body || {};
        const t = TIPOS[tipo] ? tipo : null;
        if (!t) return res.status(400).json({ error: 'Elige un tipo válido: soporte, bug o sugerencia' });
        const asuntoTrim = String(asunto || '').trim();
        const msgTrim = String(mensaje || '').trim();
        if (!asuntoTrim) return res.status(400).json({ error: 'El asunto es obligatorio' });
        if (asuntoTrim.length > 120) return res.status(400).json({ error: 'El asunto admite máximo 120 caracteres' });
        if (!msgTrim) return res.status(400).json({ error: 'La descripción es obligatoria' });
        if (msgTrim.length > 5000) return res.status(400).json({ error: 'La descripción admite máximo 5000 caracteres' });

        const [counts] = await pool.query(
            `SELECT COUNT(*) AS n FROM support_tickets WHERE user_id = ? AND tipo = ? AND ${isOpen}`,
            [req.user.id, t]
        );
        if (counts[0].n >= TIPOS[t].max) {
            return res.status(400).json({ error: `Llegaste al máximo de ${TIPOS[t].max} ${TIPOS[t].plural} abiertos. Cierra uno antes de abrir otro.` });
        }
        const [r] = await pool.query(
            `INSERT INTO support_tickets (user_id, username, tipo, asunto) VALUES (?, ?, ?, ?)`,
            [req.user.id, req.user.username || 'Jugador', t, asuntoTrim]
        );
        await pool.query(
            `INSERT INTO support_messages (ticket_id, user_id, es_equipo, mensaje) VALUES (?, ?, 0, ?)`,
            [r.insertId, req.user.id, msgTrim]
        );
        res.json({ message: `${TIPOS[t].label} #${r.insertId} creado — el equipo te responderá al buzón`, id: r.insertId });
    } catch (error) {
        console.error('support create:', error.message);
        res.status(500).json({ error: 'Error al crear el ticket' });
    }
});

router.get('/support/tickets/:id', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const [rows] = await pool.query('SELECT * FROM support_tickets WHERE id = ?', [req.params.id]);
        const t = rows[0];
        if (!t) return res.status(404).json({ error: 'Ticket no encontrado' });
        const isAdmin = ['admin', 'superadmin'].includes(req.user.rol);
        if (t.user_id !== req.user.id && !isAdmin) return res.status(403).json({ error: 'No es tu ticket' });
        const [msgs] = await pool.query(
            'SELECT id, es_equipo, mensaje, created_at FROM support_messages WHERE ticket_id = ? ORDER BY id ASC',
            [t.id]
        );
        res.json({ ticket: t, messages: msgs });
    } catch (error) {
        console.error('support detail:', error.message);
        res.status(500).json({ error: 'Error al cargar el ticket' });
    }
});

// Responder como usuario (si estaba resuelto/cerrado → se reabre)
router.post('/support/tickets/:id/reply', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const msgTrim = String(req.body?.mensaje || '').trim();
        if (!msgTrim) return res.status(400).json({ error: 'Escribe tu respuesta' });
        if (msgTrim.length > 5000) return res.status(400).json({ error: 'Máximo 5000 caracteres' });
        const [rows] = await pool.query('SELECT * FROM support_tickets WHERE id = ?', [req.params.id]);
        const t = rows[0];
        if (!t) return res.status(404).json({ error: 'Ticket no encontrado' });
        if (t.user_id !== req.user.id) return res.status(403).json({ error: 'No es tu ticket' });
        if (t.estado === 'cerrado' && msgTrim.toLowerCase() !== 'reabrir') {
            return res.status(400).json({ error: 'El ticket está cerrado — usa el botón Reabrir para volver a abrirlo' });
        }
        await pool.query(
            `INSERT INTO support_messages (ticket_id, user_id, es_equipo, mensaje) VALUES (?, ?, 0, ?)`,
            [t.id, req.user.id, msgTrim]
        );
        if (['resuelto', 'cerrado'].includes(t.estado)) {
            await pool.query(`UPDATE support_tickets SET estado = 'abierto' WHERE id = ?`, [t.id]);
        }
        res.json({ message: 'Respuesta enviada' });
    } catch (error) {
        console.error('support reply:', error.message);
        res.status(500).json({ error: 'Error al enviar la respuesta' });
    }
});

// El usuario cierra o reabre su ticket (cerrar libera cupo)
router.post('/support/tickets/:id/close', verifyToken, async (req, res) => {
    try {
        await ensureTables();
        const cerrar = req.body?.cerrar !== false;
        const estado = cerrar ? 'cerrado' : 'abierto';
        const [r] = await pool.query(
            `UPDATE support_tickets SET estado = ? WHERE id = ? AND user_id = ?`,
            [estado, req.params.id, req.user.id]
        );
        if (!r.affectedRows) return res.status(404).json({ error: 'Ticket no encontrado' });
        res.json({ message: cerrar ? 'Ticket cerrado — gracias por avisarnos' : 'Ticket reabierto' });
    } catch (error) {
        console.error('support close:', error.message);
        res.status(500).json({ error: 'Error al actualizar el ticket' });
    }
});

// ───────────────────────── ADMIN ─────────────────────────
router.get('/support/admin/list', verifyToken, requireAdmin, async (req, res) => {
    try {
        await ensureTables();
        const { tipo, soloAbiertos, q } = req.query;
        let where = '1=1';
        const params = [];
        if (tipo && TIPOS[tipo]) { where += ' AND tipo = ?'; params.push(tipo); }
        if (soloAbiertos === '1') where += ` AND ${isOpen}`;
        if (q && String(q).trim()) {
            where += ' AND (asunto LIKE ? OR username LIKE ?)';
            const like = `%${String(q).trim()}%`;
            params.push(like, like);
        }
        const [rows] = await pool.query(
            `SELECT t.*, (SELECT COUNT(*) FROM support_messages m WHERE m.ticket_id = t.id) AS mensajes
             FROM support_tickets t WHERE ${where} ORDER BY FIELD(t.estado,'abierto','revision','resuelto','cerrado'), t.updated_at DESC LIMIT 100`,
            params
        );
        const [resumen2] = await pool.query(
            `SELECT tipo,
                    SUM(CASE WHEN estado IN ('abierto','revision') THEN 1 ELSE 0 END) AS abiertos,
                    COUNT(*) AS total
             FROM support_tickets GROUP BY tipo`
        );
        const pendientes = rows.filter(r => ['abierto', 'revision'].includes(r.estado)).length;
        res.json({ tickets: rows, resumen: resumen2, pendientes });
    } catch (error) {
        console.error('support admin list:', error.message);
        res.status(500).json({ error: 'Error al listar los tickets' });
    }
});

// Responder como EQUIPO + notificación al usuario
router.post('/support/admin/tickets/:id/reply', verifyToken, requireAdmin, async (req, res) => {
    try {
        await ensureTables();
        const msgTrim = String(req.body?.mensaje || '').trim();
        if (!msgTrim) return res.status(400).json({ error: 'Escribe la respuesta del equipo' });
        if (msgTrim.length > 5000) return res.status(400).json({ error: 'Máximo 5000 caracteres' });
        const [rows] = await pool.query('SELECT * FROM support_tickets WHERE id = ?', [req.params.id]);
        const t = rows[0];
        if (!t) return res.status(404).json({ error: 'Ticket no encontrado' });
        await pool.query(
            `INSERT INTO support_messages (ticket_id, user_id, es_equipo, mensaje) VALUES (?, ?, 1, ?)`,
            [t.id, req.user.id, msgTrim]
        );
        await crearNotificacion(
            t.user_id,
            `🎧 El equipo respondió tu ${TIPOS[t.tipo].label.toLowerCase()} #${t.id}`,
            `Asunto: "${t.asunto}".\n${msgTrim.slice(0, 900)}`,
            'info',
            { ticketId: t.id }
        );
        res.json({ message: 'Respuesta enviada — el usuario recibió una notificación en su buzón' });
    } catch (error) {
        console.error('support admin reply:', error.message);
        res.status(500).json({ error: 'Error al enviar la respuesta' });
    }
});

// Cambiar estado / prioridad + notificación al usuario
router.post('/support/admin/tickets/:id/status', verifyToken, requireAdmin, async (req, res) => {
    try {
        await ensureTables();
        const { estado, prioridad } = req.body || {};
        const estados = ['abierto', 'revision', 'resuelto', 'cerrado'];
        const prioridades = ['baja', 'normal', 'alta'];
        const [rows] = await pool.query('SELECT * FROM support_tickets WHERE id = ?', [req.params.id]);
        const t = rows[0];
        if (!t) return res.status(404).json({ error: 'Ticket no encontrado' });
        const newEstado = estados.includes(estado) ? estado : t.estado;
        const newPrioridad = prioridades.includes(prioridad) ? prioridad : t.prioridad;
        await pool.query('UPDATE support_tickets SET estado = ?, prioridad = ? WHERE id = ?', [newEstado, newPrioridad, t.id]);
        if (newEstado !== t.estado) {
            const etiqueta = { abierto: 'reabierto', revision: 'en revisión', resuelto: 'resuelto', cerrado: 'cerrado' }[newEstado];
            await crearNotificacion(
                t.user_id,
                `🎧 Tu ${TIPOS[t.tipo].label.toLowerCase()} #${t.id} fue ${etiqueta}`,
                `Asunto: "${t.asunto}". Estado actual: ${etiqueta}.`,
                newEstado === 'resuelto' ? 'success' : 'info',
                { ticketId: t.id }
            );
        }
        res.json({ message: `Ticket actualizado (${newEstado}, prioridad ${newPrioridad})` });
    } catch (error) {
        console.error('support admin status:', error.message);
        res.status(500).json({ error: 'Error al actualizar el ticket' });
    }
});

// Eliminar ticket (con sus mensajes)
router.delete('/support/admin/tickets/:id', verifyToken, requireAdmin, async (req, res) => {
    try {
        await ensureTables();
        const [r] = await pool.query('DELETE FROM support_tickets WHERE id = ?', [req.params.id]);
        if (!r.affectedRows) return res.status(404).json({ error: 'Ticket no encontrado' });
        await pool.query('DELETE FROM support_messages WHERE ticket_id = ?', [req.params.id]);
        res.json({ message: 'Ticket eliminado' });
    } catch (error) {
        console.error('support admin delete:', error.message);
        res.status(500).json({ error: 'Error al eliminar el ticket' });
    }
});

module.exports = router;
