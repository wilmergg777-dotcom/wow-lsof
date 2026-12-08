{block name="title" prepend}Ajuste Manual CUP{/block}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.wallet.ajuste.tpl === *}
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
@media (max-width:760px) { #content { padding:6px; overflow-x:auto } #content table { font-size:11px } #content table th, #content table td { padding:5px 7px } }
</style>
{/literal}


<style>
/* ═══════════════════════════════════════════════════════════
   AJUSTE MANUAL CUP — Formulario Superadmin
   AstroIO v3.0 — Glassmorphism + Acento Dorado
   Prefijo: .wallet-ajuste_
   ═══════════════════════════════════════════════════════════ */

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

.wallet-ajuste_wrapper {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    color: var(--text-main);
    padding: 16px 20px;
    border-radius: 12px;
    border: 1px solid var(--border-color);
    max-width: 720px;
    margin: 0 auto;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    box-sizing: border-box;
}

.wallet-ajuste_title {
    color: var(--accent-gold);
    font-size: 16px;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(251, 191, 36, 0.3);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    text-shadow: 0 0 10px rgba(251, 191, 36, 0.35);
}
.wallet-ajuste_title .admin-info {
    font-size: 11px;
    color: var(--text-muted);
    font-weight: normal;
    text-transform: none;
    letter-spacing: 0;
    text-shadow: none;
}

/* ─── BOTÓN VOLVER ───────────────────────────────────────── */
.wallet-ajuste_back {
    display: inline-block;
    color: var(--text-muted);
    font-size: 11px;
    text-decoration: none;
    margin-bottom: 14px;
    transition: 0.25s ease;
    padding: 4px 10px;
    border-radius: 5px;
    border: 1px solid var(--border-color);
    background: rgba(0, 0, 0, 0.2);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.wallet-ajuste_back:hover {
    color: var(--accent-cyan);
    border-color: rgba(0, 224, 255, 0.5);
    background: rgba(0, 224, 255, 0.08);
    transform: translateY(-1px);
}

/* ─── FEEDBACK ───────────────────────────────────────────── */
.wallet-ajuste_msg_error {
    background: rgba(239, 68, 68, 0.15);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border-left: 3px solid var(--accent-red);
    color: var(--accent-red);
    padding: 10px 14px;
    border-radius: 6px;
    margin-bottom: 14px;
    font-size: 11px;
}

/* ─── AVISO SUPERADMIN ───────────────────────────────────── */
.wallet-ajuste_warn {
    background: linear-gradient(135deg, rgba(251, 191, 36, 0.15) 0%, rgba(139, 92, 246, 0.08) 100%);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(251, 191, 36, 0.4);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 16px;
    font-size: 11px;
    line-height: 1.7;
    color: var(--accent-gold);
}
.wallet-ajuste_warn strong {
    color: var(--accent-gold);
    display: block;
    margin-bottom: 4px;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ─── INFO BOX ───────────────────────────────────────────── */
.wallet-ajuste_info {
    background: rgba(0, 224, 255, 0.05);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 224, 255, 0.2);
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 16px;
    font-size: 11px;
    line-height: 1.7;
}
.wallet-ajuste_info strong {
    color: var(--accent-cyan);
    display: block;
    margin-bottom: 4px;
}
.wallet-ajuste_info code {
    background: rgba(0, 0, 0, 0.3);
    padding: 2px 6px;
    border-radius: 4px;
    color: var(--accent-gold);
    font-family: 'Courier New', monospace;
    font-size: 11px;
}

/* ─── FORM BOX ───────────────────────────────────────────── */
.wallet-ajuste_form_box {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 18px 20px;
}

.wallet-ajuste_label {
    color: var(--accent-gold);
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
    display: block;
    font-weight: bold;
}
.wallet-ajuste_label .required {
    color: var(--accent-red);
    font-size: 11px;
    margin-left: 3px;
}

/* ─── SELECT E INPUT ─────────────────────────────────────── */
.wallet-ajuste_input_group {
    display: flex;
    align-items: stretch; /* Fuerza a que el input y select tengan la misma altura */
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(251, 191, 36, 0.4);
    border-radius: 8px;
    margin-bottom: 16px;
    transition: 0.25s ease;
    min-height: 46px; /* Altura mínima para que no se aplaste */
}

.wallet-ajuste_input_group:focus-within {
    border-color: var(--accent-gold);
    box-shadow: 0 0 14px rgba(251, 191, 36, 0.35);
}

.wallet-ajuste_input_group input {
    flex: 1;
    background: transparent;
    border: none;
    padding: 0 16px; /* Padding solo horizontal, la altura la da el flex */
    color: var(--text-main);
    font-size: 15px;
    font-family: 'Courier New', monospace;
    outline: none;
    font-weight: bold;
    letter-spacing: 0.5px;
    min-width: 0;
    box-sizing: border-box;
}

/* FIX: Select con fondo sólido, altura controlada y texto centrado */
.wallet-ajuste_input_group select {
    flex: 1;
    padding: 0 40px 0 16px; /* Padding derecho para la flecha */
    background-color: #0f1624 !important; 
    border: none !important;
    color: #ffffff !important;
    font-weight: 700;
    font-size: 13px;
    font-family: inherit;
    cursor: pointer;
    outline: none;
    
    /* Ocultar flecha por defecto del navegador */
    appearance: none;
    -webkit-appearance: none;
    -moz-appearance: none;
    
    /* Poner flecha personalizada */
    background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23fbbf24'%3e%3cpath d='M7 10l5 5 5-5z'/%3e%3c/svg%3e");
    background-repeat: no-repeat;
    background-position: right 12px center;
    background-size: 20px;
    
    width: 100%;
    line-height: normal; /* Centra el texto verticalmente */
    box-sizing: border-box;
}

.wallet-ajuste_input_group select:focus {
    color: #ffffff !important;
    background-color: #0f1624 !important;
}

.wallet-ajuste_input_group select option {
    background-color: #0f1624 !important;
    color: #ffffff !important;
    padding: 10px;
}

.wallet-ajuste_input_group input::placeholder {
    color: #4a5a72;
    font-style: italic;
    letter-spacing: 0;
    font-family: 'Segoe UI', sans-serif;
    font-weight: normal;
}

.wallet-ajuste_input_suffix {
    padding: 0 18px;
    background: rgba(251, 191, 36, 0.1);
    color: var(--accent-gold);
    font-weight: bold;
    display: flex;
    align-items: center;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    white-space: nowrap;
}

/* ─── TEXTAREA ───────────────────────────────────────────── */
.wallet-ajuste_textarea {
    width: 100%;
    background: rgba(0, 0, 0, 0.5);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 12px 14px;
    color: var(--text-main);
    font-size: 12px;
    font-family: 'Segoe UI', sans-serif;
    box-sizing: border-box;
    resize: vertical;
    min-height: 80px;
    outline: none;
    margin-bottom: 16px;
    transition: 0.25s ease;
}
.wallet-ajuste_textarea:focus {
    border-color: var(--accent-gold);
    box-shadow: 0 0 14px rgba(251, 191, 36, 0.35);
}
.wallet-ajuste_textarea::placeholder {
    color: #4a5a72;
    font-style: italic;
}

/* ─── HELP TEXT ──────────────────────────────────────────── */
.wallet-ajuste_help {
    font-size: 10.5px;
    color: var(--text-muted);
    font-style: italic;
    margin-top: -10px;
    margin-bottom: 16px;
    line-height: 1.5;
}
.wallet-ajuste_help strong {
    color: var(--accent-cyan);
    font-style: normal;
}

/* ─── SIGN HELPERS ───────────────────────────────────────── */
.wallet-ajuste_signs {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 16px;
}
.wallet-ajuste_sign_card {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 11px;
    line-height: 1.6;
}
.wallet-ajuste_sign_card.pos {
    border-color: rgba(74, 255, 136, 0.3);
    background: rgba(74, 255, 136, 0.05);
}
.wallet-ajuste_sign_card.neg {
    border-color: rgba(239, 68, 68, 0.3);
    background: rgba(239, 68, 68, 0.05);
}
.wallet-ajuste_sign_card .title {
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    font-size: 10px;
    margin-bottom: 4px;
    display: block;
}
.wallet-ajuste_sign_card.pos .title { color: var(--accent-green); }
.wallet-ajuste_sign_card.neg .title { color: var(--accent-red); }
.wallet-ajuste_sign_card .example {
    font-family: 'Courier New', monospace;
    color: var(--text-main);
    font-size: 12px;
    font-weight: bold;
}

/* ─── BOTONES ────────────────────────────────────────────── */
.wallet-ajuste_btn {
    display: block;
    width: 100%;
    background: linear-gradient(135deg, #aa6600 0%, #fbbf24 100%);
    color: #1a1000;
    border: 1px solid var(--accent-gold);
    padding: 14px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: bold;
    cursor: pointer;
    text-align: center;
    text-decoration: none;
    text-transform: uppercase;
    letter-spacing: 1px;
    transition: 0.25s ease;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
    box-sizing: border-box;
    margin-top: 6px;
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.2);
}
.wallet-ajuste_btn:hover {
    box-shadow: 0 0 14px rgba(251, 191, 36, 0.55);
    transform: translateY(-2px);
    color: #1a1000;
}

.wallet-ajuste_btn_cancel {
    display: block;
    width: 100%;
    background: rgba(30, 41, 59, 0.85);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    color: var(--text-main);
    padding: 12px;
    border-radius: 8px;
    font-size: 11px;
    font-weight: bold;
    text-decoration: none;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    transition: 0.25s ease;
    margin-top: 10px;
    box-sizing: border-box;
}
.wallet-ajuste_btn_cancel:hover {
    box-shadow: 0 0 14px rgba(148, 163, 184, 0.35);
    transform: translateY(-2px);
    color: var(--text-main);
}

/* ─── EMPTY ──────────────────────────────────────────────── */
.wallet-ajuste_empty {
    text-align: center;
    padding: 30px 20px;
    color: var(--text-muted);
    font-size: 12px;
    font-style: italic;
}
.wallet-ajuste_empty .icon {
    font-size: 32px;
    margin-bottom: 10px;
    display: block;
}

/* ─── RESPONSIVE ─────────────────────────────────────────── */
@media (max-width: 720px) {
    .wallet-ajuste_wrapper { padding: 12px 14px; }
    .wallet-ajuste_title { font-size: 13px; }
    .wallet-ajuste_input_group input { font-size: 14px; padding: 0 12px; }
    .wallet-ajuste_input_group select { font-size: 13px; padding: 0 30px 0 12px; }
    .wallet-ajuste_input_suffix { padding: 0 12px; font-size: 10px; }
    .wallet-ajuste_signs { grid-template-columns: 1fr; }
}
</style>

<div class="wallet-ajuste_wrapper">

    {* ─── HEADER ─────────────────────────────────────────── *}
    <div class="wallet-ajuste_title">
        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Ajuste Manual de CUP</span>
        <span class="admin-info">Superadmin: <strong>{$username}</strong></span>
    </div>

    {* ─── BOTÓN VOLVER ───────────────────────────────────── *}
    <a href="game.php?page=walletadmin&mode=saldoCup" class="wallet-ajuste_back">
        <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> Volver a Saldo CUP
    </a>

    {* ─── FEEDBACK ERROR ─────────────────────────────────── *}
    {if $feedback_error != ''}
        <div class="wallet-ajuste_msg_error">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> {$feedback_error|escape:'html'}
        </div>
    {/if}

    {* ─── AVISO SUPERADMIN ───────────────────────────────── *}
    <div class="wallet-ajuste_warn">
        <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Zona restringida — Solo Superadmin</strong>
        Esta acción modifica el saldo CUP directamente. 
        Queda registrada en el historial con tu nombre y el motivo. 
        Ninguna operación de ajuste puede ser eliminada ni revertida sin dejar rastro.
    </div>

    {* ─── INFO ───────────────────────────────────────────── *}
    <div class="wallet-ajuste_info">
        <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 11v5"/><path d="M12 8h.01"/></svg> ¿Qué es un ajuste manual?</strong>
        Es una corrección contable directa al saldo CUP de un admin. Se usa para:
        <br>• Corregir errores de cálculo
        <br>• Compensar transferencias fallidas
        <br>• Autorizar créditos o débitos extraordinarios
        <br><br>
        El movimiento queda registrado con tipo <code>ajuste_manual</code>.
    </div>

    {* ─── FORMULARIO ─────────────────────────────────────── *}
    <div class="wallet-ajuste_form_box">

        {if $admins|@count > 0}

            <form method="POST" action="{$action_url}" id="wallet_ajuste_form">

                {* ─── ADMIN DESTINO ─── *}
                <label class="wallet-ajuste_label">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> Admin a ajustar <span class="required">*</span>
                </label>
                <div class="wallet-ajuste_input_group">
                    <select name="admin_id" required>
                        <option value="" style="color: #94a3b8;">— Elegí un admin —</option>
                        {foreach $admins as $adm}
                            <option value="{$adm.admin_id}">{$adm.username|escape:'html'} (Nivel {$adm.authlevel}) — Saldo: {$adm.saldo} CUP</option>
                        {/foreach}
                    </select>
                </div>

                {* ─── MONTO ─── *}
                <label class="wallet-ajuste_label">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Monto del ajuste <span class="required">*</span>
                </label>
                <div class="wallet-ajuste_input_group">
                    <input
                        type="number"
                        name="monto"
                        id="wallet_ajuste_monto"
                        step="0.01"
                        placeholder="Ej: 500.00 o -250.00"
                        required
                        autocomplete="off"
                    >
                    <span class="wallet-ajuste_input_suffix">CUP</span>
                </div>

                {* ─── AYUDA DE SIGNO ─── *}
                <div class="wallet-ajuste_signs">
                    <div class="wallet-ajuste_sign_card pos">
                        <span class="title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Positivo = Suma</span>
                        <span class="example">+500.00 <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> saldo sube 500</span>
                    </div>
                    <div class="wallet-ajuste_sign_card neg">
                        <span class="title">− Negativo = Resta</span>
                        <span class="example">-250.00 <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> saldo baja 250</span>
                    </div>
                </div>

                <div class="wallet-ajuste_help">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Podés dejar el saldo en <strong>negativo</strong> si lo forzás (útil para registrar deudas).
                </div>

                {* ─── MOTIVO ─── *}
                <label class="wallet-ajuste_label">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg> Motivo del ajuste <span class="required">*</span>
                </label>
                <textarea
                    name="motivo"
                    class="wallet-ajuste_textarea"
                    placeholder="Ej: Corrección de inversión #42 mal acreditada. Verificado con el usuario."
                    maxlength="255"
                    minlength="3"
                    required
                ></textarea>
                <div class="wallet-ajuste_help">
                    Mínimo <strong>3 caracteres</strong> · Máximo <strong>255 caracteres</strong> · Queda en el historial
                </div>

                {* ─── BOTÓN CONFIRMAR ─── *}
                <button type="submit" class="wallet-ajuste_btn"
                        onclick="return confirm('¿Confirmar el ajuste manual?\n\nEsta acción modifica el saldo CUP del admin seleccionado.\nQueda registrada en el historial con tu nombre.\n\n¿Continuar?');">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Aplicar ajuste
                </button>

                {* ─── BOTÓN CANCELAR ─── *}
                <a href="game.php?page=walletadmin&mode=saldoCup" class="wallet-ajuste_btn_cancel">
                    <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> Cancelar y volver
                </a>

            </form>

        {else}

            <div class="wallet-ajuste_empty">
                <span class="icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg></span>
                No hay admins registrados en el sistema.<br>
                Necesitás al menos un admin con cuenta CUP para hacer ajustes.
            </div>
            <a href="game.php?page=walletadmin&mode=saldoCup" class="wallet-ajuste_btn_cancel">
                <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> Volver al panel
            </a>

        {/if}

    </div>

</div>

</div>

{/block}