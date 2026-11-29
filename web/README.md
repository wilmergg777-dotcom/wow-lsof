# web/ — Web del servidor MC4

Web del servidor privado de **Modern Combat 4: Zero Hour**, adaptada de la
plantilla de la página de información de servidor de Battlefield 4
(repositorio de CodeineX) a la estética y el contenido de MC4, en español.

Paleta del tema: carbón oscuro, verde oliva y ámbar, con la tipografía
Rajdhani (misma familia visual que la interfaz del juego).

## Estructura

- `mc4/` — frontend React (create-react-app). Pantalla "Información del
  servidor" estilo MC4: migas de pan, datos del servidor, botones
  UNIRSE/ESPECTAR/FAVORITO, estadísticas de jugadores y ping, ajustes,
  reglas y rotación de mapas de MC4.
- `backend/` — API Express + MongoDB que servirá los datos del servidor
  (sesiones) y, más adelante, registro de jugadores, ranking y panel de
  administración.

## Desarrollo en local

Frontend:

```
cd web/mc4
npm install
npm start          # http://localhost:3000
```

El frontend intenta leer los datos del backend; si no está disponible,
muestra datos de ejemplo para que la web siempre se vea completa.

Backend:

```
cd web/backend
cp .env.example .env   # y ajusta MONGO_URL
npm install
npm start              # http://localhost:5000
```

## Compilar para producción

```
cd web/mc4
npm run build
```

El backend sirve automáticamente la carpeta `mc4/build`.

## Próximos pasos

- Sección de noticias (con panel de administración).
- Registro de jugadores y ranking conectado al servidor.
- Descargas: APK parcheado y cliente de la red virtual.
- Enlazar la web con la configuración de `server/` en el VPS.

## Estado

Base adaptada a MC4 (primera versión funcional).
