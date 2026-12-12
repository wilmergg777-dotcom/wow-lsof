{block name="title" prepend}{$LNG.lm_faq}{/block}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>


{* ══════════════════════════════════════════════════════════════
   ASTROIO FAQ (default) v4.0 — Estilo Xnova (glassmorphism)
   Acento del módulo: Cyan (#00e0ff)
   v4.0 (v7.46) — VISTA MODERNA + MOVIL:
     - ACORDEON en una sola pagina: cada pregunta se abre/cierra
       en el sitio (antes cada pregunta navegaba a otra pagina).
     - BUSCADOR que filtra preguntas mientras escribís.
     - Responsive real de telefono: objetivos tactiles de 44px,
       imgs/tablas del contenido acotadas al ancho, sin overflow.
     - CRITICO: {foreach $LNG.questions} + {if is_numeric($questionID)}
       intactos (el body va inline: FAQ.php ya carga todo en show()).
     - Los enlaces viejos mode=single siguen funcionando para
       enlaces guardados (page.questions.single.tpl).
   v4.1 (v7.48) — CONTENCION TOTAL de las respuestas: FAQ.php trae
     HTML viejo con estilos inline fijos (divs/tablas/imagenes con
     width en px) que se escapaban de los recuadros en PC y
     ensanchaban la pagina en el celular. Ahora la tarjeta de la
     respuesta hace scroll ella misma y nada puede salirse.
   v4.2 (v7.52) — MAS COMPACTO en telefono chico (el propietario pide
     "menos ancho, mas corto"): media query <= 480px con paddings
     reducidos, acordeon mas bajo y titulos que envuelven sin
     ensanchar nunca la tarjeta (.astrofaq_qt con overflow-wrap).
   ══════════════════════════════════════════════════════════════ *}

<style>
/* ====== Variables globales ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
    --bg-card-solid: rgba(15, 23, 42, 0.85);
    --bg-inner:      rgba(0, 0, 0, 0.35);
    --border-color:  #1e293b;
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --text-title:    #ffffff;
    --accent-blue:   #3b82f6;
    --accent-cyan:   #00e0ff;
    --accent-purple: #8b5cf6;
    --accent-gold:   #fbbf24;
    --accent-green:  #4aff88;
    --accent-red:    #ef4444;
}

/* ====== Override content_page (admin) ====== */
.content_page {
    color: var(--text-main);
    max-width: 900px;
    margin: 0 auto;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Título principal ====== */
.content_page > .title {
    background: linear-gradient(135deg, rgba(0, 68, 136, 0.85), rgba(0, 119, 204, 0.85)) !important;
    backdrop-filter: blur(6px) !important;
    -webkit-backdrop-filter: blur(6px) !important;
    border: 1px solid var(--border-color) !important;
    border-bottom: 1px solid var(--accent-cyan) !important;
    border-radius: 12px 12px 0 0 !important;
    color: #ffffff !important;
    padding: 12px 16px !important;
    font-weight: 700 !important;
    font-size: clamp(13px, 3.4vw, 16px) !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.4), 0 0 10px rgba(0, 224, 255, 0.4) !important;
}

/* ====== v4.0 Buscador ====== */
.astrofaq_tools { margin: 12px 0 4px; }
.astrofaq_search {
    width: 100%;
    box-sizing: border-box;
    background: var(--bg-card-solid);
    border: 1px solid rgba(0, 204, 255, 0.3);
    border-radius: 10px;
    color: var(--text-main);
    padding: 12px 14px;
    font-size: 14px;
    font-family: inherit;
    outline: none;
    -webkit-appearance: none;
    appearance: none;
    min-height: 44px;
}
.astrofaq_search:focus { border-color: var(--accent-cyan); box-shadow: 0 0 0 2px rgba(0, 224, 255, 0.15); }
.astrofaq_search::placeholder { color: var(--text-muted); }

/* ====== Categorías (tarjetas) ====== */
.astrofaq_cat {
    background: var(--bg-card) !important;
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 14px;
    margin: 12px 0;
}
.astrofaq_cat-h {
    color: var(--accent-cyan) !important;
    font-weight: 700 !important;
    font-size: clamp(13px, 3.4vw, 15px) !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    margin: 0 0 10px 0 !important;
    padding-bottom: 6px !important;
    border-bottom: 1px solid rgba(0, 204, 255, 0.25) !important;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.4) !important;
}

