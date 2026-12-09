{block name="title" prepend}{$LNG.lm_technology}{/block}
{block name="content"}

{* ============================================================
   ASTROIO TECHTREE v6.2 — Estilo "requirements" (foto):
   pestañas Edificios / Investigación / Flota / Defensa,
   categorías (Recursos, Almacenamiento, Instalaciones...),
   filas CERRADAS por defecto; el usuario da click y ve los
   requisitos con X/OK y niveles (Nivel 0/1, Nivel 5/5...).
   El activo se marca y la derecha muestra X Bloqueado /
   OK Desbloqueado / Sin requisitos.
   Recursos incluye Mina de Norio y Mina de Germanio;
   Almacenamiento incluye Almacén de Norio y de Germanio.
   FIX v3.7 conservado: Dialog.info() para las estadísticas.
   ============================================================ *}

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

/* ====== Wrapper ====== */
.astrotech_wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Panel principal (ancho completo, como en la foto) ====== */
.astrotech_panel {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 16px 18px;
    color: var(--text-main);
    margin: 0 auto;
}

/* ═══════════ v6.2 — FILAS estilo requirements ═══════════ */
.astrotech_tabblock { display: none; }
.astrotech_tabblock.active { display: block; }

.astrotech_sec_name {
    color: #58b6ff;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: .2px;
    margin: 16px 2px 8px;
}
.astrotech_tabblock > .astrotech_sec_name:first-child { margin-top: 2px; }

.astrotech_row {
    background: rgba(16, 26, 48, 0.85);
    border: 1px solid #1e2a44;
    border-radius: 10px;
    margin-bottom: 7px;
    overflow: hidden;
    transition: border-color .15s ease;
}
.astrotech_row:hover { border-color: rgba(0, 240, 255, .35); }

.astrotech_row_head {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 11px 14px;
    cursor: pointer;
    user-select: none;
}
.astrotech_chev {
    flex: 0 0 auto;
    color: #7ee9ff;
    font-size: 11px;
    transition: transform .18s ease;
}
.astrotech_row.open .astrotech_chev { transform: rotate(90deg); }

