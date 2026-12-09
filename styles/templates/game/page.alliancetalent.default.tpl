{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ============================================================
   ASTROIO v2.5 — ARBOL DE TALENTOS DE ALIANZA (estilo WoW)
   - Arbol visual: nodos cuadrados con iconos, conectados por
     lineas; el camino activo se ilumina en DORADO.
   - Estados: ELEGIDO (dorado) / DISPONIBLE (cian) / BLOQUEADO (gris)
   - Conserva todas las acciones: doSetTalent, doReset
   ============================================================ *}

{literal}
<style>
/* ============ ASTROIO v2.5 — TALENTOS ============ */
.astw_wrap { max-width: 1180px; margin: 0 auto; padding: 4px 6px 24px; }

.astw_nav { display: flex; gap: 9px; margin-bottom: 14px; flex-wrap: wrap; }
.astw_nav a {
  display: inline-flex; align-items: center; gap: 7px; padding: 8px 15px; border-radius: 10px;
  font-size: 11px; font-weight: 700; color: #00e0ff; text-decoration: none;
  background: rgba(0,224,255,.07); border: 1px solid rgba(0,224,255,.3); transition: .2s ease;
}
.astw_nav a:hover { background: rgba(0,224,255,.15); color: #fff; box-shadow: 0 0 14px rgba(0,224,255,.3); }
.astw_nav a.bank { color: #33dd77; background: rgba(34,204,102,.08); border-color: rgba(34,204,102,.35); }
.astw_nav a.bank:hover { background: rgba(34,204,102,.16); color: #fff; }

.astw_msg { padding: 11px 15px; border-radius: 11px; font-size: 11.5px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 9px; }
.astw_msg_ok { background: rgba(17,136,51,.16); border: 1px solid rgba(102,255,153,.45); color: #8affb4; }
.astw_msg_err { background: rgba(153,34,51,.16); border: 1px solid rgba(255,102,102,.45); color: #ffb4b4; }

/* HEADER */
.astw_hero {
  position: relative; overflow: hidden;
  background: linear-gradient(135deg, rgba(6,20,38,.92) 0%, rgba(9,32,63,.88) 45%, rgba(4,14,28,.95) 100%);
  border: 1px solid rgba(0,224,255,.22); border-radius: 16px; padding: 18px 22px;
  box-shadow: 0 10px 30px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05);
}
.astw_hero::before {
  content: ""; position: absolute; right: -50px; top: -80px; width: 240px; height: 240px; border-radius: 50%;
  background: radial-gradient(circle, rgba(251,191,36,.14) 0%, transparent 65%); pointer-events: none;
}
.astw_hero_row { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.astw_hero_icon {
  width: 52px; height: 52px; flex: 0 0 52px; border-radius: 14px;
  display: flex; align-items: center; justify-content: center; font-size: 24px; color: #fbbf24;
  background: linear-gradient(145deg, rgba(251,191,36,.16), rgba(251,191,36,.05));
  border: 1px solid rgba(251,191,36,.4); box-shadow: 0 0 18px rgba(251,191,36,.25);
}
.astw_hero_title { flex: 1; min-width: 220px; }
.astw_hero_title h2 { margin: 0 0 4px; font-size: 18px; color: #fff; letter-spacing: .5px; text-shadow: 0 1px 3px rgba(0,0,0,.6); }
.astw_hero_title .sub { font-size: 11px; color: #7fb6d9; }
.astw_hero_title .sub b { color: #00e0ff; }
.astw_stats { display: flex; gap: 9px; flex-wrap: wrap; margin-top: 14px; }
.astw_stat {
  flex: 1; min-width: 130px; background: rgba(0,0,0,.4); border: 1px solid rgba(30,41,59,.9);
  border-radius: 12px; padding: 10px 13px; text-align: center;
}
.astw_stat .lbl { font-size: 9px; text-transform: uppercase; letter-spacing: .8px; color: #8aa5bd; }
.astw_stat .val { font-size: 17px; font-weight: 800; margin-top: 4px; color: #fff; }
.astw_progress { margin-top: 12px; }
.astw_progress .lbl { display: flex; justify-content: space-between; font-size: 10px; color: #7fb6d9; margin-bottom: 5px; }
.astw_track { height: 9px; border-radius: 6px; background: rgba(0,0,0,.55); border: 1px solid rgba(255,255,255,.08); overflow: hidden; }
.astw_fill { height: 100%; border-radius: 6px; background: linear-gradient(90deg, #92650a, #fbbf24); box-shadow: 0 0 10px rgba(251,191,36,.55); transition: width .4s ease; }

/* BOX generico */
.astw_box {
  background: linear-gradient(170deg, rgba(11,20,36,.8), rgba(7,13,25,.88));
  border: 1px solid rgba(30,41,59,.95); border-radius: 14px; padding: 16px 18px;
  box-shadow: 0 6px 20px rgba(0,0,0,.35); margin-top: 14px;
}
.astw_title { font-size: 13px; font-weight: 800; color: #fff; letter-spacing: .5px; margin-bottom: 6px; display: flex; align-items: center; gap: 8px; }
.astw_title i { color: #fbbf24; }
.astw_subtitle { font-size: 10.5px; color: #7d95ab; line-height: 1.5; }

/* RESUMEN BONUS */
.astw_actgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 9px; margin-top: 10px; }
.astw_act { background: rgba(0,0,0,.4); border: 1px solid rgba(30,41,59,.9); border-radius: 11px; padding: 10px 11px; text-align: center; }
.astw_act.off { opacity: .4; }
.astw_act .lbl { font-size: 9px; text-transform: uppercase; letter-spacing: .8px; color: #8aa5bd; }
.astw_act .v { font-size: 14px; font-weight: 800; margin-top: 4px; }

/* ============ ARBOL ESTILO WOW ============ */
.astw_tree {
  margin-top: 14px; padding: 22px 16px 18px;
  background:
    radial-gradient(circle at 50% 0%, rgba(251,191,36,.06) 0%, transparent 45%),
    radial-gradient(circle at 50% 100%, rgba(0,120,200,.08) 0%, transparent 55%),
    linear-gradient(180deg, rgba(4,10,20,.95), rgba(2,6,12,.98));
  border: 1px solid rgba(30,41,59,.95); border-radius: 14px;
  box-shadow: inset 0 0 60px rgba(0,0,0,.55);
}
.astw_rankrow { display: flex; align-items: flex-start; gap: 12px; }
.astw_ranklabel {
  flex: 0 0 74px; text-align: center; padding: 7px 4px; border-radius: 10px;
  background: rgba(0,0,0,.45); border: 1px solid rgba(30,41,59,.95);
}
.astw_ranklabel .rn { font-size: 13px; font-weight: 800; color: #fbbf24; line-height: 1.1; }
.astw_ranklabel .rl { font-size: 8.5px; color: #7d95ab; margin-top: 2px; }
.astw_ranklabel .rc { font-size: 8.5px; color: #66ccff; margin-top: 1px; }
.astw_ranklabel.done { border-color: rgba(251,191,36,.45); }

.astw_nodes { flex: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.astw_node { position: relative; text-align: center; padding-bottom: 4px; }

/* Conector vertical bajo cada nodo */
.astw_node .linkdown {
  position: absolute; left: 50%; top: 58px; width: 3px; height: 26px;
  transform: translateX(-50%); border-radius: 2px;
  background: rgba(148,163,184,.22);
}
.astw_node .linkdown.gold { background: linear-gradient(180deg, #fbbf24, #d99a1b); box-shadow: 0 0 8px rgba(251,191,36,.7); }
.astw_node .linkdown.half { background: linear-gradient(180deg, #fbbf24, rgba(251,191,36,.25)); }
.astw_rankrow:last-child .astw_node .linkdown { display: none; }

/* El nodo cuadrado */
.astw_sq {
  position: relative; width: 56px; height: 56px; margin: 0 auto; border-radius: 12px;
  display: flex; align-items: center; justify-content: center; font-size: 21px;
  background: linear-gradient(160deg, rgba(22,32,50,.95), rgba(10,16,28,.98));
  border: 2px solid #334155; box-shadow: 0 4px 12px rgba(0,0,0,.5);
  transition: transform .15s ease, box-shadow .2s ease, border-color .2s ease;
}
.astw_node:hover .astw_sq { transform: translateY(-2px) scale(1.05); }
.astw_node.selected .astw_sq {
  border-color: #fbbf24;
  box-shadow: 0 0 18px rgba(251,191,36,.55), inset 0 0 12px rgba(251,191,36,.2);
  background: linear-gradient(160deg, rgba(60,44,8,.95), rgba(26,20,4,.98));
}
.astw_node.available .astw_sq {
  border-color: #00e0ff;
  box-shadow: 0 0 16px rgba(0,224,255,.45), inset 0 0 10px rgba(0,224,255,.12);
  animation: astw_pulse 1.8s ease-in-out infinite;
}
@keyframes astw_pulse {
  0%, 100% { box-shadow: 0 0 10px rgba(0,224,255,.3), inset 0 0 8px rgba(0,224,255,.1); }
  50%      { box-shadow: 0 0 22px rgba(0,224,255,.6), inset 0 0 14px rgba(0,224,255,.2); }
}
.astw_node.locked .astw_sq { filter: grayscale(1) brightness(.55); }
.astw_node.locked .nname, .astw_node.locked .nef { opacity: .45; }
.astw_node.dim .astw_sq { opacity: .45; border-style: dashed; }

/* Marco de elegir dentro del nodo */
.astw_sq form { position: absolute; inset: 0; margin: 0; }
.astw_sq button.pick {
  position: absolute; inset: 0; width: 100%; height: 100%; border-radius: 10px;
  background: transparent; border: none; cursor: pointer; font-size: 21px; color: inherit;
}
.astw_sq button.pick:hover { background: rgba(0,224,255,.14); }
.astw_sq .okmark {
  position: absolute; right: -7px; top: -7px; width: 20px; height: 20px; border-radius: 50%;
  background: linear-gradient(135deg, #d99a1b, #fbbf24); color: #1a1204;
  display: flex; align-items: center; justify-content: center; font-size: 10px;
  box-shadow: 0 2px 6px rgba(0,0,0,.5);
}
.astw_sq .lockmark {
  position: absolute; right: -6px; top: -6px; width: 18px; height: 18px; border-radius: 50%;
  background: rgba(15,23,42,.95); color: #ff9966; border: 1px solid rgba(255,153,102,.5);
  display: flex; align-items: center; justify-content: center; font-size: 8px;
}

/* Textos del nodo */
.nname { font-size: 10px; font-weight: 800; color: #e2e8f0; margin-top: 7px; line-height: 1.2; }
.nef { font-size: 9px; color: #8aa5bd; margin-top: 2px; line-height: 1.3; }
.nstate { font-size: 8.5px; font-weight: 800; text-transform: uppercase; letter-spacing: .4px; margin-top: 4px; }
.nstate.ok { color: #fbbf24; }
.nstate.can { color: #00e0ff; }
.nstate.no { color: #5a6a7a; }
.nstate.miss { color: #ff8888; }
.nstate.leader { color: #94a3b8; }

/* Tooltip al pasar el mouse */
.astw_tip {
  position: absolute; left: 50%; bottom: calc(100% + 10px); transform: translateX(-50%) translateY(4px);
  min-width: 170px; max-width: 230px; padding: 9px 11px; border-radius: 10px;
  background: linear-gradient(170deg, rgba(9,18,34,.98), rgba(5,10,20,.98));
  border: 1px solid rgba(251,191,36,.4); box-shadow: 0 10px 26px rgba(0,0,0,.6);
  font-size: 10px; color: #cbd5e1; text-align: left; line-height: 1.5;
  opacity: 0; pointer-events: none; transition: opacity .18s ease, transform .18s ease;
  z-index: 30;
}
.astw_tip .tt { font-size: 11px; font-weight: 800; color: #fff; margin-bottom: 3px; }
.astw_tip .tv { color: #fbbf24; }
.astw_tip .ts { margin-top: 4px; font-size: 9px; color: #8aa5bd; }
.astw_node:hover .astw_tip { opacity: 1; transform: translateX(-50%) translateY(0); }
.astw_node:first-child .astw_tip, .astw_node:nth-child(2) .astw_tip { left: 0; transform: translateX(0) translateY(4px); }
.astw_node:first-child:hover .astw_tip, .astw_node:nth-child(2):hover .astw_tip { transform: translateX(0) translateY(0); }
.astw_node:last-child .astw_tip { left: auto; right: 0; transform: translateX(0) translateY(4px); }
.astw_node:last-child:hover .astw_tip { transform: translateX(0) translateY(0); }

/* Leyenda */
.astw_legend { display: flex; gap: 16px; flex-wrap: wrap; justify-content: center; margin-top: 16px; padding-top: 12px; border-top: 1px dashed rgba(30,41,59,.9); }
.astw_legend .li { display: inline-flex; align-items: center; gap: 7px; font-size: 9.5px; color: #8aa5bd; }
.astw_legend .dot { width: 12px; height: 12px; border-radius: 4px; border: 2px solid #334155; background: #10192b; }
.astw_legend .dot.g { border-color: #fbbf24; background: rgba(251,191,36,.25); box-shadow: 0 0 8px rgba(251,191,36,.5); }
.astw_legend .dot.c { border-color: #00e0ff; box-shadow: 0 0 8px rgba(0,224,255,.5); }
.astw_legend .dot.k { filter: grayscale(1) brightness(.55); }

/* RESET */
.astw_reset { display: flex; flex-direction: column; gap: 9px; margin-top: 8px; }
.astw_btn {
  padding: 10px 18px; border-radius: 10px; cursor: pointer; font-family: inherit;
  font-size: 11.5px; font-weight: 800; letter-spacing: .6px; color: #fff; text-transform: uppercase;
  background: linear-gradient(135deg, rgba(153,34,51,.95), rgba(220,53,69,.9));
  border: 1px solid rgba(255,102,102,.5); transition: all .2s ease;
}
.astw_btn:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(220,53,69,.4); }
.astw_btn:disabled { opacity: .4; cursor: not-allowed; }

/* TABLA */
.astw_table { width: 100%; border-collapse: collapse; margin-top: 10px; background: rgba(15,23,42,.5); border: 1px solid #1e293b; border-radius: 10px; overflow: hidden; }
.astw_table th { background: linear-gradient(135deg, rgba(0,68,136,.85), rgba(0,119,204,.8)); border-bottom: 1px solid rgba(0,224,255,.5); color: #fff; padding: 8px 10px; text-align: left; text-transform: uppercase; font-size: 9.5px; letter-spacing: .8px; }
.astw_table td { padding: 7px 10px; border-bottom: 1px solid rgba(30,41,59,.7); color: #cbd5e1; font-size: 11px; }
.astw_table tr:hover td { background: rgba(0,224,255,.045); }
.astw_table .tag { padding: 2px 8px; border-radius: 999px; font-size: 9px; font-weight: 800; text-transform: uppercase; letter-spacing: .5px; }
.astw_table .tag.points_added { background: rgba(17,68,34,.8); color: #66ff99; }
.astw_table .tag.talent_set { background: rgba(0,51,85,.8); color: #66ccff; }
.astw_table .tag.talents_reset { background: rgba(85,34,17,.8); color: #ff9966; }

@media (max-width: 760px) {
  .astw_hero { padding: 14px; }
  .astw_nodes { gap: 5px; }
  .astw_sq { width: 46px; height: 46px; font-size: 16px; border-radius: 10px; }
  .astw_node .linkdown { top: 48px; height: 20px; }
  .nname { font-size: 8px; }
  .nef { display: none; }
  .astw_ranklabel { flex: 0 0 56px; padding: 5px 2px; }
  .astw_tip { display: none; }
}
</style>
{/literal}

<div class="astw_wrap">

    {* ============ NAVEGACION ============ *}
    <div class="astw_nav">
        <a href="game.php?page=alliance"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 19-7-7 7-7"/><path d="M19 12H5"/></svg> Volver a la Alianza</a>
        <a href="game.php?page=allianceBank" class="bank"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg> Ir al Banco</a>
    </div>

    {* ============ MENSAJES ============ *}
    {if $msg}
        <div class="astw_msg {if $msg_type == 'ok'}astw_msg_ok{else}astw_msg_err{/if}">
            <i class="fas {if $msg_type == 'ok'}fa-check-circle{else}fa-exclamation-circle{/if}"></i>
            <span>{$msg}</span>
        </div>
    {/if}

    {* ============ HERO ============ *}
    <div class="astw_hero">
        <div class="astw_hero_row">
            <div class="astw_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg></div>
            <div class="astw_hero_title">
                <h2>Arbol de Talentos de la Alianza</h2>
                <div class="sub">[{$alliance_tag}] <b>{$alliance_name}</b> · El lider elige 1 talento por rango · 7 rangos</div>
            </div>
        </div>

        <div class="astw_stats">
            <div class="astw_stat">
                <div class="lbl">Puntos disponibles</div>
                <div class="val" style="color:#66ff99;">{$available_fmt}</div>
            </div>
            <div class="astw_stat">
                <div class="lbl">Puntos totales</div>
                <div class="val">{$total_points_fmt}</div>
            </div>
            <div class="astw_stat">
                <div class="lbl">Puntos gastados</div>
                <div class="val" style="color:#ffcc44;">{$spent_points_fmt}</div>
            </div>
            <div class="astw_stat">
                <div class="lbl">Rango actual</div>
                <div class="val">{$current_rank} / 7</div>
            </div>
        </div>

        {* Limite diario de puntos (informativo) *}
        <div class="astw_progress">
            <div class="lbl">
                <span>Puntos de hoy: {$daily_used} / {$max_daily} (limite por miembro)</span>
                <span>El costo de cada rango se ve en su etiqueta</span>
            </div>
            {assign var="astw_daily_pct" value=($daily_used / $max_daily * 100)}
            <div class="astw_track"><div class="astw_fill" style="width:{$astw_daily_pct|number_format:0}%"></div></div>
        </div>
    </div>

    {* ============ BONUS ACTIVOS ============ *}
    <div class="astw_box">
        <div class="astw_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/></svg> Bonuses actuales de la alianza</div>
        <div class="astw_actgrid">
            <div class="astw_act {if $active_bonuses.production == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M17 18h1"/><path d="M12 18h1"/><path d="M7 18h1"/></svg> Produccion</div>
                <div class="v" style="color:#66ff99;">+{$active_bonuses.production*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.attack == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg> Ataque</div>
                <div class="v" style="color:#ff6666;">+{$active_bonuses.attack*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.defense == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Blindaje</div>
                <div class="v" style="color:#66aaff;">+{$active_bonuses.defense*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.speed == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg> Velocidad</div>
                <div class="v" style="color:#ffcc44;">-{$active_bonuses.speed*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.expedition == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg> Expedicion</div>
                <div class="v" style="color:#88ccff;">+{$active_bonuses.expedition*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.research == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/><path d="M6.453 15h11.094"/><path d="M8.5 2h7"/></svg> Investigacion</div>
                <div class="v" style="color:#cc88ff;">-{$active_bonuses.research*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.build == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg> Construccion</div>
                <div class="v" style="color:#ffaa66;">-{$active_bonuses.build*100|number_format:2}%</div>
            </div>
            <div class="astw_act {if $active_bonuses.expedition_rewards == 0}off{/if}">
                <div class="lbl"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg> Recompensas exp.</div>
                <div class="v" style="color:#ffdd44;">+{$active_bonuses.expedition_rewards*100|number_format:2}%</div>
            </div>
        </div>
    </div>

    {* ============ ARBOL DE TALENTOS (ESTILO WOW) ============ *}
    <div class="astw_box" style="padding-bottom:8px;">
        <div class="astw_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Arbol de talentos</div>
        <div class="astw_subtitle">
            Los rangos se eligen en orden (R1 antes de R2, etc.) y consumen puntos de la alianza.
            Cada rango necesita tambien un nivel de banco. El camino activo se ilumina en <span style="color:#fbbf24;font-weight:800;">DORADO</span>.
        </div>

        <div class="astw_tree">
            {foreach from=$rank_data item=r}
                <div class="astw_rankrow">
                    {* Etiqueta lateral del rango *}
                    <div class="astw_ranklabel {if $r.chosen}done{/if}">
                        <div class="rn">R{$r.num}</div>
                        <div class="rl">Banco Nv. {$r.level}</div>
                        <div class="rc">{$r.cost_fmt} pts</div>
                    </div>

                    {* Las 3 opciones del rango *}
                    <div class="astw_nodes">
                        {foreach from=$r.options item=o}

                            {* Estado del nodo: selected / available / locked / dim *}
                            {if $o.selected}
                                {assign var="node_state" value="selected"}
                            {elseif !$r.prev_chosen || $total_points < $r.cost}
                                {assign var="node_state" value="locked"}
                            {elseif $r.can_choose && $total_points >= $r.cost}
                                {assign var="node_state" value="available"}
                            {else}
                                {assign var="node_state" value="dim"}
                            {/if}

                            {* Icono FontAwesome segun el tipo de talento *}
                            {if $o.type == 'production'}{assign var="oico" value="fa-industry"}{assign var="ocol" value="#66ff99"}
                            {elseif $o.type == 'attack'}{assign var="oico" value="fa-fighter-jet"}{assign var="ocol" value="#ff6666"}
                            {elseif $o.type == 'defense'}{assign var="oico" value="fa-shield-alt"}{assign var="ocol" value="#66aaff"}
                            {elseif $o.type == 'speed'}{assign var="oico" value="fa-tachometer-alt"}{assign var="ocol" value="#ffcc44"}
                            {elseif $o.type == 'expedition'}{assign var="oico" value="fa-rocket"}{assign var="ocol" value="#88ccff"}
                            {elseif $o.type == 'research'}{assign var="oico" value="fa-flask"}{assign var="ocol" value="#cc88ff"}
                            {elseif $o.type == 'build'}{assign var="oico" value="fa-wrench"}{assign var="ocol" value="#ffaa66"}
                            {elseif $o.type == 'economy'}{assign var="oico" value="fa-dollar-sign"}{assign var="ocol" value="#fbbf24"}
                            {elseif $o.type == 'war'}{assign var="oico" value="fa-crosshairs"}{assign var="ocol" value="#ef4444"}
                            {else}{assign var="oico" value="fa-binoculars"}{assign var="ocol" value="#4aff88"}
                            {/if}

                            <div class="astw_node {$node_state}">

                                {* Conector hacia el rango siguiente (dorado si este y el proximo tienen talento elegido) *}
                                {if $r.num < 7}{assign var="next_row" value=$rank_data[$r.num]}{else}{assign var="next_row" value=null}{/if}
                                <span class="linkdown {if $r.chosen && $next_row && $next_row.chosen}gold{elseif $r.chosen}half{/if}"></span>

                                {* El nodo cuadrado *}
                                <div class="astw_sq" style="color:{$ocol};">
                                    {if $o.selected}
                                        <i class="fas {$oico}"></i>
                                        <span class="okmark"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></span>
                                    {elseif $node_state == 'available' && $is_leader}
                                        <form data-noload method="post" action="game.php?page=allianceTalent&mode=doSetTalent">
                                            <input type="hidden" name="rank" value="{$r.num}">
                                            <input type="hidden" name="talent" value="{$o.key}">
                                            <button type="submit" class="pick" title="Elegir {$o.name}"><i class="fas {$oico}"></i></button>
                                        </form>
                                    {else}
                                        <i class="fas {$oico}"></i>
                                        {if $node_state == 'locked'}<span class="lockmark"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg></span>{/if}
                                    {/if}
                                </div>

                                {* Tooltip *}
                                <div class="astw_tip">
                                    <div class="tt" style="color:{$ocol};"><i class="fas {$oico}"></i> {$o.name}</div>
                                    {if $o.type == 'economy'}
                                        +25% Produccion<br>+20% Investigacion<br>+20% Construccion
                                    {elseif $o.type == 'war'}
                                        +25% Ataque<br>+25% Blindaje
                                    {elseif $o.type == 'exploration'}
                                        +5% Expedicion<br>-10% Velocidad<br>+10% Recompensas
                                    {else}
                                        <span class="tv">+{$o.value*100}%</span> de {$o.type}
                                    {/if}
                                    <div class="ts">Rango {$r.num} · Banco Nv. {$r.level} · Costo {$r.cost_fmt} pts</div>
                                </div>

                                {* Nombre y efecto bajo el nodo *}
                                <div class="nname">{$o.name}</div>
                                <div class="nef">
                                    {if $o.type == 'production'}Produccion +{$o.value*100}%
                                    {elseif $o.type == 'attack'}Ataque +{$o.value*100}%
                                    {elseif $o.type == 'defense'}Blindaje +{$o.value*100}%
                                    {elseif $o.type == 'speed'}Velocidad -{$o.value*100}%
                                    {elseif $o.type == 'expedition'}Expedicion +{$o.value*100}%
                                    {elseif $o.type == 'research'}Investigacion -{$o.value*100}%
                                    {elseif $o.type == 'build'}Construccion -{$o.value*100}%
                                    {elseif $o.type == 'economy'}Produccion/Inv/Cons
                                    {elseif $o.type == 'war'}Ataque/Blindaje
                                    {else}Exploracion total
                                    {/if}
                                </div>

                                {* Estado *}
                                {if $o.selected}
                                    <div class="nstate ok">ELEGIDO</div>
                                {elseif $node_state == 'available' && $is_leader}
                                    <div class="nstate can">CLICK PARA ELEGIR</div>
                                {elseif $node_state == 'locked'}
                                    <div class="nstate no">BLOQUEADO</div>
                                {elseif !$is_leader}
                                    <div class="nstate leader">Solo el lider</div>
                                {elseif $r.chosen}
                                    <div class="nstate no">No elegido</div>
                                {else}
                                    <div class="nstate miss">Faltan {$r.cost_fmt} pts</div>
                                {/if}
                            </div>
                        {/foreach}
                    </div>
                </div>
            {/foreach}

            {* Leyenda *}
            <div class="astw_legend">
                <span class="li"><span class="dot g"></span> Elegido (camino dorado)</span>
                <span class="li"><span class="dot c"></span> Disponible para elegir</span>
                <span class="li"><span class="dot k"></span> Bloqueado</span>
                <span class="li"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg> Falta nivel de banco o puntos</span>
            </div>
        </div>
    </div>

    {* ============ RESET (solo lider) ============ *}
    {if $is_leader && $has_talents}
        <div class="astw_box">
            <div class="astw_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg> Resetear talentos</div>
            <div class="astw_reset">
                <div style="color:#ff8888;font-size:10.5px;">
                    [!] Resetear TODOS los talentos cuesta
                    <b style="color:#ffcc44;">{$reset_cost_user_fmt} {$moneda}</b> de tu cuenta personal.
                    Se perderan todas las elecciones y volveras al rango 0.
                    <br><span style="color:#94a3b8;">Tu saldo: {$saldo_actual|number_format:0:',,':'.'} {$moneda}</span>
                </div>

                {if !$can_afford_reset}
                    <div style="color:#ff4488;font-size:10.5px;font-weight:700;">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> No tienes suficiente {$moneda}.
                        Te faltan {$reset_cost_user - $saldo_actual|number_format:0:',,':'.'} {$moneda}.
                    </div>
                {/if}

                <form method="post" action="game.php?page=allianceTalent&mode=doReset" onsubmit="return confirm('¿Seguro que quieres resetear todos los talentos? Se perderan las elecciones.');">
                    <button type="submit" class="astw_btn" {if !$can_afford_reset}disabled title="Saldo insuficiente"{/if}>
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg> Resetear talentos ({$reset_cost_user_fmt} {$moneda})
                    </button>
                </form>
            </div>
        </div>
    {/if}

    {* ============ HISTORIAL ============ *}
    <div class="astw_box">
        <div class="astw_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg> Historial (ultimos 50 movimientos)</div>

        {if $history && $history|@count > 0}
            <table class="astw_table">
                <thead>
                    <tr>
                        <th>Fecha</th>
                        <th>Jugador</th>
                        <th>Accion</th>
                        <th>Puntos</th>
                        <th>Detalle</th>
                    </tr>
                </thead>
                <tbody>
                    {foreach from=$history item=h}
                        <tr>
                            <td>{$h.log_time|date_format:"%d/%m/%Y %H:%M"}</td>
                            <td>{$h.username|default:'-'}</td>
                            <td><span class="tag {$h.action}">{$h.action}</span></td>
                            <td style="font-family:'Courier New',monospace;">{$h.points}</td>
                            <td style="font-size:10px;color:#94a3b8;">{$h.detail|default:'-'}</td>
                        </tr>
                    {/foreach}
                </tbody>
            </table>
        {else}
            <div style="color:#94a3b8;text-align:center;padding:22px;">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg>
                No hay movimientos todavia.
            </div>
        {/if}
    </div>

</div>

</div>

{/block}
