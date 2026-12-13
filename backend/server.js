// 🔥 BOOT (5-dic): .env relativo a ESTE archivo (pm2 puede arrancar desde
// cualquier cwd) y crashes SIEMPRE visibles en el error-log de pm2 — antes un
// reinicio en bucle podía quedar sin ninguna pista en los logs.
require('dotenv').config({ path: require('path').join(__dirname, '.env') });
process.env.TZ = 'America/Havana';

process.on('uncaughtException', (err) => {
  // 🔥 PRODUCCIÓN (5-dic tarde, bug reportado: "el backend se queda muerto y
  // no muestra ninguna mesa"): NO hacer process.exit — el estado de TODAS las
  // mesas vive en memoria y morir por un error puntual vacía el lobby y
  // tumba las partidas en curso. Registramos el error y el servidor SIGUE
  // vivo; los handlers de socket y los temporizadores del motor van blindados
  // con try/catch para que un fallo puntual no se propague.
  console.error('[royalbet-backend] Excepción no capturada (servidor sigue vivo):', err);
});
process.on('unhandledRejection', (reason) => {
  // Ídem: una promesa rechazada (fetch a la API, una query) no puede tumbar
  // el proceso ni perder las mesas — se registra y se sigue.
  console.error('[royalbet-backend] Promise rechazada:', reason);
});

const express = require('express');
const cors = require('cors');
const http = require('http');
const helmet = require('helmet');
const { Server } = require('socket.io');

const { PORT } = require('./config');
const { globalLimiter } = require('./middlewares/rateLimiter');

const app = express();
app.set('trust proxy', 1);

const pool = require('./db');

// ═══════════ 1. Cabeceras de seguridad ═══════════
app.use(helmet({
  contentSecurityPolicy: false,                          // frontend en otro origen
  crossOriginResourcePolicy: { policy: 'cross-origin' }, // sirve assets cross-origin
}));

// ═══════════ 2. CORS restringido ═══════════
const allowedOrigins = [
  'http://localhost:5173',   // Vite dev
  'http://localhost:3000',   // por si usas otro puerto
  'https://royalbet.duckdns.org' // dominio
];

const corsOptions = {
  origin: (origin, callback) => {
    // Sin origin = curl, Postman, apps nativas. Si no quieres permitir, cambia a `false`.
    if (!origin) return callback(null, true);
    if (allowedOrigins.includes(origin)) return callback(null, true);
    return callback(new Error('Origen no permitido por CORS'));
  },
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH'],
  allowedHeaders: ['Content-Type', 'Authorization'],
};
app.use(cors(corsOptions));

// ═══════════ 3. Body parser con límite (mitiga DoS) ═══════════
app.use(express.json({ limit: '100kb' }));
app.use(express.urlencoded({ extended: true, limit: '100kb' }));

// ═══════════ 4. Rate limiting global ═══════════
app.use(globalLimiter);

// ═══════════ 5. Rutas HTTP (mantengo tu mount actual) ═══════════
app.use('/api', require('./routes/auth'));
app.use('/api', require('./routes/user'));
app.use('/api', require('./routes/wallet'));
app.use('/api', require('./routes/admin'));
app.use('/api', require('./routes/clubs'));
app.use('/api', require('./routes/games'));
app.use('/api', require('./routes/shop'));
app.use('/api', require('./routes/minigames'));   // 🔥 RONDA 3: Pachinko + Crash del Corsario
app.use('/api', require('./routes/tournaments')); // 🔥 RONDA 16: torneos clasificatorios (premio NTX-20 automático al 1º)
app.use('/api', require('./routes/support'));     // 🔥 RONDA 17: soporte / bugs / sugerencias (idea de la rama tienda)
app.use('/uploads', require('express').static(require('path').join(__dirname, 'uploads'))); // 🔥 avatares

// ═══════════ 6. Servidor + Socket.IO con CORS cerrado ═══════════
const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: allowedOrigins,
    methods: ['GET', 'POST'],
    credentials: true,
  },
});

const { init } = require('./services/practice-table');
init(io);

// 🔥 MTT: inicializar el motor de torneos multimesa
const mtt = require('./services/mtt-tournaments');
mtt.init(io);

// 🔥 P0-4: al arrancar, reembolsar inscripciones de torneos que quedaron
// huérfanas por el reinicio (el estado de torneos vive en memoria).
mtt.recoverOrphanRegistrations().catch(err => console.error('[MTT] Recuperación inicial falló:', err));

require('./sockets/poker')(io);

// Limpieza de sesiones expiradas cada hora (UTC para alinear con la BD)
setInterval(async () => {
    try {
        const [result] = await pool.query('DELETE FROM active_sessions WHERE expires_at < UTC_TIMESTAMP()');
        if (result.affectedRows > 0) {
            console.log(`[sessions] Limpiadas ${result.affectedRows} sesiones expiradas`);
        }
    } catch (err) {
        console.error('[sessions] Error en limpieza:', err.message);
    }
}, 60 * 60 * 1000);

server.listen(PORT, () => console.log(`Servidor RoyalBET en http://localhost:${PORT}`));