.astrotech_row_name {
    color: #e6f0ff;
    font-weight: 700;
    font-size: 12.5px;
    text-decoration: none;
}
.astrotech_row_name:hover { color: #7ee9ff; text-decoration: none; }

.astrotech_row_status {
    margin-left: auto;
    font-weight: 700;
    font-size: 11.5px;
    white-space: nowrap;
}
.astrotech_row_status.st_locked { color: #ff5c7a; }
.astrotech_row_status.st_ok    { color: #4aff88; }
.astrotech_row_status.st_free  { color: #8fa3c8; font-weight: 600; }

/* Requisitos: ocultos por defecto (cerrado por defecto) */
.astrotech_reqs { display: none; }
.astrotech_row.open .astrotech_reqs { display: block; }

.astrotech_req {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px 8px 44px;
    font-size: 12px;
    font-weight: 600;
    background: rgba(0, 0, 0, 0.22);
    border-top: 1px solid rgba(30, 42, 68, 0.65);
}
.astrotech_req .astrotech_req_mark { flex: 0 0 auto; font-weight: 900; }
.astrotech_req.req_met    { color: #66ff99; }
.astrotech_req.req_met .astrotech_req_mark { color: #66ff99; }
.astrotech_req.req_locked { color: #ff4488; }
.astrotech_req.req_locked .astrotech_req_mark { color: #ff4488; }

/* ====== Responsive ====== */
@media (max-width: 720px) {
    .astrotech_wrap { padding: 10px; }
    .astrotech_panel { padding: 12px; }
    .astrotech_row_head { padding: 9px 10px; }
    .astrotech_req { padding-left: 34px; }
}

/* ============================================================
   ASTROIO v3.7 — ESTILO MODAL NATIVO (AJAX) — conservado
   ============================================================ */
.ui-dialog {
    background: rgba(15, 23, 42, 0.95) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(139, 92, 246, 0.6) !important;
    border-radius: 12px !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.8) !important;
    padding: 0 !important;
    overflow: hidden;
}
.ui-dialog-titlebar {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.9)) !important;
    border-bottom: 1px solid rgba(139, 92, 246, 0.4) !important;
    border-radius: 12px 12px 0 0 !important;
    color: #cc88ff !important;
    font-weight: 700;
    padding: 10px 15px !important;
}
.ui-dialog-titlebar-close {
    background: transparent !important;
    border: none !important;
    color: #94a3b8 !important;
}
.ui-dialog-titlebar-close:hover {
    color: #ef4444 !important;
}
.ui-dialog-content {
    background: transparent !important;
    color: #cbd5e1 !important;
    padding: 15px !important;
    font-size: 13px;
    line-height: 1.6;
}

/* ====== Fix para las Tablas que inyecta AJAX dentro del Modal ====== */
.ui-dialog-content table {
    width: 100% !important;
    border-collapse: collapse !important;
    background: transparent !important;
    margin-top: 5px;
}
.ui-dialog-content th,
.ui-dialog-content td {
    border: 1px solid rgba(139, 92, 246, 0.25) !important;
    padding: 6px 10px !important;
    color: #cbd5e1 !important;
    background: rgba(0, 0, 0, 0.2) !important;
    font-size: 12px;
}
.ui-dialog-content th {
    color: #cc88ff !important;
    background: rgba(15, 23, 42, 0.8) !important;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 11px;
}
.ui-dialog-content img {
    border-radius: 6px;
    border: 1px solid rgba(139, 92, 246, 0.4);
    max-width: 100%;
    height: auto;
}
.ui-dialog-content p, 
.ui-dialog-content span {
    color: #cbd5e1 !important;
}
/* ============================================================ */
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación del Árbol de Tecnologías (estilo Cartas de Héroe) ═══ */
.astrotech_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.aui_title{color:#ffd166; font-weight:800}
.aui_chip{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px}
.aui_tab{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px; font-weight:700; transition:.2s}
.aui_tab:hover{transform:translateY(-2px); border-color:rgba(0,240,255,.5)}
.aui_tab.active{background:rgba(255,122,24,.18); border-color:#ff7a18; color:#fff; box-shadow:0 0 12px rgba(255,122,24,.3)}
.aui_btn{background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8); color:#031018; font-weight:800;
	border-radius:10px; box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 3px 0 #0b7290, 0 6px 14px rgba(0,240,255,.3); transition:.2s}
.aui_box{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
</style>
{/literal}

<div class="astrotech_wrap">

    {* ================== CAMBIO DE SECCIÓN: INVESTIGACIÓN / ÁRBOL (v6.0) ================== *}
    <style>
    .astrotech_wrap .aui_tab { text-decoration: none; }
    </style>
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab" href="game.php?page=research"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/><path d="M6.453 15h11.094"/><path d="M8.5 2h7"/></svg> Investigación</a>
        <a class="aui_tab active" href="game.php?page=techtree"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/></svg> Árbol tecnológico</a>
    </div>

    {* ================== PESTAÑAS DEL ÁRBOL (foto: Edificios / Investigación / Flota / Defensa) ================== *}
    <div class="aui_tabs" id="astrotech_tabs" style="margin-bottom:10px;">
        {foreach $TechGroups as $tabKey => $tab}
        <div class="aui_tab {if $tab@first}active{/if}" data-ttfilter="{$tabKey}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{if $tabKey == 'build'}<path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>{elseif $tabKey == 'tech'}<path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/><path d="M6.453 15h11.094"/><path d="M8.5 2h7"/>{elseif $tabKey == 'fleet'}<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>{else}<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>{/if}</svg> {$tab.name}</div>
        {/foreach}
    </div>

	<div class="astrotech_panel">

		{* ============ GRUPOS POR CATEGORÍA (cerrados por defecto) ============ *}
		{foreach $TechGroups as $tabKey => $tab}
		<div class="astrotech_tabblock {if $tab@first}active{/if}" data-ttblock="{$tabKey}">
			{foreach $tab.sections as $sec}
			<div class="astrotech_sec_name">{$sec.name}</div>

			{foreach $sec.items as $item}
			{* v7.31: TODAS las filas se muestran (también las bloqueadas, con
			   su estado "Bloqueado") — antes se quitaban y parecían no existir.
			   La flecha de expandir SOLO sale si hay requisitos (o guía de
			   oficial); sin requisitos no hay botón que no sirva para nada. *}
			<div class="astrotech_row">
				<div class="astrotech_row_head"{if $item.reqs || $item.status == 'officer'} onclick="astrotech_toggleRow(this)"{/if}>
					{if $item.reqs || $item.status == 'officer'}<span class="astrotech_chev"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4l12 8-12 8z"/></svg></span>{else}<span class="astrotech_chev" style="visibility:hidden"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4l12 8-12 8z"/></svg></span>{/if}
					<a href="#" class="astrotech_row_name" onclick="event.stopPropagation(); return Dialog.info({$item.id})">{$item.name}</a>
					<span class="astrotech_row_status st_{$item.status}">
						{if $item.status == 'officer'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Guía en Oficiales{elseif $item.status == 'locked'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Bloqueado{elseif $item.status == 'ok'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Desbloqueado{else}Sin requisitos{/if}
					</span>
				</div>
				{if $item.status == 'officer'}
				<div class="astrotech_reqs">
					<div class="astrotech_req req_met">
						<span class="astrotech_req_mark"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg></span>
						<span>{$item.guia}</span>
					</div>
				</div>
				{/if}
				{if $item.reqs}
				<div class="astrotech_reqs">
					{foreach $item.reqs as $req}
					<div class="astrotech_req {if $req.met}req_met{else}req_locked{/if}">
						<span class="astrotech_req_mark">{if $req.met}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg>{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg>{/if}</span>
						<span>{$req.name} ({$LNG.tt_lvl} {$req.own}/{$req.count})</span>
					</div>
					{/foreach}
				</div>
				{/if}
			</div>
			{/foreach}
			{/foreach}
		</div>
		{/foreach}

	</div>

</div>

{* ================== JAVASCRIPT: pestañas + filas plegables ================== *}
<script>
document.addEventListener('DOMContentLoaded', function() {
    var TAB_KEY = 'astroio_tab_techtree';

    // ---- Pestañas Edificios / Investigación / Flota / Defensa ----
    var tabs    = document.querySelectorAll('#astrotech_tabs .aui_tab');
    var blocks  = document.querySelectorAll('.astrotech_tabblock');

    function activateTab(key) {
        tabs.forEach(function(t) { t.classList.toggle('active', t.getAttribute('data-ttfilter') === key); });
        blocks.forEach(function(b) { b.classList.toggle('active', b.getAttribute('data-ttblock') === key); });
    }

    tabs.forEach(function(t) {
        t.addEventListener('click', function() {
            var key = this.getAttribute('data-ttfilter');
            try { localStorage.setItem(TAB_KEY, key); } catch (e) {}
            activateTab(key);
        });
    });

    var saved = null;
    try { saved = localStorage.getItem(TAB_KEY); } catch (e) {}
    var valid = Array.from(tabs).some(function(t) { return t.getAttribute('data-ttfilter') === saved; });
    activateTab(valid ? saved : (tabs.length ? tabs[0].getAttribute('data-ttfilter') : null));
});

/* ---- Abrir/cerrar una fila (requisitos) ---- */
function astrotech_toggleRow(head) {
    head.parentNode.classList.toggle('open');
}
</script>
</div>

{/block}