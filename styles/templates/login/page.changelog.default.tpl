{block name="title" prepend}CHANGELOG{/block}
{block name="content"}
{* ============================================================
   ASTROIO — Changelog del LOGIN (index.php?page=changelog)
   Estilo: parecido al changelog del juego (game.php?page=changelog)
   pero manteniendo el estilo propio del login (panel oscuro con blur)
   y con el fondo del login (capas .login-background) visible detrás.
   NO toca la página del juego.
   ============================================================ *}

{literal}
<style>
/* ════════════════════════════════════════════════════════════════
   ASTROIO — CHANGELOG LOGIN v1.0
   Mismo lenguaje visual que el changelog del juego (glassmorphism +
   acento cyan #00e0ff), montado sobre el estilo oscuro del login.
   ════════════════════════════════════════════════════════════════ */

.astrochg_wrap {
    max-width: 1000px;
    margin: 40px auto 20px;
    padding: 0 15px;
    box-sizing: border-box;
    font-family: 'Segoe UI', Roboto, sans-serif;
}

.astrochg_panel {
    background: rgba(10, 15, 25, 0.82);
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    border: 1px solid rgba(0, 224, 255, 0.35);
    border-radius: 12px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.9);
    overflow: hidden;
}

/* ---------- Cabecera del panel (estilo del juego + login) ---------- */
.astrochg_header {
    background: linear-gradient(135deg, rgba(0, 68, 136, 0.85), rgba(0, 119, 204, 0.75));
    border-bottom: 1px solid rgba(0, 224, 255, 0.4);
    padding: 14px 20px;
    text-align: center;
    position: relative;
    overflow: hidden;
}

.astrochg_header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00e0ff, transparent);
}

.astrochg_header h2 {
    margin: 0;
    color: #ffffff;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.7), 0 0 20px rgba(0, 224, 255, 0.5);
}

.astrochg_sub {
    margin: 6px 0 0;
    color: rgba(255, 255, 255, 0.75);
    font-size: 12px;
    letter-spacing: 0.5px;
}

.astrochg_badge_version {
    display: inline-block;
    margin-top: 8px;
    color: #00e0ff;
    background: rgba(0, 0, 0, 0.45);
    border: 1px solid rgba(0, 224, 255, 0.45);
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 12px;
    font-weight: 700;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.5);
}

/* ---------- Cuerpo con el contenido del CHANGES.md ---------- */
.astrochg_body {
    padding: 20px 25px;
    color: #cbd5e1;
    font-size: 13px;
    line-height: 1.6;
}

/* H3 — Títulos de versión (igual que en el juego) */
.astrochg_body h3 {
    background: linear-gradient(135deg, rgba(0, 68, 136, 0.85), rgba(0, 119, 204, 0.75));
    color: #ffffff;
    padding: 12px 18px;
    border-radius: 10px;
    margin: 24px 0 14px 0;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 1px;
    border: 1px solid rgba(0, 224, 255, 0.4);
    border-left: 4px solid #00e0ff;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5), 0 0 18px rgba(0, 224, 255, 0.15);
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5);
}

/* Primera versión (la actual) — verde, igual que en el juego */
.astrochg_body h3:first-child {
    margin-top: 0;
    background: linear-gradient(135deg, rgba(0, 100, 40, 0.85), rgba(0, 150, 70, 0.75));
    border-left-color: #4aff88;
    border-color: rgba(74, 255, 136, 0.4);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5), 0 0 20px rgba(74, 255, 136, 0.25);
}

.astrochg_body h3 em {
    color: #ffeeaa;
    font-style: normal;
    font-weight: 800;
}

.astrochg_body h2,
.astrochg_body h4 {
    color: #00e0ff;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.4);
}

/* Párrafos */
.astrochg_body p {
    color: #cbd5e1;
    margin: 8px 0;
    font-size: 13px;
    line-height: 1.6;
}

.astrochg_body p strong {
    color: #00e0ff;
    font-weight: 700;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.4);
}

/* Listas */
.astrochg_body ul,
.astrochg_body ol {
    list-style: none;
    margin: 8px 0 16px 0;
    padding: 0;
}

