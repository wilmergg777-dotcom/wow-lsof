{block name="title" prepend}{$LNG.lm_technology}{/block}
{block name="content"}

{* ============================================================
   ASTROIO TECHTREE v6.2 — Estilo "requirements" (foto):
   pestañas Edificios / Investigación / Flota / Defensa,
   categorías (Recursos, Almacenamiento, Instalaciones...),
   filas CERRADAS por defecto; el usuario da click y ve los
   requisitos con ✗/✓ y niveles (Nivel 0/1, Nivel 5/5...).
   El activo se marca y la derecha muestra ✗ Bloqueado /
   ✓ Desbloqueado / Sin requisitos.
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

<div class="astrotech_wrap">

    {* ================== CAMBIO DE SECCIÓN: INVESTIGACIÓN / ÁRBOL (v6.0) ================== *}
    <style>
    .astrotech_wrap .aui_tab { text-decoration: none; }
    </style>
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab" href="game.php?page=research"><i class="fas fa-flask"></i> Investigación</a>
        <a class="aui_tab active" href="game.php?page=techtree"><i class="fas fa-sitemap"></i> Árbol tecnológico</a>
    </div>

    {* ================== PESTAÑAS DEL ÁRBOL (foto: Edificios / Investigación / Flota / Defensa) ================== *}
    <div class="aui_tabs" id="astrotech_tabs" style="margin-bottom:10px;">
        {foreach $TechGroups as $tabKey => $tab}
        <div class="aui_tab {if $tab@first}active{/if}" data-ttfilter="{$tabKey}"><i class="fas fa-{if $tabKey == 'build'}city{elseif $tabKey == 'tech'}flask{elseif $tabKey == 'fleet'}rocket{else}shield-alt{/if}"></i> {$tab.name}</div>
        {/foreach}
    </div>

	<div class="astrotech_panel">

		{* ============ GRUPOS POR CATEGORÍA (cerrados por defecto) ============ *}
		{foreach $TechGroups as $tabKey => $tab}
		<div class="astrotech_tabblock {if $tab@first}active{/if}" data-ttblock="{$tabKey}">
			{foreach $tab.sections as $sec}
			<div class="astrotech_sec_name">{$sec.name}</div>

			{foreach $sec.items as $item}
			<div class="astrotech_row">
				<div class="astrotech_row_head" onclick="astrotech_toggleRow(this)">
					<span class="astrotech_chev">▶</span>
					<a href="#" class="astrotech_row_name" onclick="event.stopPropagation(); return Dialog.info({$item.id})">{$item.name}</a>
					<span class="astrotech_row_status st_{$item.status}">
						{if $item.status == 'locked'}✗ Bloqueado{elseif $item.status == 'ok'}✓ Desbloqueado{else}Sin requisitos{/if}
					</span>
				</div>
				{if $item.reqs}
				<div class="astrotech_reqs">
					{foreach $item.reqs as $req}
					<div class="astrotech_req {if $req.met}req_met{else}req_locked{/if}">
						<span class="astrotech_req_mark">{if $req.met}✓{else}✗{/if}</span>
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

{/block}