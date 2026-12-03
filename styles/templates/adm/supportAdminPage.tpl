{* === ASTROIO v2.5.1 — CENTRO DE SOPORTE UNIFICADO (ADMIN) ===
   Un solo panel con 3 pestañas: 🛠️ Tickets | 🐛 Bugs | 💡 Sugerencias
   Prefijo: .astrosup_  — mismo lenguaje visual que bugreportAdminPage
   (glassmorphism oscuro, radius 10-12px, botones cyan, pills de estado)
   El botón del menú es UNO SOLO con el icono antiguo de soporte. === *}

{literal}
<style>
h1, h2, h3, h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
a { color:#00e0ff; text-decoration:none; transition:.2s ease }
a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden; width:100% }
table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px }
table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
table tr:hover td { background:rgba(0,224,255,.04) }
textarea, select, input[type=text] { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; width:100%; transition:.25s ease }
button, input[type=submit] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px }
button:hover, input[type=submit]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }

.astrosup_wrap { max-width:1150px; margin:0 auto; color:#cbd5e1; font-family:'Segoe UI',Tahoma,sans-serif; padding:15px; box-sizing:border-box; text-align:center }
.astrosup_head { background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:12px; padding:16px 20px; margin-bottom:15px; backdrop-filter:blur(6px) }
.astrosup_head h2 { margin:0 0 4px; font-size:20px; color:#00e0ff; text-shadow:0 0 14px rgba(0,224,255,.5); letter-spacing:1px }
.astrosup_head .sub { font-size:11.5px; color:#94a3b8; font-style:italic }

/* Pestañas principales (Tickets / Bugs / Sugerencias) */
.astrosup_tabs { display:flex; gap:8px; flex-wrap:wrap; justify-content:center; margin-bottom:16px }
.astrosup_tab { background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:8px; padding:9px 18px; font-size:12.5px; font-weight:700; text-transform:uppercase; letter-spacing:.5px; transition:.25s ease }
.astrosup_tab .cnt { display:inline-block; background:rgba(0,224,255,.12); border:1px solid rgba(0,224,255,.4); color:#7fe3ff; border-radius:10px; padding:0 8px; margin-left:6px; font-size:11px }
.astrosup_tab:hover, .astrosup_tab.activo { border-color:rgba(0,224,255,.6); color:#fff; box-shadow:0 0 12px rgba(0,224,255,.3) }

/* Sub-navegación por estado */
.astrosup_nav { display:flex; gap:8px; flex-wrap:wrap; justify-content:center; margin-bottom:15px }
.astrosup_nav a { background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:8px; padding:7px 14px; font-size:11.5px; font-weight:700; text-transform:uppercase; letter-spacing:.5px; transition:.25s ease }
.astrosup_nav a:hover, .astrosup_nav a.activo { border-color:rgba(0,224,255,.6); color:#fff; box-shadow:0 0 12px rgba(0,224,255,.3) }

/* Tarjetas */
.astrosup_card { background:rgba(0,0,0,.3); border:1px solid rgba(0,204,255,.2); border-radius:10px; padding:14px 18px; text-align:left; margin-bottom:10px; transition:.25s ease }
.astrosup_card:hover { border-color:rgba(0,204,255,.5); box-shadow:0 0 16px rgba(0,224,255,.2) }
.astrosup_headrow { display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:6px }
.astrosup_id { color:#00ccff; font-weight:700; font-family:'Courier New',monospace; font-size:12px; white-space:nowrap }
.astrosup_titulo { color:#fff; font-size:14px; font-weight:700; flex:1; min-width:0 }
.astrosup_pill { display:inline-block; padding:3px 10px; border-radius:12px; font-size:10px; font-weight:700; text-transform:uppercase; white-space:nowrap }
.astrosup_meta { font-size:11px; color:#94a3b8; display:flex; gap:15px; flex-wrap:wrap }
.astrosup_desc { font-size:12px; line-height:1.5; margin-top:8px; color:#cbd5e1 }
.astrosup_nota { background:rgba(0,0,0,.35); border-left:3px solid #a78bfa; border-radius:8px; padding:8px 12px; font-size:11px; color:#d6c9ff; margin-top:8px }
.astrosup_acciones { display:flex; gap:8px; align-items:center; margin-top:12px; flex-wrap:wrap }
.astrosup_acciones form { display:flex; gap:6px; align-items:center; flex-wrap:wrap; margin:0 }
.astrosup_btn { background:linear-gradient(135deg,rgba(0,102,204,.9),rgba(0,153,255,.9)); color:#fff; font-size:11px; font-weight:700; padding:7px 16px; border-radius:8px; text-decoration:none; text-transform:uppercase; border:1px solid #00ccff; transition:.25s ease; cursor:pointer; display:inline-block }
.astrosup_btn:hover { box-shadow:0 0 14px rgba(0,224,255,.6); transform:translateY(-2px); color:#fff }
.astrosup_btn.verde { background:linear-gradient(135deg,rgba(30,140,60,.9),rgba(74,255,136,.85)); border-color:#7dffab }
.astrosup_btn.rojo { background:linear-gradient(135deg,rgba(180,30,80,.9),rgba(255,68,136,.85)); border-color:#ff88aa }
.astrosup_btn.gris { background:linear-gradient(135deg,rgba(51,68,85,.9),rgba(85,102,119,.9)); border-color:#667788 }
.astrosup_voto { display:inline-block; background:rgba(167,139,250,.12); border:1px solid rgba(167,139,250,.5); color:#c4b5fd; border-radius:8px; padding:4px 12px; font-size:12px; font-weight:700 }

/* Hilo de ticket */
.astrosup_hilo { display:flex; flex-direction:column; gap:10px; text-align:left }
.astrosup_hilo_msg { background:rgba(0,0,0,.3); border:1px solid rgba(0,204,255,.15); border-radius:10px; padding:12px 16px }
.astrosup_hilo_msg.admin { border-color:rgba(74,255,136,.4); background:rgba(74,255,136,.05) }
.astrosup_hilo_head { display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; font-size:11px; color:#94a3b8; margin-bottom:8px }
.astrosup_hilo_head b { color:#fff; font-size:12px }
.astrosup_hilo_texto { font-size:13px; line-height:1.55; color:#cbd5e1; word-wrap:break-word }

/* Comentarios del foro (moderación) */
.astrosup_comentario { background:rgba(0,0,0,.35); border:1px solid rgba(167,139,250,.25); border-left:3px solid #a78bfa; border-radius:8px; padding:10px 14px; margin-top:8px; text-align:left }
.astrosup_comentario .who { font-size:11px; color:#c4b5fd; font-weight:700 }
.astrosup_comentario .txt { font-size:12px; color:#cbd5e1; margin-top:4px; line-height:1.5 }

.astrosup_msg { padding:10px 16px; border-radius:10px; margin-bottom:12px; font-size:13px; font-weight:bold; text-align:center }
.astrosup_msg.success { background:rgba(102,255,153,.1); border:1px solid rgba(102,255,153,.4); color:#66ff99 }
.astrosup_msg.error { background:rgba(255,68,136,.1); border:1px solid rgba(255,68,136,.4); color:#ff4488 }
.astrosup_empty { background:rgba(0,0,0,.3); border:1px dashed rgba(0,204,255,.3); border-radius:12px; padding:35px 20px; color:#94a3b8; font-size:13px }
.astrosup_log { font-size:11px; color:#94a3b8; margin-top:6px }
details.astrosup_rech summary { color:#ff88aa; cursor:pointer; font-size:11px; font-weight:700; text-transform:uppercase }
details.astrosup_rech textarea { margin-top:8px; min-height:60px }
details.astrosup_rech button { margin-top:8px }
.astrosup_pie { margin-top:16px }
@media (max-width:720px) { .astrosup_tab { min-width:100% } }
</style>
{/literal}

{include file="overall_header.tpl"}

<div class="astrosup_wrap">

    {if $msgSuccess}<div class="astrosup_msg success">{$msgSuccess}</div>{/if}
    {if $msgError}<div class="astrosup_msg error">{$msgError}</div>{/if}

    {* ===== CABECERA + PESTAÑAS PRINCIPALES ===== *}
    <div class="astrosup_head">
        <h2>🛠️ CENTRO DE SOPORTE</h2>
        <div class="sub">Tickets (privados) · Bugs (públicos al aprobar) · Sugerencias (públicas al aprobar, con foro)</div>
    </div>

    <div class="astrosup_tabs">
        <a href="admin.php?page=support&tab=tickets" class="astrosup_tab {if $tab == 'tickets'}activo{/if}">🎫 Tickets <span class="cnt">{$countTickets} abiertos</span></a>
        <a href="admin.php?page=support&tab=bugs" class="astrosup_tab {if $tab == 'bugs'}activo{/if}">🐛 Bugs <span class="cnt">{$bugStats.pendientes} pendientes</span></a>
        <a href="admin.php?page=support&tab=sugerencias" class="astrosup_tab {if $tab == 'sugerencias'}activo{/if}">💡 Sugerencias <span class="cnt">{$sugerStats.pendientes} en revisión</span></a>
    </div>

    {* ═══════════════════════════════════════════════
       🎫 PESTAÑA TICKETS (privados: creador + admin)
       ═══════════════════════════════════════════════ *}
    {if $tab == 'tickets'}

        {if $mode == 'view'}
            {* ----- HILO DEL TICKET ----- *}
            {if $ticketHead}
                <div class="astrosup_card">
                    <div class="astrosup_headrow">
                        <span class="astrosup_id">Ticket #{$ticketID}</span>
                        <span class="astrosup_titulo">{$ticketHead.subject}</span>
                        {if $ticket_status == 0}<span class="astrosup_pill" style="background:#ffdd8822;color:#ffdd88;border:1px solid #ffdd88">🟡 Abierto</span>
                        {elseif $ticket_status == 1}<span class="astrosup_pill" style="background:#00ccff22;color:#00ccff;border:1px solid #00ccff">🔵 Respondido</span>
                        {else}<span class="astrosup_pill" style="background:#ff448822;color:#ff4488;border:1px solid #ff4488">🔴 Cerrado</span>{/if}
                    </div>
                    <div class="astrosup_meta">
                        <span>👤 {$ticketHead.username}</span>
                        {if $ticketHead.time}<span>📅 {$ticketHead.time}</span>{/if}
                    </div>
                </div>

                <div class="astrosup_hilo">
                    {foreach $answerList as $a}
                        <div class="astrosup_hilo_msg {if $a.ownerName != $ticketHead.username}admin{/if}">
                            <div class="astrosup_hilo_head">
                                <b>👤 {$a.ownerName}</b>
                                <span>🕒 {$a.time}</span>
                            </div>
                            <div class="astrosup_hilo_texto">{$a.message}</div>
                        </div>
                    {/foreach}
                </div>

                <div class="astrosup_card" style="margin-top:12px">
                    <form action="admin.php?page=support&tab=tickets&mode=send&id={$ticketID}" method="post">
                        <label style="display:block;font-size:11px;font-weight:700;color:#00e0ff;text-transform:uppercase;margin-bottom:6px">Responder al jugador</label>
                        <textarea name="message" placeholder="Escribe la respuesta del equipo..."></textarea>
                        <div class="astrosup_acciones">
                            {if $ticket_status == 2}
                                <label style="font-size:11px;color:#7dffab"><input type="checkbox" name="change_status" value="1" style="width:auto"> 🔓 Reabrir el ticket</label>
                            {else}
                                <label style="font-size:11px;color:#ff88aa"><input type="checkbox" name="change_status" value="1" style="width:auto"> 🔒 Cerrar el ticket</label>
                            {/if}
                            <button type="submit" class="astrosup_btn">📨 Enviar</button>
                            <a href="admin.php?page=support&tab=tickets" class="astrosup_btn gris">↩ Volver a la lista</a>
                        </div>
                    </form>
                </div>
            {else}
                <div class="astrosup_empty">Ese ticket no existe.</div>
            {/if}

        {else}
            {* ----- LISTA DE TICKETS ----- *}
            {if $ticketList}
                <table>
                    <tr>
                        <th>ID</th><th>Asunto</th><th>Jugador</th><th>Estado</th><th>Respuestas</th><th>Fecha</th><th></th>
                    </tr>
                    {foreach $ticketList as $t}
                        <tr>
                            <td style="color:#00ccff;font-family:'Courier New',monospace">#{$t.ticketID}</td>
                            <td style="color:#fff;font-weight:600">{$t.subject}</td>
                            <td>{$t.username}</td>
                            <td><span class="astrosup_pill" style="background:{$t.estado_info.color}22;color:{$t.estado_info.color};border:1px solid {$t.estado_info.color}">{$t.estado_info.icono} {$t.estado_info.texto}</span></td>
                            <td>{$t.answer}</td>
                            <td>{$t.time}</td>
                            <td><a href="admin.php?page=support&tab=tickets&mode=view&id={$t.ticketID}" class="astrosup_btn">Abrir</a></td>
                        </tr>
                    {/foreach}
                </table>
            {else}
                <div class="astrosup_empty">🎫 No hay tickets todavía.</div>
            {/if}
        {/if}

    {* ═══════════════════════════════════════════════
       🐛 PESTAÑA BUGS
       ═══════════════════════════════════════════════ *}
    {elseif $tab == 'bugs'}

        <div class="astrosup_nav">
            <a href="admin.php?page=support&tab=bugs&mode=pendientes" class="{if $bugMode == 'pendientes'}activo{/if}">🟡 Pendientes</a>
            <a href="admin.php?page=support&tab=bugs&mode=aceptados" class="{if $bugMode == 'aceptados'}activo{/if}">🔵 En proceso</a>
            <a href="admin.php?page=support&tab=bugs&mode=solucionados" class="{if $bugMode == 'solucionados'}activo{/if}">🟠 Solucionados</a>
            <a href="admin.php?page=support&tab=bugs&mode=historial" class="{if $bugMode == 'historial'}activo{/if}">⚫ Historial</a>
        </div>

        {if $bugMode == 'ver' && $bugReporte}
            {* ----- DETALLE DE UN BUG ----- *}
            <div class="astrosup_card">
                <div class="astrosup_headrow">
                    <span class="astrosup_id">Bug #{$bugReporte.id}</span>
                    <span class="astrosup_titulo">{$bugReporte.titulo}</span>
                    <span class="astrosup_pill" style="background:{$bugReporte.estado_info.color}22;color:{$bugReporte.estado_info.color};border:1px solid {$bugReporte.estado_info.color}">{$bugReporte.estado_info.icono} {$bugReporte.estado_info.texto}</span>
                </div>
                <div class="astrosup_meta">
                    <span>{$bugReporte.categoria_emoji} {$bugReporte.categoria_nombre}</span>
                    <span>👤 {$bugReporte.jugador}</span>
                    <span>📅 {$bugReporte.fecha_creacion|date_format:"%d/%m/%Y %H:%M"}</span>
                    <span>⚡ Prioridad: {$bugReporte.prioridad}</span>
                </div>
                <div class="astrosup_desc">{$bugReporte.descripcion}</div>
                {if $bugReporte.respuesta_admin}
                    <div class="astrosup_nota">💬 Respuesta del admin: {$bugReporte.respuesta_admin}</div>
                {/if}
                {if $bugReporte.motivo_cancelacion}
                    <div class="astrosup_nota">✖ Motivo de cancelación: {$bugReporte.motivo_cancelacion}</div>
                {/if}
                {if $bugLog}
                    <div class="astrosup_log">
                        📜 Historial:
                        {foreach $bugLog as $l}
                            <div>• [{$l.fecha|date_format:"%d/%m/%Y %H:%M"}] {$l.accion}{if $l.detalle} — {$l.detalle}{/if}{if $l.admin_name} ({$l.admin_name}){/if}</div>
                        {/foreach}
                    </div>
                {/if}
                <div class="astrosup_acciones">
                    {if $bugReporte.estado == 'pendiente'}
                        <form method="post" action="admin.php?page=support&tab=bugs&mode=pendientes">
                            <input type="hidden" name="action" value="aceptar">
                            <input type="hidden" name="report_id" value="{$bugReporte.id}">
                            <button type="submit" class="astrosup_btn">✔ Aceptar (lo hace público)</button>
                        </form>
                        <details class="astrosup_rech">
                            <summary>✖ Cancelar (motivo)</summary>
                            <form method="post" action="admin.php?page=support&tab=bugs&mode=pendientes">
                                <input type="hidden" name="action" value="cancelar">
                                <input type="hidden" name="report_id" value="{$bugReporte.id}">
                                <textarea name="motivo" placeholder="Motivo (mínimo 5 caracteres, lo ve el jugador)"></textarea>
                                <button type="submit" class="astrosup_btn rojo">Cancelar</button>
                            </form>
                        </details>
                    {elseif $bugReporte.estado == 'aceptado'}
                        <form method="post" action="admin.php?page=support&tab=bugs&mode=aceptados">
                            <input type="hidden" name="action" value="solucionar">
                            <input type="hidden" name="report_id" value="{$bugReporte.id}">
                            <button type="submit" class="astrosup_btn verde">🛠️ Marcar solucionado</button>
                        </form>
                        <details class="astrosup_rech">
                            <summary>✖ Cancelar ahora (motivo)</summary>
                            <form method="post" action="admin.php?page=support&tab=bugs&mode=aceptados">
                                <input type="hidden" name="action" value="cancelar">
                                <input type="hidden" name="report_id" value="{$bugReporte.id}">
                                <textarea name="motivo" placeholder="Motivo"></textarea>
                                <button type="submit" class="astrosup_btn rojo">Cancelar</button>
                            </form>
                        </details>
                    {elseif $bugReporte.estado == 'solucionado'}
                        <form method="post" action="admin.php?page=support&tab=bugs&mode=solucionados">
                            <input type="hidden" name="action" value="borrar">
                            <input type="hidden" name="report_id" value="{$bugReporte.id}">
                            <button type="submit" class="astrosup_btn rojo">🗑 Borrar (update aplicado)</button>
                        </form>
                    {/if}
                    <a href="admin.php?page=support&tab=bugs&mode={$bugMode}" class="astrosup_btn gris">↩ Volver</a>
                </div>
            </div>
        {else}
            {* ----- LISTAS DE BUGS ----- *}
            {if $bugReportes}
                {foreach $bugReportes as $r}
                    <div class="astrosup_card">
                        <div class="astrosup_headrow">
                            <span class="astrosup_id">Bug #{$r.id}</span>
                            <span class="astrosup_titulo">{$r.titulo}</span>
                            <span class="astrosup_pill" style="background:{$r.estado_info.color}22;color:{$r.estado_info.color};border:1px solid {$r.estado_info.color}">{$r.estado_info.icono} {$r.estado_info.texto}</span>
                        </div>
                        <div class="astrosup_meta">
                            <span>{$r.categoria_emoji} {$r.categoria_nombre}</span>
                            <span>👤 {$r.jugador}</span>
                            <span>📅 {$r.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                            <span>⚡ {$r.prioridad}</span>
                        </div>
                        <div class="astrosup_desc">{$r.descripcion}</div>
                        <div class="astrosup_acciones">
                            {if $r.estado == 'pendiente'}
                                <form method="post" action="admin.php?page=support&tab=bugs&mode=pendientes">
                                    <input type="hidden" name="action" value="aceptar">
                                    <input type="hidden" name="report_id" value="{$r.id}">
                                    <button type="submit" class="astrosup_btn">✔ Aceptar</button>
                                </form>
                                <details class="astrosup_rech">
                                    <summary>✖ Cancelar</summary>
                                    <form method="post" action="admin.php?page=support&tab=bugs&mode=pendientes">
                                        <input type="hidden" name="action" value="cancelar">
                                        <input type="hidden" name="report_id" value="{$r.id}">
                                        <textarea name="motivo" placeholder="Motivo (lo ve el jugador)"></textarea>
                                        <button type="submit" class="astrosup_btn rojo">Cancelar</button>
                                    </form>
                                </details>
                            {elseif $r.estado == 'aceptado'}
                                <form method="post" action="admin.php?page=support&tab=bugs&mode=aceptados">
                                    <input type="hidden" name="action" value="solucionar">
                                    <input type="hidden" name="report_id" value="{$r.id}">
                                    <button type="submit" class="astrosup_btn verde">🛠️ Solucionado</button>
                                </form>
                                <details class="astrosup_rech">
                                    <summary>✖ Cancelar</summary>
                                    <form method="post" action="admin.php?page=support&tab=bugs&mode=aceptados">
                                        <input type="hidden" name="action" value="cancelar">
                                        <input type="hidden" name="report_id" value="{$r.id}">
                                        <textarea name="motivo" placeholder="Motivo"></textarea>
                                        <button type="submit" class="astrosup_btn rojo">Cancelar</button>
                                    </form>
                                </details>
                            {elseif $r.estado == 'solucionado'}
                                <form method="post" action="admin.php?page=support&tab=bugs&mode=solucionados">
                                    <input type="hidden" name="action" value="borrar">
                                    <input type="hidden" name="report_id" value="{$r.id}">
                                    <button type="submit" class="astrosup_btn rojo">🗑 Borrar</button>
                                </form>
                            {/if}
                            <a href="admin.php?page=support&tab=bugs&mode=ver&id={$r.id}" class="astrosup_btn gris">Ver detalle</a>
                        </div>
                    </div>
                {/foreach}
            {else}
                <div class="astrosup_empty">🐛 No hay bugs en esta categoría.</div>
            {/if}
        {/if}

    {* ═══════════════════════════════════════════════
       💡 PESTAÑA SUGERENCIAS (+ foro)
       ═══════════════════════════════════════════════ *}
    {else}

        <div class="astrosup_nav">
            <a href="admin.php?page=support&tab=sugerencias&mode=pendientes" class="{if $sugerMode == 'pendientes'}activo{/if}">🟡 En revisión</a>
            <a href="admin.php?page=support&tab=sugerencias&mode=aceptadas" class="{if $sugerMode == 'aceptadas'}activo{/if}">🔵 Aprobadas (públicas)</a>
            <a href="admin.php?page=support&tab=sugerencias&mode=implementadas" class="{if $sugerMode == 'implementadas'}activo{/if}">🟢 Implementadas</a>
            <a href="admin.php?page=support&tab=sugerencias&mode=rechazadas" class="{if $sugerMode == 'rechazadas'}activo{/if}">🔴 Rechazadas</a>
        </div>

        {if $sugerMode == 'ver' && $sugerencia}
            {* ----- DETALLE + FORO ----- *}
            <div class="astrosup_card">
                <div class="astrosup_headrow">
                    <span class="astrosup_id">Sugerencia #{$sugerencia.id}</span>
                    <span class="astrosup_titulo">{$sugerencia.titulo}</span>
                    <span class="astrosup_pill" style="background:{$sugerencia.estado_info.color}22;color:{$sugerencia.estado_info.color};border:1px solid {$sugerencia.estado_info.color}">{$sugerencia.estado_info.icono} {$sugerencia.estado_info.texto}</span>
                </div>
                <div class="astrosup_meta">
                    <span>👤 {$sugerencia.autor}</span>
                    <span>▲ {$sugerencia.votos} votos</span>
                    <span>📅 {$sugerencia.fecha_creacion|date_format:"%d/%m/%Y %H:%M"}</span>
                </div>
                <div class="astrosup_desc">{$sugerencia.descripcion}</div>
                {if $sugerencia.nota_admin}
                    <div class="astrosup_nota">💬 Nota del equipo: {$sugerencia.nota_admin} {if $sugerencia.admin_nombre}({$sugerencia.admin_nombre}){/if}</div>
                {/if}

                {if $sugerComentarios}
                    <div style="margin-top:12px;font-size:12px;font-weight:700;color:#c4b5fd;text-transform:uppercase">💬 Foro — {$sugerComentarios|count} comentario{if $sugerComentarios|count != 1}s{/if}</div>
                    {foreach $sugerComentarios as $c}
                        <div class="astrosup_comentario">
                            <div class="who">👤 {$c.autor} · <span style="color:#94a3b8;font-weight:400">{$c.fecha_fmt}</span></div>
                            <div class="txt">{$c.comentario}</div>
                            <div class="astrosup_acciones">
                                <form method="post" action="admin.php?page=support&tab=sugerencias&mode=borrarComentario&id={$sugerencia.id}">
                                    <input type="hidden" name="comentario_id" value="{$c.id}">
                                    <button type="submit" class="astrosup_btn rojo">🗑 Borrar comentario</button>
                                </form>
                            </div>
                        </div>
                    {/foreach}
                {else}
                    <div class="astrosup_comentario" style="border-color:rgba(0,204,255,.2);border-left-color:#00ccff">
                        <div class="txt" style="color:#94a3b8">Sin comentarios todavía en el foro.</div>
                    </div>
                {/if}

                <div class="astrosup_acciones">
                    {if $sugerencia.estado == 'pendiente'}
                        <form method="post" action="admin.php?page=support&tab=sugerencias&mode=aceptar">
                            <input type="hidden" name="id" value="{$sugerencia.id}">
                            <button type="submit" class="astrosup_btn">✔ Aprobar (la hace pública)</button>
                        </form>
                        <details class="astrosup_rech">
                            <summary>✖ Rechazar (motivo)</summary>
                            <form method="post" action="admin.php?page=support&tab=sugerencias&mode=rechazar">
                                <input type="hidden" name="id" value="{$sugerencia.id}">
                                <textarea name="nota" placeholder="Motivo del rechazo (mínimo 5 caracteres, lo ve el jugador)"></textarea>
                                <button type="submit" class="astrosup_btn rojo">Rechazar</button>
                            </form>
                        </details>
                    {elseif $sugerencia.estado == 'aceptada'}
                        <form method="post" action="admin.php?page=support&tab=sugerencias&mode=implementar">
                            <input type="hidden" name="id" value="{$sugerencia.id}">
                            <input type="text" name="nota" placeholder="Nota opcional al implementar" style="max-width:300px;width:auto;flex:1">
                            <button type="submit" class="astrosup_btn verde">🚀 Marcar implementada</button>
                        </form>
                        <details class="astrosup_rech">
                            <summary>✖ Rechazar ahora (motivo)</summary>
                            <form method="post" action="admin.php?page=support&tab=sugerencias&mode=rechazar">
                                <input type="hidden" name="id" value="{$sugerencia.id}">
                                <textarea name="nota" placeholder="Motivo del rechazo"></textarea>
                                <button type="submit" class="astrosup_btn rojo">Rechazar</button>
                            </form>
                        </details>
                    {/if}
                    <a href="admin.php?page=support&tab=sugerencias&mode={$sugerMode}" class="astrosup_btn gris">↩ Volver</a>
                </div>
                {if $sugerLog}
                    <div class="astrosup_log">
                        📜 Historial:
                        {foreach $sugerLog as $l}
                            <div>• [{$l.fecha|date_format:"%d/%m/%Y %H:%M"}] {$l.accion}{if $l.detalle} — {$l.detalle}{/if}{if $l.admin_name} ({$l.admin_name}){elseif $l.user_name} ({$l.user_name}){/if}</div>
                        {/foreach}
                    </div>
                {/if}
            </div>
        {else}
            {* ----- LISTAS DE SUGERENCIAS ----- *}
            {if $sugerenciasList}
                {foreach $sugerenciasList as $s}
                    <div class="astrosup_card">
                        <div class="astrosup_headrow">
                            <span class="astrosup_id">Sugerencia #{$s.id}</span>
                            <span class="astrosup_titulo">{$s.titulo}</span>
                            <span class="astrosup_pill" style="background:{$s.estado_info.color}22;color:{$s.estado_info.color};border:1px solid {$s.estado_info.color}">{$s.estado_info.icono} {$s.estado_info.texto}</span>
                        </div>
                        <div class="astrosup_meta">
                            <span>👤 {$s.autor}</span>
                            <span>▲ {$s.votos} votos</span>
                            <span>📅 {$s.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                        </div>
                        <div class="astrosup_desc">{$s.descripcion}</div>
                        {if $s.nota_admin && ($s.estado == 'rechazada' || $s.estado == 'implementada')}
                            <div class="astrosup_nota">💬 {$s.nota_admin} {if $s.admin_nombre}({$s.admin_nombre}){/if}</div>
                        {/if}
                        <div class="astrosup_acciones">
                            <span class="astrosup_voto">▲ {$s.votos}</span>
                            {if $s.estado == 'pendiente'}
                                <form method="post" action="admin.php?page=support&tab=sugerencias&mode=aceptar">
                                    <input type="hidden" name="id" value="{$s.id}">
                                    <button type="submit" class="astrosup_btn">✔ Aprobar</button>
                                </form>
                            {elseif $s.estado == 'aceptada'}
                                <form method="post" action="admin.php?page=support&tab=sugerencias&mode=implementar">
                                    <input type="hidden" name="id" value="{$s.id}">
                                    <button type="submit" class="astrosup_btn verde">🚀 Implementada</button>
                                </form>
                            {/if}
                            {if $s.estado == 'pendiente' || $s.estado == 'aceptada'}
                                <details class="astrosup_rech">
                                    <summary>✖ Rechazar</summary>
                                    <form method="post" action="admin.php?page=support&tab=sugerencias&mode=rechazar">
                                        <input type="hidden" name="id" value="{$s.id}">
                                        <textarea name="nota" placeholder="Motivo (lo ve el jugador)"></textarea>
                                        <button type="submit" class="astrosup_btn rojo">Rechazar</button>
                                    </form>
                                </details>
                            {/if}
                            <a href="admin.php?page=support&tab=sugerencias&mode=ver&id={$s.id}" class="astrosup_btn gris">Ver detalle + foro</a>
                        </div>
                    </div>
                {/foreach}
            {else}
                <div class="astrosup_empty">💡 No hay sugerencias en esta categoría.</div>
            {/if}
        {/if}
    {/if}

    <div class="astrosup_pie">
        <a href="admin.php?page=support" class="astrosup_btn gris">↩ Volver a Tickets</a>
    </div>

</div>

{include file="overall_footer.tpl"}
