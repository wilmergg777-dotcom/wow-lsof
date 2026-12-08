{block name="title" prepend}{$LNG.lm_overview}{/block}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.overview.actions.tpl === *}
{* === FIX v2.4.29: el CSS "móvil" del tema ocultaba .left (display:none !important) DENTRO del
     iframe de este popup, porque el iframe mide 460px y activa el @media(max-width:768px).
     Los campos tenian class="left" y por eso NO SE VIAN (Nombre Nuevo / Contraseña).
     Se quita class="left" de ambos campos y se fuerza su visibilidad. === *}
{literal}
<style>
/* === ASTROIO v3.0 === */
#content h1, #content h2, #content h3, #content h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
#content a { color:#00e0ff; text-decoration:none; transition:.2s ease }
#content a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
#content table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
#content table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
#content table tr:hover td { background:rgba(0,224,255,.04) }
#content input[type=text], #content input[type=password], #content input[type=email], #content input[type=number], #content input[type=date], #content select, #content textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
#content input[type=text]:focus, #content input[type=password]:focus, #content input[type=email]:focus, #content input[type=number]:focus, #content select:focus, #content textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
#content textarea { width:100%; resize:vertical; font-family:inherit }
#content button, #content input[type=submit], #content input[type=button] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content button:hover, #content input[type=submit]:hover, #content input[type=button]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }
#content button:active, #content input[type=submit]:active, #content input[type=button]:active { transform:translateY(0) }
#content input[type=reset] { background:linear-gradient(180deg,#444,#666); border-color:#888 }
#content select option { background:#0f172a; color:#cbd5e1 }
#content .globalWarning { background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:8px 14px; text-align:center }
/* FIX v2.4.29: campos SIEMPRE visibles y a ancho completo dentro del popup */
#tabs input[type=text], #tabs input[type=password] { display:inline-block !important; visibility:visible !important; opacity:1 !important; width:100%; max-width:100%; height:34px; margin:8px 0 6px; box-sizing:border-box }
#tabs label { color:#cbd5e1; font-size:12px }
#tabs ul { list-style:none; margin:0 0 12px; padding:0; border-bottom:1px solid #1e293b; overflow:hidden }
#tabs ul li { display:inline-block; float:none; margin:0 4px 0 0; padding:0 }
#tabs ul li a { display:inline-block; padding:6px 16px; border-radius:8px 8px 0 0; background:rgba(0,0,0,.45); border:1px solid #1e293b; border-bottom:none; color:#00e0ff; font-size:12px; text-decoration:none; outline:none }
#tabs ul li.ui-tabs-active a, #tabs ul li.ui-state-active a { background:rgba(0,204,255,.18); color:#fff; border-color:rgba(0,224,255,.6) }
@media (max-width:760px) { #content { padding:6px; overflow-x:auto } #content table { font-size:11px } #content table th, #content table td { padding:5px 7px } }
</style>
{/literal}

<div id="tabs">
        <ul>
                <li><a href="#tabs-1">{$LNG.ov_planet_rename}</a></li>
                <li><a href="#tabs-2">{$LNG.ov_delete_planet}</a></li>
        </ul>
        <div id="tabs-1">
                <label for="name">{$LNG.ov_rename_label}: </label><input type="text" name="name" id="name" size="25" maxlength="20" autocomplete="off"><br><br>
                <center><input type="button" onclick="checkrename()" value="{$LNG.ov_planet_rename}"></center>
        </div>
        <div id="tabs-2"><h3 style="margin:0">{$LNG.ov_security_request}</h3>{$ov_security_confirm}<br>
                <label for="password">{$LNG.ov_password}: </label><input type="password" name="password" id="password" size="25" maxlength="20" autocomplete="off"><br><br>
                <center><input class="center" type="button" onclick="checkcancel()" value="{$LNG.ov_delete_planet}" autocomplete="off"></center>
        </div>
</div>
{/block}
{block name="script" append}
    <script src="scripts/game/overview.actions.js"></script>
</div>

{/block}