.astrochg_body ul li,
.astrochg_body ol li {
    padding: 7px 12px 7px 26px;
    font-size: 12.5px;
    color: #cbd5e1;
    line-height: 1.55;
    position: relative;
    border-radius: 0 6px 6px 0;
    border-left: 2px solid rgba(0, 224, 255, 0.25);
    background: rgba(0, 0, 0, 0.2);
    transition: all 0.2s ease;
    margin: 4px 0;
}

.astrochg_body ul li:hover,
.astrochg_body ol li:hover {
    background: rgba(0, 224, 255, 0.06);
    border-left-color: #00e0ff;
    transform: translateX(3px);
}

.astrochg_body ul li::before {
    content: '\25B8';
    position: absolute;
    left: 10px;
    color: #00e0ff;
    font-weight: bold;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.6);
}

.astrochg_body ol li {
    counter-increment: astrochgnum;
}

.astrochg_body ol li::before {
    content: counter(astrochgnum);
    position: absolute;
    left: 10px;
    color: #00e0ff;
    font-weight: bold;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.6);
}

/* Sub-listas anidadas (•) */
.astrochg_body ul ul {
    margin: 6px 0 6px 20px;
}

.astrochg_body ul ul li {
    background: rgba(0, 0, 0, 0.15);
    border-left: 2px solid rgba(139, 92, 246, 0.3);
    color: #94a3b8;
    font-size: 12px;
    padding: 5px 12px 5px 22px;
}

.astrochg_body ul ul li::before {
    content: '\2022';
    color: #8b5cf6;
    font-size: 14px;
    line-height: 1.4;
    text-shadow: 0 0 6px rgba(139, 92, 246, 0.5);
}

.astrochg_body ul ul li:hover {
    background: rgba(139, 92, 246, 0.06);
    border-left-color: rgba(139, 92, 246, 0.6);
}

/* Negritas dentro de listas */
.astrochg_body ul li strong,
.astrochg_body ol li strong {
    color: #ffffff;
    font-weight: 700;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.3);
}

/* Código inline (backticks) */
.astrochg_body code {
    color: #00e0ff;
    background: rgba(0, 0, 0, 0.5);
    padding: 2px 7px;
    border-radius: 4px;
    font-family: 'Courier New', monospace;
    font-size: 11.5px;
    font-weight: 700;
    border: 1px solid rgba(0, 224, 255, 0.3);
}

/* Separadores --- */
.astrochg_body hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0, 224, 255, 0.4), transparent);
    margin: 28px 0;
}

/* Enlaces */
.astrochg_body a {
    color: #00e0ff;
    text-decoration: none;
    transition: all 0.25s ease;
}

.astrochg_body a:hover {
    color: #ffffff;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.8);
}

/* Imágenes y citas por si el markdown las trae */
.astrochg_body img {
    max-width: 100%;
    border-radius: 8px;
}

.astrochg_body blockquote {
    margin: 10px 0;
    padding: 8px 14px;
    border-left: 3px solid rgba(0, 224, 255, 0.5);
    background: rgba(0, 0, 0, 0.3);
    border-radius: 0 8px 8px 0;
    color: #94a3b8;
}

/* Scrollbar del cuerpo */
.astrochg_body::-webkit-scrollbar {
    width: 8px;
}
.astrochg_body::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.3);
    border-radius: 4px;
}
.astrochg_body::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #0066cc, #00ccff);
    border-radius: 4px;
}
.astrochg_body::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #00ccff, #00e0ff);
}

/* Responsive */
@media (max-width: 700px) {
    .astrochg_wrap {
        margin-top: 20px;
        padding: 0 10px;
    }
    .astrochg_header h2 {
        font-size: 18px;
    }
    .astrochg_body {
        padding: 14px 12px;
    }
    .astrochg_body h3 {
        font-size: 13px;
        padding: 10px 14px;
    }
    .astrochg_body ul li,
    .astrochg_body ol li {
        font-size: 11.5px;
    }
}
</style>
{/literal}

<div class="container astrochg_wrap">
    <div class="astrochg_panel">
        <div class="astrochg_header">
            <h2>CHANGELOG</h2>
            <p class="astrochg_sub">AstroIO &mdash; Historial de cambios y nuevas versiones</p>
            <span class="astrochg_badge_version">v{$gameVersion}</span>
        </div>
        <div class="astrochg_body">
            {$ChangelogList}
        </div>
    </div>
</div>

{/block}
