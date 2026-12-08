{include file="overall_header.tpl"}

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<style>
.wcfg_wrap { max-width: 1180px; margin: 0 auto; padding: 12px; color: #cdd8e6; font-family: "Segoe UI", Arial, sans-serif; }
.wcfg_tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
.wcfg_tab { padding: 7px 14px; border-radius: 9px; font-size: 12.5px; font-weight: 700; text-decoration: none;
  color: #bfe4ff; background: rgba(14,30,56,.85); border: 1px solid rgba(94,180,255,.35); }
.wcfg_tab.on { background: rgba(40,130,210,.4); border-color: rgba(140,220,255,.8); box-shadow: 0 0 10px rgba(80,180,255,.4); }
.wcfg_grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.wcfg_grid3 { display: grid; grid-template-columns: repeat(auto-fill, minmax(90px, 1fr)); gap: 10px; }
.wcfg_row { margin-bottom: 10px; }
.wcfg_row label { display: block; font-size: 12px; color: #9fb8d4; margin-bottom: 3px; }
.wcfg_input, .wcfg_select { width: 100%; box-sizing: border-box; padding: 8px 10px; border-radius: 8px;
  border: 1px solid rgba(94,180,255,.4); background: rgba(6,14,28,.85); color: #eaf6ff; font-size: 13px; }
.wcfg_btn { display: inline-block; padding: 8px 16px; border-radius: 9px; font-weight: 700; font-size: 13px;
  cursor: pointer; border: 1px solid rgba(110,210,255,.65); color: #eaf6ff; text-decoration: none;
  background: linear-gradient(180deg, rgba(40,130,210,.55), rgba(20,70,130,.65)); }
.wcfg_btn.gold { border-color: rgba(255,215,110,.7); background: linear-gradient(180deg, rgba(190,140,30,.6), rgba(120,80,15,.7)); color: #fff4d0; }
.wcfg_btn.danger { border-color: rgba(255,120,120,.6); background: linear-gradient(180deg, rgba(190,50,50,.55), rgba(110,25,25,.65)); }
.wcfg_btn.small { padding: 4px 10px; font-size: 12px; }
.wcfg_msg { padding: 9px 13px; border-radius: 9px; background: rgba(30,120,70,.2); border: 1px solid rgba(70,230,140,.5); color: #b6ffdb; margin-bottom: 12px; font-size: 13px; }
.wcfg_state { padding: 9px 13px; border-radius: 9px; border: 1px solid rgba(94,180,255,.35); background: rgba(14,30,56,.8); font-size: 13px; margin-bottom: 12px; }
@media (max-width: 768px) {
  .wcfg_grid2 { grid-template-columns: 1fr; }
  .wcfg_wrap { padding: 8px; }
  .wcfg_tab { padding: 6px 10px; font-size: 11.5px; }
}
</style>

<div class="wcfg_wrap">

  <div class="w3d-season">
    <h1><i class="fas fa-sliders-h"></i> Admin WAR — Configuración</h1>
    <a class="w3d-btn small" href="admin.php?page=war"><i class="fas fa-crosshairs"></i> Panel de batallas</a>
    <a class="w3d-btn small violet" href="admin.php?page=module"><i class="fas fa-puzzle-piece"></i> Módulos</a>
  </div>

  {if $wcfg_msg}<div class="wcfg_msg"><i class="fas fa-check-circle"></i> {$wcfg_msg}</div>{/if}

  <div class="wcfg_tabs">
    <a class="wcfg_tab {if $wcfg_tab == 'temporada'}on{/if}" href="admin.php?page=warconfig&amp;tab=temporada">Temporada</a>
    <a class="wcfg_tab {if $wcfg_tab == 'canje'}on{/if}" href="admin.php?page=warconfig&amp;tab=canje">Canje NTX-20</a>
    <a class="wcfg_tab {if $wcfg_tab == 'reglas'}on{/if}" href="admin.php?page=warconfig&amp;tab=reglas">Reglas y puntos</a>
    <a class="wcfg_tab {if $wcfg_tab == 'inscripcion'}on{/if}" href="admin.php?page=warconfig&amp;tab=inscripcion">Inscripción</a>
    <a class="wcfg_tab {if $wcfg_tab == 'tienda'}on{/if}" href="admin.php?page=warconfig&amp;tab=tienda">Tienda WAR</a>
    <a class="wcfg_tab {if $wcfg_tab == 'emblemas'}on{/if}" href="admin.php?page=warconfig&amp;tab=emblemas">Emblemas</a>
    <a class="wcfg_tab {if $wcfg_tab == 'logs'}on{/if}" href="admin.php?page=warconfig&amp;tab=logs">Logs</a>
  </div>

  {* ══════════ TAB: TEMPORADA ══════════ *}
  {if $wcfg_tab == 'temporada'}
  <div class="w3d-panel">
    <h3>Estado actual</h3>
    <div class="wcfg_state">
      Estado: <b>{$wcfg_season.estado}</b>
      {if $wcfg_season.pausada}<span class="w3d-chip paused">PAUSADA</span>{/if}
      &nbsp;|&nbsp; Nombre: <b>{if $wcfg_season.nombre_temporada}{$wcfg_season.nombre_temporada}{else}—{/if}</b>
      &nbsp;|&nbsp; Duración configurada: <b>{$wcfg_season.duracion_horas} h</b>
      {if $wcfg_season.fecha_fin && $wcfg_season.estado == 'activa'}
      &nbsp;|&nbsp; Termina: <b>{$wcfg_season.fecha_fin|date_format:"%d/%m/%Y %H:%M"}</b>
      {/if}
    </div>

    <div class="wcfg_grid2">
      <div>
        <h3><i class="fas fa-plus-circle"></i> Crear temporada</h3>
        <p class="w3d-note">El nombre y el tiempo de la temporada los defines tú manualmente (máximo 840 h = 35 días).</p>
        <form method="post" action="admin.php?page=warconfig&amp;tab=temporada&amp;mode=create">
          <div class="wcfg_row"><label>Nombre de la guerra/temporada</label>
            <input class="wcfg_input" type="text" name="nombre" value="{$wcfg_season.nombre_temporada}" placeholder="Temporada I · Guerra de Clanes"></div>
          <div class="wcfg_row"><label>Duración de la temporada en horas (manual)</label>
            <input class="wcfg_input" type="number" name="horas" value="{$wcfg_season.duracion_horas|default:168}" min="1" max="840"></div>
          <div class="wcfg_row"><label>Duración de cada batalla (horas)</label>
            <input class="wcfg_input" type="number" name="dur_batalla" value="{$wcfg_season.duracion_batalla_horas|default:7}" min="1" max="168"></div>
          <div class="wcfg_row"><label>Cooldown entre guerras por alianza (horas)</label>
            <input class="wcfg_input" type="number" name="cooldown" value="{$wcfg_season.cooldown_horas|default:7}" min="0" max="168"></div>
          <button class="wcfg_btn gold" type="submit"><i class="fas fa-play"></i> Crear y activar temporada</button>
        </form>
      </div>
      <div>
        <h3><i class="fas fa-pause-circle"></i> Pausar / cerrar</h3>
        <p class="w3d-note">Al pausar con fecha, la temporada se reanuda sola y la fecha de fin se desplaza para no perder tiempo.</p>
        <form method="post" action="admin.php?page=warconfig&amp;tab=temporada&amp;mode=pause_until">
          <div class="wcfg_row"><label>Pausar hasta (fecha y hora, ej: 2026-01-31 20:00)</label>
            <input class="wcfg_input" type="text" name="pausa_hasta" placeholder="2026-01-31 20:00"></div>
          <button class="wcfg_btn" type="submit"><i class="fas fa-pause"></i> Pausar hasta esa fecha</button>
        </form>
        <form method="post" action="admin.php?page=warconfig&amp;tab=temporada&amp;mode=pause" style="margin-top:8px;">
          <button class="wcfg_btn small" type="submit">Pausar indefinidamente</button>
        </form>
        <form method="post" action="admin.php?page=warconfig&amp;tab=temporada&amp;mode=resume" style="margin-top:8px;">
          <button class="wcfg_btn small" type="submit"><i class="fas fa-undo"></i> Reanudar ahora</button>
        </form>
        <form method="post" action="admin.php?page=warconfig&amp;tab=temporada&amp;mode=close" style="margin-top:12px;">
          <button class="wcfg_btn danger" type="submit" onclick="return confirm('¿Cerrar la temporada? Se abre la ventana de canje.');"><i class="fas fa-stop"></i> Cerrar temporada</button>
        </form>
      </div>
    </div>
  </div>
  {/if}

  {* ══════════ TAB: CANJE ══════════ *}
  {if $wcfg_tab == 'canje'}
  <div class="w3d-panel violet">
    <h3><i class="fas fa-coins"></i> Ventana de canje (Puntos War <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> NTX-20)</h3>
    <p class="w3d-note">
      El botón de canje de los jugadores <b>solo se ve cuando la temporada termina</b>
      y desaparece automáticamente al pasar la ventana o al empezar otra temporada.
      El NTX-20 se reparte en proporción a los Puntos War y se entrega como <b>retirable</b>.
    </p>
    <div class="wcfg_state">
      Ventana: {if $wcfg_canje_disp}<span class="w3d-chip on">ABIERTA</span> — cierra en {$wcfg_canje_left}s
      {else}<span class="w3d-chip off">CERRADA</span>{/if}
      &nbsp;|&nbsp; Días configurados: <b>{$wcfg_season.canje_dias|default:3}</b>
      &nbsp;|&nbsp; Canjeado hasta ahora: <b>{$wcfg_canjes_res.total_canjeado} NTX-20</b> por {$wcfg_canjes_res.jugadores} jugador(es)
    </div>
    <div class="wcfg_grid2">
      <div>
        <h3>Configuración</h3>
        <form method="post" action="admin.php?page=warconfig&amp;tab=canje&amp;mode=canje_save">
          <div class="wcfg_row"><label>Días de canje tras terminar la temporada (default 3)</label>
            <input class="wcfg_input" type="number" name="canje_dias" value="{$wcfg_season.canje_dias|default:3}" min="1" max="30"></div>
          <div class="wcfg_row"><label>Pool de NTX-20 para canjear en esta temporada</label>
            <input class="wcfg_input" type="number" name="pool_ntx20" value="{$wcfg_season.pool_ntx20|default:0}" min="0"></div>
          <button class="wcfg_btn gold" type="submit"><i class="fas fa-save"></i> Guardar canje</button>
        </form>
      </div>
      <div>
        <h3>Acciones rápidas</h3>
        <form method="post" action="admin.php?page=warconfig&amp;tab=canje&amp;mode=canje_extend">
          <div class="wcfg_row"><label>Ampliar la ventana N días más</label>
            <input class="wcfg_input" type="number" name="dias" value="3" min="1" max="30"></div>
          <button class="wcfg_btn" type="submit"><i class="fas fa-plus"></i> Ampliar canje</button>
        </form>
        <form method="post" action="admin.php?page=warconfig&amp;tab=canje&amp;mode=canje_close" style="margin-top:10px;">
          <button class="wcfg_btn danger" type="submit"><i class="fas fa-times"></i> Cerrar canje ahora</button>
        </form>
      </div>
    </div>
  </div>
  {/if}

  {* ══════════ TAB: REGLAS ══════════ *}
  {if $wcfg_tab == 'reglas'}
  <div class="w3d-panel">
    <h3><i class="fas fa-balance-scale"></i> Reglas de puntos y reparto (D1 + resultado escalonado)</h3>
    <form method="post" action="admin.php?page=warconfig&amp;tab=reglas&amp;mode=reglas_save">
      <div class="wcfg_grid2">
        <div>
          <div class="wcfg_row"><label>Multiplicador VICTORIA (%)</label>
            <input class="wcfg_input" type="number" name="mult_victoria" value="{$wcfg_season.multiplicador_victoria|default:100}" min="0" max="500"></div>
          <div class="wcfg_row"><label>Multiplicador EMPATE (%)</label>
            <input class="wcfg_input" type="number" name="mult_empate" value="{$wcfg_season.multiplicador_empate|default:50}" min="0" max="500"></div>
          <div class="wcfg_row"><label>Multiplicador DERROTA (%)</label>
            <input class="wcfg_input" type="number" name="mult_derrota" value="{$wcfg_season.multiplicador_derrota|default:25}" min="0" max="500"></div>
          <div class="wcfg_row"><label>Monedas de Guerra por cada 100 Puntos War (%)</label>
            <input class="wcfg_input" type="number" name="factor_monedas" value="{$wcfg_season.factor_monedas|default:50}" min="0" max="200"></div>
        </div>
        <div>
          <div class="wcfg_row"><label>Base de participación (puntos para todos los que envían)</label>
            <input class="wcfg_input" type="number" name="base_participacion" value="{$wcfg_season.base_participacion|default:2}" min="0" max="50"></div>
          <div class="wcfg_row"><label>Máximo de Puntos War por jugador y batalla</label>
            <input class="wcfg_input" type="number" name="max_puntos_guerra" value="{$wcfg_season.max_puntos_guerra|default:20}" min="1" max="1000"></div>
          <div class="wcfg_row"><label>Probabilidad de Cartas de Héroe al terminar guerra (%)</label>
            <input class="wcfg_input" type="number" name="prob_cartas" value="{$wcfg_season.prob_cartas|default:10}" min="0" max="100"></div>
          <div class="wcfg_row"><label>Tope total de bonos WAR por bando (%)</label>
            <input class="wcfg_input" type="number" name="tope_bonos" value="{$wcfg_season.tope_bonos|default:15}" min="0" max="100"></div>
          <div class="wcfg_row"><label>Máximo de declarantes designados por el líder</label>
            <input class="wcfg_input" type="number" name="declarantes_max" value="{$wcfg_season.declarantes_max|default:2}" min="0" max="10"></div>
        </div>
      </div>
      <button class="wcfg_btn gold" type="submit"><i class="fas fa-save"></i> Guardar reglas</button>
    </form>
  </div>
  {/if}

  {* ══════════ TAB: INSCRIPCION ══════════ *}
  {if $wcfg_tab == 'inscripcion'}
  <div class="w3d-panel violet">
    <h3><i class="fas fa-ticket-alt"></i> Inscripción de la temporada (gratis por defecto)</h3>
    <p class="w3d-note">
      Por decisión del propietario la inscripción es <b>GRATIS por defecto</b>.
      Si quieres, fija aquí un pago por alianza al declarar guerra — se define antes de abrir
      la temporada y se aplica al pulsar "Declarar".
    </p>
    <form method="post" action="admin.php?page=warconfig&amp;tab=inscripcion&amp;mode=inscripcion_save">
      <div class="wcfg_row"><label>Modo de inscripción</label>
        <select class="wcfg_select" name="inscripcion_modo">
          <option value="gratis" {if $wcfg_season.inscripcion_modo == 'gratis'}selected{/if}>GRATIS (por defecto)</option>
          <option value="recursos" {if $wcfg_season.inscripcion_modo == 'recursos'}selected{/if}>Recursos</option>
          <option value="ntx20" {if $wcfg_season.inscripcion_modo == 'ntx20'}selected{/if}>NTX-20</option>
        </select></div>
      <div class="wcfg_row"><label>Recurso (si el modo es "Recursos")</label>
        <select class="wcfg_select" name="inscripcion_recurso">
          <option value="metal" {if $wcfg_season.inscripcion_recurso == 'metal'}selected{/if}>Metal</option>
          <option value="crystal" {if $wcfg_season.inscripcion_recurso == 'crystal'}selected{/if}>Cristal</option>
          <option value="deuterium" {if $wcfg_season.inscripcion_recurso == 'deuterium'}selected{/if}>Deuterio</option>
        </select></div>
      <div class="wcfg_row"><label>Monto por alianza</label>
        <input class="wcfg_input" type="number" name="inscripcion_monto" value="{$wcfg_season.inscripcion_monto|default:0}" min="0"></div>
      <button class="wcfg_btn gold" type="submit"><i class="fas fa-save"></i> Guardar inscripción</button>
    </form>
  </div>
  {/if}

  {* ══════════ TAB: TIENDA ══════════ *}
  {if $wcfg_tab == 'tienda'}
  <div class="w3d-panel">
    <h3><i class="fas fa-shopping-cart"></i> Tienda de Guerra WAR (precios en Monedas de Guerra)</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead><tr><th>Artículo</th><th>Tipo</th><th>Precio</th><th>Activo</th><th>Acciones</th></tr></thead>
        <tbody>
          {foreach $wcfg_shop_items as $it}
          <tr>
            <td>{$it.nombre}</td>
            <td>{$it.tipo}</td>
            <td>{$it.precio}</td>
            <td>{if $it.activo}<span class="w3d-chip on">SÍ</span>{else}<span class="w3d-chip off">NO</span>{/if}</td>
            <td>
              <a class="wcfg_btn small" href="admin.php?page=warconfig&amp;tab=tienda&amp;edit={$it.id}">Editar</a>
              <a class="wcfg_btn small violet" href="admin.php?page=warconfig&amp;tab=tienda&amp;mode=shop_toggle&amp;shop_id={$it.id}">{if $it.activo}Desactivar{else}Activar{/if}</a>
              <a class="wcfg_btn small danger" href="admin.php?page=warconfig&amp;tab=tienda&amp;mode=shop_delete&amp;shop_id={$it.id}" onclick="return confirm('¿Eliminar este artículo?');">Borrar</a>
            </td>
          </tr>
          {/foreach}
        </tbody>
      </table>
    </div>

    <h3 style="margin-top:18px;"><i class="fas fa-edit"></i> Crear / editar artículo</h3>
    {assign var=editItem value=null}
    {foreach $wcfg_shop_items as $it}{if $it.id == $smarty.get.edit|default:0}{assign var=editItem value=$it}{/if}{/foreach}
    <form method="post" action="admin.php?page=warconfig&amp;tab=tienda&amp;mode=shop_save">
      <input type="hidden" name="shop_id" value="{if $editItem}{$editItem.id}{else}0{/if}">
      <div class="wcfg_grid2">
        <div>
          <div class="wcfg_row"><label>Nombre</label>
            <input class="wcfg_input" type="text" name="shop_nombre" value="{if $editItem}{$editItem.nombre}{/if}"></div>
          <div class="wcfg_row"><label>Descripción</label>
            <input class="wcfg_input" type="text" name="shop_desc" value="{if $editItem}{$editItem.descripcion}{/if}"></div>
          <div class="wcfg_row"><label>Tipo</label>
            <select class="wcfg_select" name="shop_tipo">
              {foreach ['escudo','potenciador','cofre_alianza','lote_naves','contenedor','cofre'] as $t}
              <option value="{$t}" {if $editItem && $editItem.tipo == $t}selected{/if}>{$t}</option>
              {/foreach}
            </select></div>
          <div class="wcfg_row"><label>item_id (horas del escudo, clave del contenedor o columna de nave)</label>
            <input class="wcfg_input" type="text" name="shop_item_id" value="{if $editItem}{$editItem.item_id}{/if}"></div>
        </div>
        <div>
          <div class="wcfg_row"><label>Cantidad</label>
            <input class="wcfg_input" type="number" name="shop_cantidad" value="{if $editItem}{$editItem.cantidad}{else}1{/if}" min="1"></div>
          <div class="wcfg_row"><label>Valor (bono % del potenciador, etc.)</label>
            <input class="wcfg_input" type="number" name="shop_valor" value="{if $editItem}{$editItem.valor}{else}0{/if}" min="0"></div>
          <div class="wcfg_row"><label>Precio en Monedas de Guerra</label>
            <input class="wcfg_input" type="number" name="shop_precio" value="{if $editItem}{$editItem.precio}{else}100{/if}" min="0"></div>
          <div class="wcfg_row"><label>Orden</label>
            <input class="wcfg_input" type="number" name="shop_orden" value="{if $editItem}{$editItem.orden}{else}0{/if}" min="0"></div>
          <div class="wcfg_row"><label>Activo</label>
            <select class="wcfg_select" name="shop_activo">
              <option value="1" {if !$editItem || $editItem.activo}selected{/if}>Sí</option>
              <option value="0" {if $editItem && !$editItem.activo}selected{/if}>No</option>
            </select></div>
        </div>
      </div>
      <button class="wcfg_btn gold" type="submit"><i class="fas fa-save"></i> Guardar artículo</button>
    </form>
  </div>
  {/if}

  {* ══════════ TAB: EMBLEMAS ══════════ *}
  {if $wcfg_tab == 'emblemas'}
  <div class="w3d-panel violet">
    <h3><i class="fas fa-shield-alt"></i> Catálogo de emblemas 3D (el líder elige uno al inicio de la temporada)</h3>
    <div class="wcfg_grid3">
      {foreach $wcfg_emblems as $e}
      <div class="w3d-chest" style="padding:8px;">
        <img src="{$e.url}" style="width:64px;height:auto;filter:drop-shadow(0 5px 8px rgba(0,0,0,.6));" alt="Emblema {$e.emblema_id}">
        <div class="w3d-note">#{$e.emblema_id}</div>
      </div>
      {/foreach}
    </div>
    <p class="w3d-note" style="margin-top:10px;">
      Los archivos SVG están en <b>styles/theme/gow/war/emblemas/</b> — puedes reemplazarlos por tus propios diseños manteniendo el nombre.
    </p>
  </div>
  {/if}

  {* ══════════ TAB: LOGS ══════════ *}
  {if $wcfg_tab == 'logs'}
  <div class="w3d-panel">
    <h3><i class="fas fa-clipboard-list"></i> Últimas 50 acciones del sistema WAR</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead><tr><th>Fecha</th><th>Usuario</th><th>Batalla</th><th>Acción</th><th>Detalle</th></tr></thead>
        <tbody>
          {foreach $wcfg_logs as $l}
          <tr>
            <td>{$l.fecha|date_format:"%d/%m %H:%M"}</td>
            <td>{$l.user_id}</td>
            <td>{if $l.battle_id}#{$l.battle_id}{else}—{/if}</td>
            <td>{$l.accion}</td>
            <td>{$l.detalle}</td>
          </tr>
          {/foreach}
          {if empty($wcfg_logs)}
          <tr><td colspan="5">Sin registros todavía.</td></tr>
          {/if}
        </tbody>
      </table>
    </div>
  </div>
  {/if}

</div>
{include file="overall_footer.tpl"}
