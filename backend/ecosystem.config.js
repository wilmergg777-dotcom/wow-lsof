// 🔥 (5-dic): cwd fijo al directorio de ESTE archivo — así pm2 arranca bien
// aunque lo invoques desde otra carpeta (los .env se cargan igualmente con
// ruta absoluta desde server.js / pokerServer.js).
// Guardas anti-bucle: si un proceso muere repetidamente, pm2 lo detiene
// (errores visibles en los logs) en vez de reiniciarlo infinitamente.
module.exports = {
  apps: [
    {
      name: "royalbet-backend",
      cwd: __dirname,
      script: "./server.js",
      max_restarts: 10,
      min_uptime: "10s",
      restart_delay: 4000,
      env: { NODE_ENV: "production" }
    },
    {
      name: "royalbet-poker",
      cwd: __dirname,
      script: "./pokerServer.js",
      max_restarts: 10,
      min_uptime: "10s",
      restart_delay: 4000,
      env: { NODE_ENV: "production" }
    }
  ]
};
