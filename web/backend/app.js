require('dotenv').config();

const path = require('path');

const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');

// Cadena de conexión a MongoDB (defínela en el archivo .env)
const mongoURI = process.env.MONGO_URL;

const app = express();
const port = process.env.PORT || 5000;

if (mongoURI) {
  mongoose
    .connect(mongoURI)
    .then(() => console.log('MongoDB conectado'))
    .catch((err) => console.error('Error conectando a MongoDB:', err.message));
} else {
  console.warn('Sin MONGO_URL en .env: la API devuelve 503 hasta configurar la base de datos.');
}

app.use(cors());
app.use(express.json());

// Esquema de la sesión (partida/servidor que se muestra en la web)
const sessionSchema = new mongoose.Schema({
  sessionId: { type: String, required: true },
  numPlayers: { type: Number, required: true },
  maxPlayers: { type: Number, default: 12 },
  ping: { type: Number, required: true },
  tickrate: { type: Number, required: true },
  settingsLabel: { type: Array, required: true },
  advancedLabel: { type: Array, required: true },
  rulesLabel: { type: Array, required: true },
});

const Session = mongoose.model('Session', sessionSchema);

// Comprobación de estado del backend
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', servicio: 'web-mc4', mongo: Boolean(mongoURI) });
});

// Crear una sesión
app.post('/api/sessions', async (req, res) => {
  const { sessionId, numPlayers, maxPlayers, ping, tickrate, settingsLabel, advancedLabel, rulesLabel } = req.body;
  try {
    const nueva = new Session({ sessionId, numPlayers, maxPlayers, ping, tickrate, settingsLabel, advancedLabel, rulesLabel });
    await nueva.save();
    res.json({ message: 'Sesión creada correctamente' });
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Error creando la sesión' });
  }
});

// Obtener una sesión por su identificador (p. ej. /api/sessions/demo)
app.get('/api/sessions/:sessionId', async (req, res) => {
  if (!mongoURI) {
    return res.status(503).json({ message: 'Base de datos no configurada' });
  }
  try {
    const session = await Session.findOne({ sessionId: req.params.sessionId });
    if (!session) {
      return res.status(404).json({ message: 'Sesión no encontrada' });
    }
    res.json(session);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Error obteniendo la sesión' });
  }
});

// Sirve la build del frontend (mc4/) cuando exista
const buildPath = path.join(__dirname, '..', 'mc4', 'build');
app.use(express.static(buildPath));

app.listen(port, () => console.log(`Servidor web MC4 escuchando en el puerto ${port}`));
