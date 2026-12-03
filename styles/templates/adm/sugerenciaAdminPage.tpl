{* === ASTROIO v2.4.30 — Panel Admin de SUGERENCIAS (Centro de Soporte) === *}
{literal}
<style>
h1, h2, h3, h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
a { color:#00e0ff; text-decoration:none; transition:.2s ease }
a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px }
table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
table tr:hover td { background:rgba(0,224,255,.04) }
textarea, select, input[type=text] { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; width:100%; transition:.25s ease }
button, input[type=submit] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px }
button:hover, input[type=submit]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }

/* Prefijo .astrosuga_ — acento violeta sugerencias */
.astrosuga_wrap { max-width:1100px; margin:0 auto; color:#cbd5e1; font-family:'Segoe UI',Tahoma,sans-serif; padding:15px; box-sizing:border-box; text-align:center }
.astrosuga_stats { display:flex; gap:10px; flex-wrap:wrap; justify-content:center; margin-bottom:15px }
.astrosuga_stat { flex:1; min-width:130px; background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:12px; padding:14px 10px; backdrop-filter:blur(6px) }
.astrosuga_stat b { display:block; font-size:22px; color:#a78bfa; text-shadow:0 0 10px rgba(167,139,250,.5) }
.astrosuga_stat span { font-size:10px; color:#94a3b8; text-transform:uppercase; letter-spacing:.5px }
.astrosuga_nav { display:flex; gap:8px; flex-wrap:wrap; justify-content:center; margin-bottom:15px }
.astrosuga_nav a { background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:8px; padding:8px 16px; font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.5px; transition:.25s ease }
.astrosuga_nav a:hover, .astrosuga_nav a.activo { border-color:rgba(167,139,250,.6); color:#fff; box-shadow:0 0 12px rgba(167,139,250,.3) }
.astrosuga_card { background:rgba(0,0,0,.3); border:1px solid rgba(167,139,250,.2); border-radius:10px; padding:14px 18px; text-align:left; margin-bottom:10px; transition:.25s ease }
.astrosuga_card:hover { border-color:rgba(167,139,250,.5); box-shadow:0 0 16px rgba(167,139,250,.25) }
.astrosuga_head { display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:6px }
.astrosuga_id { color:#00ccff; font-weight:700; font-family:'Courier New',monospace; font-size:12px }
.astrosuga_titulo { color:#fff; font-size:14px; font-weight:700; flex:1; min-width:0 }
.astrosuga_pill { display:inline-block; padding:3px 10px; border-radius:12px; font-size:10px; font-weight:700; text-transform:uppercase; white-space:nowrap }
.astrosuga_meta { font-size:11px; color:#94a3b8; display:flex; gap:15px; flex-wrap:wrap }
.astrosuga_desc { font-size:12px; line-height:1.5; margin-top:8px; color:#cbd5e1 }
.astrosuga_nota { background:rgba(0,0,0,.35); border-left:3px solid #a78bfa; border-radius:8px; padding:8px 12px; font-size:11px; color:#d6c9ff; margin-top:8px }
.astrosuga_acciones { display:flex; gap:8px; align-items:center; margin-top:12px; flex-wrap:wrap }
.astrosuga_acciones form { display:flex; gap:6px; align-items:center; flex-wrap:wrap }
.astrosuga_btn { background:linear-gradient(135deg,rgba(0,102,204,.9),rgba(0,153,255,.9)); color:#fff; font-size:11px; font-weight:700; padding:7px 16px; border-radius:8px; text-decoration:none; text-transform:uppercase; border:1px solid #00ccff; transition:.25s ease; cursor:pointer }
.astrosuga_btn:hover { box-shadow:0 0 14px rgba(0,224,255,.6); transform:translateY(-2px); color:#fff }
.astrosuga_btn.verde { background:linear-gradient(135deg,rgba(30,140,60,.9),rgba(74,255,136,.85)); border-color:#7dffab }
.astrosuga_btn.rojo { background:linear-gradient(135deg,rgba(180,30,80,.9),rgba(255,68,136,.85)); border-color:#ff88aa }
.astrosuga_btn.gris { background:linear-gradient(135deg,rgba(51,68,85,.9),rgba(85,102,119,.9)); border-color:#667788 }
.astrosuga_voto { display:inline-block; background:rgba(167,139,250,.12); border:1px solid rgba(167,139,250,.5); color:#c4b5fd; border-radius:8px; padding:4px 12px; font-size:12px; font-weight:700 }
.astrosuga_msg { padding:10px 16px; border-radius:10px; margin-bottom:12px; font-size:13px; font-weight:bold; text-align:center }
.astrosuga_msg.success { background:rgba(102,255,153,.1); border:1px solid rgba(102,255,153,.4); color:#66ff99 }
.astrosuga_msg.error { background:rgba(255,68,136,.1); border:1px solid rgba(255,68,136,.4); color:#ff4488 }
.astrosuga_empty { background:rgba(0,0,0,.3); border:1px dashed rgba(167,139,250,.3); border-radius:12px; padding:35px 20px; color:#94a3b8; font-size:13px }
.astrosuga_log { font-size:11px; color:#94a3b8; margin-top:6px }
details.astrosuga_rech summary { color:#ff88aa; cursor:pointer; font-size:11px; font-weight:700; text-transform:uppercase }
details.astrosuga_rech textarea { margin-top:8px; min-height:60px }
details.astrosuga_rech button { margin-top:8px }
</style>
{/literal}

{include file="overall_header.tpl"}

<div class="astrosuga_wrap">

    {if $msgSuccess}<div class="astrosuga_msg success">{$msgSuccess}</div>{/if}
    {if $msgError}<div class="astrosuga_msg error">{$msgError}</div>{/if}

    <div class="astrosuga_stats">
        <div class="astrosuga_stat"><b>{$stats.pendientes}</b><span>En votación</span></div>
        <div class="astrosuga_stat"><b>{$stats.aceptadas}</b><span>Aceptadas</span></div>
        <div class="astrosuga_stat"><b>{$stats.implementadas}</b><span>Implementadas</span></div>
        <div class="astrosuga_stat"><b>{$stats.rechazadas}</b><span>Rechazadas</span></div>
    </div>

    <div class="astrosuga_nav">
        <a href="admin.php?page=sugerenciaadmin&mode=pendientes" class="{if $action == 'pendientes' || ($vista == 'dashboard' && $action == 'show')}activo{/if}">🟡 En votación</a>
        <a href="admin.php?page=sugerenciaadmin&mode=aceptadas" class="{if $action == 'aceptadas'}activo{/if}">🔵 Aceptadas</a>
        <a href="admin.php?page=sugerenciaadmin&mode=implementadas" class="{if $action == 'implementadas'}activo{/if}">🟢 Implementadas</a>
        <a href="admin.php?page=sugerenciaadmin&mode=rechazadas" class="{if $action == 'rechazadas'}activo{/if}">🔴 Rechazadas</a>
    </div>

    {if $vista == 'detalle' && $sugerencia}
        {* ===== DETALLE ===== *}
        <div class="astrosuga_card">
            <div class="astrosuga_head">
                <span class="astrosuga_id">#{$sugerencia.id}</span>
                <span class="astrosuga_titulo">{$sugerencia.titulo}</span>
                <span class="astrosuga_pill" style="background: {$sugerencia.estado_info.color}22; color: {$sugerencia.estado_info.color}; border: 1px solid {$sugerencia.estado_info.color};">{$sugerencia.estado_info.icono} {$sugerencia.estado_info.texto}</span>
            </div>
            <div class="astrosuga_meta">
                <span>👤 {$sugerencia.autor}</span>
                <span>▲ {$sugerencia.votos} votos</span>
                <span>📅 {$sugerencia.fecha_creacion|date_format:"%d/%m/%Y %H:%M"}</span>
            </div>
            <div class="astrosuga_desc">{$sugerencia.descripcion}</div>
            {if $sugerencia.nota_admin}
                <div class="astrosuga_nota">💬 Nota del equipo: {$sugerencia.nota_admin} {if $sugerencia.admin_nombre}({$sugerencia.admin_nombre}){/if}</div>
            {/if}
            <div class="astrosuga_acciones">
                {if $sugerencia.estado == 'pendiente'}
                    <form method="post" action="admin.php?page=sugerenciaadmin&mode=aceptar">
                        <input type="hidden" name="id" value="{$sugerencia.id}">
                        <button type="submit" class="astrosuga_btn">✔ Aceptar</button>
                    </form>
                    <details class="astrosuga_rech">
                        <summary>✖ Rechazar (motivo)</summary>
                        <form method="post" action="admin.php?page=sugerenciaadmin&mode=rechazar">
                            <input type="hidden" name="id" value="{$sugerencia.id}">
                            <textarea name="nota" placeholder="Motivo del rechazo (mínimo 5 caracteres, lo ve el jugador)"></textarea>
                            <button type="submit" class="astrosuga_btn rojo">Rechazar</button>
                        </form>
                    </details>
                {elseif $sugerencia.estado == 'aceptada'}
                    <form method="post" action="admin.php?page=sugerenciaadmin&mode=implementar">
                        <input type="hidden" name="id" value="{$sugerencia.id}">
                        <input type="text" name="nota" placeholder="Nota opcional al implementar" style="max-width:300px">
                        <button type="submit" class="astrosuga_btn verde">🚀 Marcar implementada</button>
                    </form>
                    <details class="astrosuga_rech">
                        <summary>✖ Rechazar ahora (motivo)</summary>
                        <form method="post" action="admin.php?page=sugerenciaadmin&mode=rechazar">
                            <input type="hidden" name="id" value="{$sugerencia.id}">
                            <textarea name="nota" placeholder="Motivo del rechazo"></textarea>
                            <button type="submit" class="astrosuga_btn rojo">Rechazar</button>
                        </form>
                    </details>
                {/if}
                <a href="admin.php?page=sugerenciaadmin&mode=pendientes" class="astrosuga_btn gris">↩ Volver</a>
            </div>
            {if $log}
                <div class="astrosuga_log">
                    📜 Historial:
                    {foreach $log as $l}
                        <div>• [{$l.fecha|date_format:"%d/%m/%Y %H:%M"}] {$l.accion}{if $l.detalle} — {$l.detalle}{/if}{if $l.admin_name} ({$l.admin_name}){elseif $l.user_name} ({$l.user_name}){/if}</div>
                    {/foreach}
                </div>
            {/if}
        </div>

    {else}
        {* ===== DASHBOARD / LISTA ===== *}
        {if $sugerencias}
            {foreach $sugerencias as $s}
                <div class="astrosuga_card">
                    <div class="astrosuga_head">
                        <span class="astrosuga_id">#{$s.id}</span>
                        <span class="astrosuga_titulo">{$s.titulo}</span>
                        <span class="astrosuga_pill" style="background: {$s.estado_info.color}22; color: {$s.estado_info.color}; border: 1px solid {$s.estado_info.color};">{$s.estado_info.icono} {$s.estado_info.texto}</span>
                    </div>
                    <div class="astrosuga_meta">
                        <span>👤 {$s.autor}</span>
                        <span>▲ {$s.votos} votos</span>
                        <span>📅 {$s.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                    </div>
                    <div class="astrosuga_desc">{$s.descripcion}</div>
                    {if $s.nota_admin && ($s.estado == 'rechazada' || $s.estado == 'implementada')}
                        <div class="astrosuga_nota">💬 {$s.nota_admin} {if $s.admin_nombre}({$s.admin_nombre}){/if}</div>
                    {/if}
                    <div class="astrosuga_acciones">
                        <span class="astrosuga_voto">▲ {$s.votos}</span>
                        {if $s.estado == 'pendiente' || $s.estado == 'aceptada'}
                            {if $s.estado == 'pendiente'}
                                <form method="post" action="admin.php?page=sugerenciaadmin&mode=aceptar">
                                    <input type="hidden" name="id" value="{$s.id}">
                                    <button type="submit" class="astrosuga_btn">✔ Aceptar</button>
                                </form>
                            {/if}
                            <form method="post" action="admin.php?page=sugerenciaadmin&mode=implementar">
                                <input type="hidden" name="id" value="{$s.id}">
                                <button type="submit" class="astrosuga_btn verde">🚀 Implementada</button>
                            </form>
                            <details class="astrosuga_rech">
                                <summary>✖ Rechazar</summary>
                                <form method="post" action="admin.php?page=sugerenciaadmin&mode=rechazar">
                                    <input type="hidden" name="id" value="{$s.id}">
                                    <textarea name="nota" placeholder="Motivo (lo ve el jugador)"></textarea>
                                    <button type="submit" class="astrosuga_btn rojo">Rechazar</button>
                                </form>
                            </details>
                        {/if}
                        <a href="admin.php?page=sugerenciaadmin&mode=ver&id={$s.id}" class="astrosuga_btn gris">Ver detalle</a>
                    </div>
                </div>
            {/foreach}
        {else}
            <div class="astrosuga_empty">
                💡 No hay sugerencias en esta categoría.
            </div>
        {/if}
    {/if}

</div>

{include file="overall_footer.tpl"}