/* ====== Items acordeón ====== */
.astrofaq_item {
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    margin-bottom: 8px;
    overflow: hidden;
    transition: border-color 0.2s ease;
}
.astrofaq_item.open { border-color: rgba(0, 204, 255, 0.5); }
.astrofaq_q {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    width: 100%;
    box-sizing: border-box;
    /* v7.50: !important para ganar al CSS global (ingame.css activa
       button { min-height: 40px !important } en <= 768px) */
    min-height: 44px !important;
    padding: 10px 14px;
    background: transparent;
    border: 0;
    color: var(--text-main);
    cursor: pointer;
    font-family: inherit;
    font-weight: 600;
    font-size: clamp(13px, 3.6vw, 14px);
    text-align: left;
    line-height: 1.35;
    -webkit-tap-highlight-color: transparent;
}
.astrofaq_q:focus-visible { outline: 2px solid rgba(0, 224, 255, 0.6); outline-offset: -2px; }
/* v7.52: el titulo de la pregunta NUNCA empuja el ancho de la pagina:
   sin min-width el flex puede ensanchar la tarjeta con textos largos */
.astrofaq_q { min-width: 0; }
.astrofaq_qt { min-width: 0; overflow-wrap: anywhere; word-break: break-word; }
.astrofaq_chev {
    flex: 0 0 auto;
    width: 16px;
    height: 16px;
    color: var(--accent-cyan);
    transition: transform 0.25s ease;
}
.astrofaq_item.open .astrofaq_chev { transform: rotate(180deg); }

/* ====== Cuerpo de la respuesta ====== */
.astrofaq_a { display: none; padding: 4px 14px 14px; }
.astrofaq_item.open .astrofaq_a { display: block; }
.astrofaq_a-in {
    background: var(--bg-inner);
    border: 1px solid rgba(0, 204, 255, 0.12);
    border-radius: 8px;
    padding: 12px;
    color: var(--text-main);
    font-size: clamp(13px, 3.6vw, 14px);
    line-height: 1.65;
    overflow-wrap: anywhere;
}
/* contenido de las respuestas (FAQ.php trae HTML: p, h3, ul, tablas, imgs) */
.astrofaq_a-in h3 {
    color: var(--accent-gold);
    font-size: clamp(13px, 3.4vw, 14px);
    margin: 14px 0 6px;
}
.astrofaq_a-in h3:first-child { margin-top: 0; }
.astrofaq_a-in p { margin: 8px 0; }
.astrofaq_a-in ul, .astrofaq_a-in ol { margin: 8px 0; padding-left: 20px; }
.astrofaq_a-in li { margin: 4px 0; }
.astrofaq_a-in a { color: var(--accent-cyan); text-decoration: none; border-bottom: 1px dashed rgba(0, 224, 255, 0.4); }
.astrofaq_a-in img { max-width: 100%; height: auto; }
.astrofaq_a-in table {
    width: auto;
    min-width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}
.astrofaq_a-in table td, .astrofaq_a-in table th { border: 1px solid var(--border-color); padding: 6px 8px; }
.astrofaq_a-in pre { white-space: pre-wrap; overflow-x: auto; }
.astrofaq_a-in b, .astrofaq_a-in strong { color: #fff; }

/* ====== v4.1 (v7.48) — contencion total del body de las respuestas ======
   El contenido viene de FAQ.php y puede traer estilos inline viejos
   (width en px en divs/tablas/imagenes): nada puede escaparse del
   recuadro; lo ancho hace scroll DENTRO de la tarjeta de la respuesta. */
.astrofaq_a-in { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.astrofaq_a-in img, .astrofaq_a-in iframe, .astrofaq_a-in video,
.astrofaq_a-in embed, .astrofaq_a-in object {
    max-width: 100% !important;
    height: auto !important;
}
.astrofaq_a-in [style*="width"] { max-width: 100% !important; box-sizing: border-box; }
.astrofaq_a-in table[width] { width: auto !important; }
.astrofaq_a-in code { white-space: pre-wrap; overflow-wrap: anywhere; }
.astrofaq_cat { overflow: hidden; }

/* ====== Responsive ====== */
@media (max-width: 720px) {
    .content_page { padding: 10px; }
    .astrofaq_cat { padding: 10px; margin: 10px 0; }
    .astrofaq_q { padding: 10px 12px; }
    .astrofaq_a { padding: 2px 10px 12px; }
    .astrofaq_a-in { padding: 10px; }
    .astrofaq_a-in table { font-size: 12.5px; }
}
/* ====== v7.52 — mas COMPACTO en telefono chico (peticion del propietario:
   "demasiado ancho, debe ser mas corto"): menos aire a los lados, chips y
   acordeon mas bajos, titulos que envuelven sin ensanchar la tarjeta ====== */
@media (max-width: 480px) {
    .content_page { padding: 8px 8px 12px; max-width: 100%; }
    .astrofaq_tools { margin: 10px 0 2px; }
    .astrofaq_search { padding: 10px 12px; font-size: 13.5px; }
    .astrofaq_cat { padding: 9px; margin: 9px 0; border-radius: 11px; }
    .astrofaq_cat-h { margin: 0 0 8px 0 !important; padding-bottom: 5px !important; }
    .astrofaq_item { margin-bottom: 7px; border-radius: 9px; }
    /* v7.52: !important porque ingame.css activa en <= 768px
       button { padding: 10px 14px !important; font-size: 13px !important }
       y pisaba la compactacion (mismo caso que el min-height de v7.50) */
    .astrofaq_q { min-height: 44px !important; padding: 9px 11px !important; gap: 8px; font-size: 13px !important; }
    .astrofaq_chev { width: 14px; height: 14px; }
    .astrofaq_a { padding: 2px 9px 10px; }
    .astrofaq_a-in { padding: 9px; font-size: 13px; border-radius: 7px; }
    .astrofaq_a-in ul, .astrofaq_a-in ol { padding-left: 17px; }
    .astrofaq_a-in table { font-size: 12px; }
    .astrofaq_a-in table td, .astrofaq_a-in table th { padding: 5px 6px; }
}
</style>

<div class="content_page">
        <div class="title">
                {$LNG.faq_overview}
        </div>

        {* v4.0 — buscador (filtra preguntas mientras escribís) *}
        <div class="astrofaq_tools">
                <input class="astrofaq_search" id="astrofaqSearch" type="search" autocomplete="off" placeholder="Buscar en las preguntas frecuentes...">
        </div>

        {foreach $LNG.questions as $categoryID => $categoryRow}
        <div class="astrofaq_cat" data-cat="{$categoryID}">
                <h2 class="astrofaq_cat-h">{$categoryRow.category}</h2>
                <div class="astrofaq_list">
                {foreach $categoryRow as $questionID => $questionRow}
                {if is_numeric($questionID)}
                        <div class="astrofaq_item">
                                <button class="astrofaq_q" type="button">
                                        <span class="astrofaq_qt">{$questionRow.title}</span>
                                        <svg class="astrofaq_chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>
                                </button>
                                <div class="astrofaq_a"><div class="astrofaq_a-in">{$questionRow.body}</div></div>
                        </div>
                {/if}
                {/foreach}
                </div>
        </div>
        {/foreach}
</div>
</div>

<script>
(function () {
        /* v4.0 — acordeon + buscador (sin dependencias, delegacion de eventos) */
        document.addEventListener('click', function (e) {
                var q = e.target.closest ? e.target.closest('.astrofaq_q') : null;
                if (!q) return;
                e.preventDefault();
                var item = q.parentNode;
                item.classList.toggle('open');
        });

        /* buscador: filtra por titulo y por contenido; abre los que matchean */
        var input = document.getElementById('astrofaqSearch');
        if (input) {
                input.addEventListener('input', function () {
                        var t = input.value.trim().toLowerCase();
                        document.querySelectorAll('.astrofaq_cat').forEach(function (cat) {
                                var visibles = 0;
                                cat.querySelectorAll('.astrofaq_item').forEach(function (item) {
                                        var txt = (item.textContent || '').toLowerCase();
                                        var ok = t === '' || txt.indexOf(t) !== -1;
                                        item.style.display = ok ? '' : 'none';
                                        if (ok) visibles++;
                                        if (t.length >= 2) item.classList.toggle('open', ok);
                                });
                                cat.style.display = visibles > 0 ? '' : 'none';
                        });
                });
        }
})();
</script>

{/block}