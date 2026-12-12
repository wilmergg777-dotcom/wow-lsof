{block name="content"}
{* v7.39 — navegacion IGUAL que Hundir la Flota (referencia page.cueva.flota.tpl):
   mismas 4 pastillas, nombres COMPLETOS (Pachinko Pirata / Crash del Corsario),
   iconos SVG de la referencia (stroke 2) y el MISMO CSS commnav: war3d-adapt.css,
   que esta pagina no cargaba y por eso las pastillas salian como texto plano.
   El wrapper .war3d-wrap solo rodea la barra (adapt.css no define reglas base
   para el wrapper, solo reglas hijas — no altera el resto de la pagina). *}
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="ws-cats commnav gamestopnav">
        <a href="game.php?page=cuevaFlota" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 18c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M4 13l2-7h12l2 7"/><path d="M4 13h16"/></svg> Hundir la Flota</a>
        <a href="game.php?page=cuevaFlota&juego=ajedrez" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a4 4 0 0 1 4 4c0 1.7-.9 2.9-2.2 3.4L15 17H9l1.2-6.6C8.9 9.9 8 8.7 8 7a4 4 0 0 1 4-4z"/><path d="M7 21h10"/><path d="M8 17h8"/></svg> Ajedrez Pirata</a>
        <a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v.01"/><path d="M12 16v.01"/></svg> Pachinko Pirata</a>
        <a href="game.php?page=minijuegocrash" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17l6-6 4 4 8-8"/><path d="M17 7h4v4"/></svg> Crash del Corsario</a>
</div>
</div>

<style>
/* ============================================================
   ASTROIO — MINIJUEGO CRASH de la Cueva
   Prefijo: .astrocrash_   |   Apuestas de Materia Oscura
   v7.45: CICLO AUTOMATICO GLOBAL (7s apuestas con contador -> vuelo
   -> explota -> registro de resultados visible para todos -> repite)
   v7.47: VISTA MOVIL REAL — el canvas se renderiza a la resolucion
   fisica del telefono (devicePixelRatio) y todas las medidas fijas
   del dibujo escalan con DPR: el grafico deja de verse chico y
   borroso en el navegador del celular. Botones tactiles >= 44px y
   compactacion <= 480px. La logica del juego NO cambia.
   v7.48: al explotar la nave la pagina se REFRESCA SOLA (2.5s despues,
   una vez por ronda, con retorno al punto de scroll donde estabas).
   v7.52: MAS CORTO en telefono chico (peticion del propietario):
   cabecera mas baja, tablero y canvas mas cortos <= 480px; nada se
   corta a la derecha y todo cabe en 360px. La logica NO cambia.
   ============================================================ */
.astrocrash_wrap {
        background: linear-gradient(180deg, rgba(18, 34, 60, 0.82), rgba(10, 20, 40, 0.88));
        border: 1px solid rgba(94, 180, 255, 0.3);
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.07);
        max-width: 960px;
        margin: 15px auto;
        color: #cbd5e1;
        font-family: 'Segoe UI', Roboto, sans-serif;
}
.astrocrash_head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 14px;
}
.astrocrash_title {
        font-size: 18px;
        font-weight: 700;
        color: #bfe4ff;
        letter-spacing: .5px;
        display: flex;
        align-items: center;
        gap: 8px;
        text-shadow: 0 0 10px rgba(120, 210, 255, 0.5);
}
.astrocrash_saldo {
        display: flex;
        align-items: center;
        gap: 6px;
        background: linear-gradient(180deg, rgba(110, 60, 220, 0.5), rgba(60, 30, 130, 0.6));
        border: 1px solid rgba(170, 120, 255, 0.6);
        border-radius: 10px;
        padding: 8px 14px;
        color: #d9baff;
        font-weight: 700;
        text-shadow: 0 0 6px rgba(180, 130, 255, 0.8);
        box-shadow: 0 0 12px rgba(140, 80, 255, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.15);
}
.astrocrash_saldo .astrocrash_saldonum { color: #fff; }
.astrocrash_body {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 220px;
        gap: 14px;
}
@media (max-width: 760px) {
                /* v7.49: minmax(0, 1fr) en movil — el 1fr simple deja que el min-content
                   de los chips del historial (nowrap) estire la columna y desborde la
                   pagina en telefonos de 360px cuando ya hay varias rondas jugadas */
                .astrocrash_body { grid-template-columns: minmax(0, 1fr); }
}
.astrocrash_board {
                background: linear-gradient(180deg, #3f7fe8 0%, #2b5fd0 45%, #1c3f9e 75%, #142a70 100%);
                border: 1px solid rgba(94, 180, 255, 0.28);
                border-radius: 14px;
                padding: 10px;
                position: relative;
                min-height: 360px;
                min-width: 0;
                display: flex;
                flex-direction: column;
                box-shadow: inset 0 2px 14px rgba(0, 0, 0, 0.35), 0 6px 18px rgba(0, 0, 0, 0.45);
}
/* chips de historial: punto de explosion de las ultimas rondas.
   v7.50: en vez de quedarse CORTADOS (como en la foto del propietario)
   se deslizan solos en horizontal; el contenedor esta acotado por el
   minmax(0,1fr) del board asi que NO pueden ensanchar la pagina */
.astrocrash_chips {
        display: flex;
        flex-wrap: nowrap;
        gap: 6px;
        overflow-x: auto;
        overflow-y: hidden;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: thin;
        margin: 2px 2px 8px;
        z-index: 2;
}
.astrocrash_chips::-webkit-scrollbar { height: 4px; }
.astrocrash_chips::-webkit-scrollbar-thumb { background: rgba(255,255,255,.25); border-radius: 4px; }
.astrocrash_chip {
        flex: 0 0 auto;
        font-size: 13px;
        font-weight: 800;
        border-radius: 8px;
        padding: 5px 10px;
        background: rgba(9, 15, 32, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: #cfe0ff;
}
.astrocrash_chip.green { color: #2fe6a0; border-color: rgba(47, 230, 160, 0.5); }
.astrocrash_chip.gold { color: #ffd166; border-color: rgba(255, 209, 102, 0.55); }
.astrocrash_chip.red { color: #ff7b8a; border-color: rgba(255, 123, 138, 0.45); }
.astrocrash_mult {
        position: absolute;
        top: 14px;
        left: 0;
        right: 0;
        text-align: center;
        font-size: clamp(28px, 7vw, 44px);
        font-weight: 900;
        color: #f8fafc;
        text-shadow: 0 0 22px rgba(240, 192, 64, 0.55);
        pointer-events: none;
        z-index: 2;
}
/* v7.45 — contador grande de salida en fase de apuestas */
.astrocrash_mult.cdown { color: #ffd166; text-shadow: 0 0 22px rgba(255, 209, 102, 0.6); }
.astrocrash_mult.peto { color: #ff5566; text-shadow: 0 0 22px rgba(255, 85, 102, 0.6); }
.astrocrash_mult.retirado { color: #4ade80; text-shadow: 0 0 22px rgba(74, 222, 128, 0.5); }
.astrocrash_canvas { width: 100%; height: 300px; display: block; touch-action: manipulation; }
.astrocrash_panel { display: flex; flex-direction: column; gap: 10px; }
/* v7.45 — indicador de fase + contador textual */
.astrocrash_fase {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: linear-gradient(180deg, rgba(10, 24, 44, 0.75), rgba(8, 16, 32, 0.85));
        border: 1px solid rgba(94, 180, 255, 0.25);
        border-radius: 10px;
        padding: 8px 10px;
        font-size: 12px;
        font-weight: 700;
        color: #bfe4ff;
}
.astrocrash_fase .astrocrash_cdnum {
        font-size: 20px;
        font-weight: 900;
        color: #ffd166;
        text-shadow: 0 0 10px rgba(255, 209, 102, 0.6);
        font-variant-numeric: tabular-nums;
}
.astrocrash_fase.f_vuelo .astrocrash_cdnum { color: #37e88f; }
.astrocrash_fase.f_explotada .astrocrash_cdnum { color: #ff5566; }
.astrocrash_bets { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
@media (max-width: 420px) { .astrocrash_bets { grid-template-columns: repeat(2, 1fr); } }
.astrocrash_bet {
        background: linear-gradient(180deg, rgba(40, 130, 210, 0.5), rgba(20, 70, 130, 0.6));
        border: 1px solid rgba(110, 210, 255, 0.55);
        color: #eaf6ff;
        border-radius: 10px;
        padding: 8px 4px;
        font-size: 13px;
        font-weight: 700;
        cursor: pointer;
        text-shadow: 0 0 6px rgba(120, 210, 255, 0.7);
        box-shadow: 0 0 10px rgba(60, 160, 255, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.12);
        transition: all .12s;
}
.astrocrash_bet:hover { transform: translateY(-1px); box-shadow: 0 0 16px rgba(80, 180, 255, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.18); }
.astrocrash_bet:disabled { opacity: .45; cursor: not-allowed; transform: none; }
.astrocrash_hint { font-size: 11px; color: #8fb8d8; line-height: 1.4; text-align: center; }
/* listas: mis apuestas / jugadores de la ronda / mis jugadas */
.astrocrash_box {
        background: linear-gradient(180deg, rgba(10, 24, 44, 0.75), rgba(8, 16, 32, 0.85));
        border: 1px solid rgba(94, 180, 255, 0.25);
        border-radius: 14px;
        padding: 10px;
        box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.5);
}
.astrocrash_box h4 { margin: 0 0 8px; font-size: 12px; color: #94a3b8; text-transform: uppercase; letter-spacing: .5px; }
.astrocrash_histrow { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 12px; padding: 4px 0; border-bottom: 1px dashed rgba(148, 163, 184, .18); }
.astrocrash_histrow:last-child { border-bottom: none; }
.astrocrash_ganado { color: #4ade80; font-weight: 700; }
.astrocrash_perdido { color: #ff5566; font-weight: 700; }
.astrocrash_msg { min-height: 20px; font-size: 13px; color: #94a3b8; text-align: center; }
.astrocrash_msg.ok { color: #4ade80; font-weight: 700; }
.astrocrash_msg.bad { color: #ff5566; font-weight: 700; }
/* v7.45 — boton ABORDAR por apuesta */
.astrocrash_jump {
        background: linear-gradient(180deg, #f0c040, #b8862b);
        color: #241a02;
        border: 1px solid rgba(255, 225, 140, 0.8);
        border-radius: 8px;
        padding: 4px 10px;
        font-size: 11px;
        font-weight: 800;
        cursor: pointer;
        text-shadow: 0 1px 0 rgba(255, 255, 255, 0.3);
        transition: transform .1s;
}
.astrocrash_jump:hover { transform: translateY(-1px); }
.astrocrash_jump:disabled { opacity: .4; cursor: not-allowed; transform: none; }
/* v7.46 — boton ABORDAR TODO: cobra todas las apuestas activas de golpe */
.astrocrash_all {
        width: 100%;
        background: linear-gradient(180deg, #ffd166, #d29b1d);
        color: #241a02;
        border: 1px solid rgba(255, 235, 170, 0.9);
        border-radius: 10px;
        padding: 11px 10px;
        font-size: 14px;
        font-weight: 900;
        letter-spacing: .5px;
        cursor: pointer;
        text-shadow: 0 1px 0 rgba(255, 255, 255, 0.35);
        box-shadow: 0 0 14px rgba(240, 192, 64, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.25);
        transition: all .12s;
}
.astrocrash_all:hover { transform: translateY(-1px); box-shadow: 0 0 20px rgba(255, 209, 102, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.3); }
.astrocrash_all:disabled { opacity: .45; cursor: not-allowed; transform: none; }
/* v7.47 — vista móvil real: compactación y objetivos táctiles >= 44px */
/* v7.50: !important para GANAR al CSS global del juego (ingame.css activa
   button { min-height: 40px !important } en <= 768px y pisaba estos
   objetivos tactiles); con !important los 44/48px quedan garantizados */
@media (max-width: 480px) {
        .astrocrash_wrap { padding: 12px; margin: 10px 6px; }
        .astrocrash_board { min-height: 300px; padding: 8px; }
        .astrocrash_bet { font-size: 14px !important; padding: 10px 4px !important; min-height: 44px !important; }
        .astrocrash_jump { font-size: 12.5px !important; padding: 8px 14px !important; min-height: 40px !important; }
        .astrocrash_all { font-size: 15px !important; min-height: 48px !important; }
        .astrocrash_hint { font-size: 12px; }
        .astrocrash_rules { font-size: 12.5px; }
        .astrocrash_histrow { font-size: 13px; }
        .astrocrash_msg { font-size: 13px; }
        .astrocrash_restable { font-size: 13px; }
        /* v7.52 — MAS CORTO en telefono chico (peticion del propietario:
           "demasiado ancho, debe ser mas corto"): cabecera mas baja,
           tablero y canvas mas cortos, todo cabe en 360px sin ancho extra */
        .astrocrash_wrap { padding: 10px; margin: 8px 4px; max-width: 100%; }
        .astrocrash_head { gap: 8px; margin-bottom: 10px; }
        .astrocrash_head > * { min-width: 0; }
        .astrocrash_title { font-size: 16px; }
        .astrocrash_saldo { padding: 6px 10px; font-size: 12.5px; }
        .astrocrash_board { min-height: 270px; }
        .astrocrash_canvas { height: 250px; }
        .astrocrash_fase { font-size: 11.5px; padding: 7px 9px; }
        .astrocrash_fase .astrocrash_cdnum { font-size: 18px; }
}
/* v7.45 — registro de resultados de la ronda (visible para todos) */
.astrocrash_resbox {
        margin-top: 14px;
        background: linear-gradient(180deg, rgba(10, 24, 44, 0.75), rgba(8, 16, 32, 0.85));
        border: 1px solid rgba(255, 85, 102, 0.35);
        border-radius: 14px;
        padding: 12px;
}
.astrocrash_resbox h4 {
        margin: 0 0 10px; font-size: 13px; color: #ff9aa5;
        text-transform: uppercase; letter-spacing: 1px;
        display: flex; justify-content: space-between; flex-wrap: wrap; gap: 6px;
}
.astrocrash_resbox h4 .astrocrash_rescd { color: #ffd166; font-variant-numeric: tabular-nums; }
.astrocrash_restable { width: 100%; border-collapse: collapse; font-size: 12px; }
.astrocrash_restable th { text-align: left; color: #94a3b8; font-weight: 700; padding: 4px 6px; border-bottom: 1px solid rgba(148, 163, 184, .25); }
.astrocrash_restable td { padding: 4px 6px; border-bottom: 1px dashed rgba(148, 163, 184, .15); }
.astrocrash_restable tr.astrocrash_mine td { background: rgba(240, 192, 64, 0.08); }
.astrocrash_reswrap { overflow-x: auto; }
.astrocrash_rules { font-size: 12px; color: #8fb8d8; line-height: 1.5; background: linear-gradient(180deg, rgba(10, 24, 44, 0.7), rgba(8, 16, 32, 0.8)); border: 1px dashed rgba(94, 180, 255, 0.3); border-radius: 12px; padding: 10px; }
</style>

<div class="astrocrash_wrap">
        <div class="astrocrash_head">
                <div class="astrocrash_title">
                        <svg class="mico" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg>
                        Crash Pirata
                </div>
                <div class="astrocrash_saldo">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6l1 4-4 5-4-5z"/><path d="M12 12v9"/></svg>
                        Materia oscura: <span class="astrocrash_saldonum" id="astrocrashSaldo">{shortly_number($saldo)}</span>
                </div>
        </div>

        <div class="astrocrash_body">
                <div class="astrocrash_board">
                        <div class="astrocrash_chips" id="astrocrashChips"></div>
                        <div class="astrocrash_mult cdown" id="astrocrashMult">--</div>
                        <canvas id="astrocrashCanvas" class="astrocrash_canvas" width="560" height="300"></canvas>
                        <div class="astrocrash_msg" id="astrocrashMsg">Conectando con la ronda...</div>
                </div>

                <div class="astrocrash_panel">
                        <div class="astrocrash_fase" id="astrocrashFase">
                                <span id="astrocrashFaseTxt">Preparando ronda...</span>
                                <span class="astrocrash_cdnum" id="astrocrashCd">--</span>
                        </div>
                        <div class="astrocrash_bets" id="astrocrashBets"></div>
                        <div class="astrocrash_hint" id="astrocrashHint">Cada click es UNA apuesta independiente: podés apostar varias veces y cobrar cada una cuando quieras.</div>
                        {* v7.46 — cobra TODAS las apuestas activas de una sola vez *}
                        <button class="astrocrash_all" id="astrocrashAll" style="display:none;">ABORDAR TODO</button>
                        <div class="astrocrash_box">
                                <h4>Mis apuestas de esta ronda</h4>
                                <div id="astrocrashMine"><div class="astrocrash_histrow"><span>Sin apuestas todavía</span></div></div>
                        </div>
                        <div class="astrocrash_box">
                                <h4>Jugadores en la nave</h4>
                                <div id="astrocrashFeed"><div class="astrocrash_histrow"><span>—</span></div></div>
                        </div>
                        <div class="astrocrash_box">
                                <h4>Tus últimas jugadas</h4>
                                <div id="astrocrashHist"><div class="astrocrash_histrow"><span>—</span></div></div>
                        </div>
                </div>
        </div>

        {* v7.45 — registro completo de la ronda que acaba de explotar: lo ve todo
           el que estuvo en la ronda (quien salto, en que multiplicador, neto) *}
        <div class="astrocrash_resbox" id="astrocrashRes" style="display:none;">
                <h4><span id="astrocrashResTitle">Registro de la ronda</span><span class="astrocrash_rescd" id="astrocrashResCd"></span></h4>
                <div class="astrocrash_reswrap">
                        <table class="astrocrash_restable">
                                <thead><tr><th>Jugador</th><th>Apuesta</th><th>Salto</th><th>Resultado</th></tr></thead>
                                <tbody id="astrocrashResBody"></tbody>
                        </table>
                </div>
        </div>

        <div class="astrocrash_rules" style="margin-top:12px;">
                Ciclo automático: <b>7 segundos</b> de apuestas (con contador) → la nave sale
                sola y el multiplicador sube → saltás con ABORDAR cuando quieras (cada apuesta
                se cobra por separado; el gráfico sigue subiendo hasta la explosión) → la nave
                explota y TODOS ven el registro de la ronda (quién ganó y quién perdió) →
                arranca el próximo ciclo solo.
        </div>
</div>

<script>
(function () {
        /* v7.45 — CICLO AUTOMATICO GLOBAL: el servidor abre rondas de 7s, la nave
           sale sola, el grafico NUNCA se para por un salto y al explotar TODOS ven
           el registro de la ronda. El cliente solo pinta: todo se valida en server. */
        var CFG = {$crashConfigJson};
        var APUESTAS = CFG.apuestas;

        var multEl = document.getElementById('astrocrashMult');
        var canvas = document.getElementById('astrocrashCanvas');
        var ctx = canvas.getContext('2d');
        var msgEl = document.getElementById('astrocrashMsg');
        var saldoEl = document.getElementById('astrocrashSaldo');
        var chipsEl = document.getElementById('astrocrashChips');
        var faseEl = document.getElementById('astrocrashFase');
        var faseTxtEl = document.getElementById('astrocrashFaseTxt');
        var cdEl = document.getElementById('astrocrashCd');
        var betsEl = document.getElementById('astrocrashBets');
        var mineEl = document.getElementById('astrocrashMine');
        var feedEl = document.getElementById('astrocrashFeed');
        var histEl = document.getElementById('astrocrashHist');
        var resBox = document.getElementById('astrocrashRes');
        var resTitle = document.getElementById('astrocrashResTitle');
        var resCd = document.getElementById('astrocrashResCd');
        var resBody = document.getElementById('astrocrashResBody');
        var allBtn = document.getElementById('astrocrashAll');

        var S = {
                d: null,          /* ultimo estado del servidor */
                srvOff: 0,        /* offset reloj servidor - cliente (seg) */
                fase: 'cargando',
                roundId: 0,
                launchAt: 0,
                betEnd: 0,
                finResult: 0,
                resShown: 0,      /* round_id del ultimo registro mostrado */
                vioVuelo: false,  /* v7.48: esta pagina vio apuestas/vuelo (evita recargar al abrir en plena explosion) */
                recargoRonda: 0,  /* v7.48: round_id ya refrescado (un solo refresco por ronda) */
                busy: false
        };

        /* v7.48 — si llegamos aca por el refresco automatico, volver al punto de
           scroll donde estaba el jugador (registro y saldo se re-lean del server) */
        try {
                var _sy = parseInt(sessionStorage.getItem('astrocrashScroll') || '0', 10);
                if (_sy > 0) {
                        window.scrollTo(0, _sy);
                        window.addEventListener('load', function () { window.scrollTo(0, _sy); });
                        sessionStorage.removeItem('astrocrashScroll');
                }
        } catch (e) {}

        function nowServ() { return Date.now() / 1000 + S.srvOff; }
        function mult(t) { return Math.exp(0.045 * t); }
        function fmt(n) { return Math.round(n).toLocaleString('de-DE'); }

        function escribeSaldo(v) {
                saldoEl.textContent = fmt(v);
        }

        /* ============================================================
           CANVAS (escena de v7.29/7.42 reutilizada) — el bucle pinta SIEMPRE
           por fase y jamas se cancela por un salto de un jugador.
           v7.47: el canvas se renderiza a la resolucion FISICA del telefono
           (clientWidth x devicePixelRatio) y todas las medidas fijas del
           dibujo (fuentes, cohete, planeta, lineas) escalan con DPR, asi el
           grafico se ve nitido y legible en el navegador del celular.
           La logica (curva, fases, coordenadas proporcionales) no cambia.
           ============================================================ */
        var estrellas = [];
        var DPR = Math.max(1, Math.min(3, window.devicePixelRatio || 1));
        function regenEstrellas(w, h) {
                estrellas.length = 0;
                var seed = 1234567;
                function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
                for (var i = 0; i < 70; i++) estrellas.push([rnd() * w, rnd() * h, (rnd() * 1.4 + 0.4) * DPR, rnd() * Math.PI * 2]);
        }
        regenEstrellas(560 * DPR, 190 * DPR);
        function ajustaCanvas() {
                /* ajusta la resolucion interna al tamano CSS real x DPR (rotacion, resize) */
                var cw = canvas.clientWidth || 560, ch = canvas.clientHeight || 300;
                var w = Math.round(cw * DPR), h = Math.round(ch * DPR);
                if (canvas.width !== w || canvas.height !== h) {
                        canvas.width = w; canvas.height = h;
                        regenEstrellas(w, h * 0.63);
                }
        }
        ajustaCanvas();

        function fondo() {
                var W = canvas.width, H = canvas.height;
                var g = ctx.createLinearGradient(0, 0, 0, H);
                g.addColorStop(0, '#3f7fe8'); g.addColorStop(.45, '#2b5fd0');
                g.addColorStop(.75, '#1c3f9e'); g.addColorStop(1, '#142a70');
                ctx.fillStyle = g;
                ctx.fillRect(0, 0, W, H);
                estrellas.forEach(function (s) {
                        ctx.globalAlpha = 0.45 + 0.55 * Math.abs(Math.sin(s[3] + Date.now() / 700));
                        ctx.fillStyle = '#ffffff';
                        ctx.beginPath();
                        ctx.arc(s[0], s[1], s[2], 0, Math.PI * 2);
                        ctx.fill();
                });
                ctx.globalAlpha = 1;
                var pc = ctx.createRadialGradient(W * 0.5, H + 170 * DPR, 60 * DPR, W * 0.5, H + 170 * DPR, 260 * DPR);
                pc.addColorStop(0, '#2f7ae0'); pc.addColorStop(.75, '#16336f'); pc.addColorStop(1, '#0e1f4a');
                ctx.fillStyle = pc;
                ctx.beginPath();
                ctx.arc(W * 0.5, H + 170 * DPR, 250 * DPR, 0, Math.PI * 2);
                ctx.fill();
                ctx.strokeStyle = 'rgba(120,220,255,.55)';
                ctx.lineWidth = 2 * DPR;
                ctx.shadowColor = 'rgba(120,220,255,.8)';
                ctx.shadowBlur = 14 * DPR;
                ctx.beginPath();
                ctx.arc(W * 0.5, H + 170 * DPR, 250 * DPR, 0, Math.PI * 2);
                ctx.stroke();
                ctx.shadowBlur = 0;
        }

        function cohete(x, y, ang, t) {
                ctx.save();
                ctx.translate(x, y);
                ctx.rotate(ang);
                ctx.scale(DPR, DPR); /* v7.47: geometria en unidades de diseño, nitida a cualquier DPR */
                var fl = 10 + Math.sin(t / 40) * 4;
                var fg = ctx.createLinearGradient(0, 10, 0, 10 + fl);
                fg.addColorStop(0, '#ffd166'); fg.addColorStop(.6, '#ff8a3d'); fg.addColorStop(1, 'rgba(255,90,60,0)');
                ctx.fillStyle = fg;
                ctx.beginPath();
                ctx.moveTo(-4, 8); ctx.lineTo(4, 8); ctx.lineTo(0, 10 + fl);
                ctx.closePath(); ctx.fill();
                ctx.fillStyle = '#f4f7fb';
                ctx.strokeStyle = 'rgba(20,30,60,.5)';
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(0, -14);
                ctx.quadraticCurveTo(6, -4, 5, 8);
                ctx.lineTo(-5, 8);
                ctx.quadraticCurveTo(-6, -4, 0, -14);
                ctx.closePath();
                ctx.fill(); ctx.stroke();
                ctx.fillStyle = '#ef4444';
                ctx.beginPath();
                ctx.moveTo(0, -14); ctx.quadraticCurveTo(4, -9, 3.4, -6); ctx.lineTo(-3.4, -6); ctx.quadraticCurveTo(-4, -9, 0, -14);
                ctx.closePath(); ctx.fill();
                ctx.beginPath(); ctx.moveTo(5, 2); ctx.lineTo(9, 10); ctx.lineTo(5, 8); ctx.closePath(); ctx.fill();
                ctx.beginPath(); ctx.moveTo(-5, 2); ctx.lineTo(-9, 10); ctx.lineTo(-5, 8); ctx.closePath(); ctx.fill();
                ctx.fillStyle = '#7ecbff';
                ctx.beginPath(); ctx.arc(0, -2, 2.4, 0, Math.PI * 2); ctx.fill();
                ctx.restore();
        }

        function dibuja(curva, peteEn) {
                var W = canvas.width, H = canvas.height;
                fondo();
                var maxT = Math.max(4, curva.length ? curva[curva.length - 1][0] : 4);
                var maxM = Math.max(1.5, curva.length ? curva[curva.length - 1][1] : 1.5);
                ctx.font = (11 * DPR) + 'px Segoe UI, sans-serif';
                ctx.fillStyle = 'rgba(255,255,255,.65)';
                ctx.strokeStyle = 'rgba(255,255,255,.16)';
                ctx.lineWidth = DPR;
                for (var i = 1; i <= 4; i++) {
                        var gy = H - 20 * DPR - (H - 40 * DPR) * i / 4;
                        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
                        ctx.textAlign = 'left';
                        ctx.fillText((1 + (maxM - 1) * i / 4).toFixed(1) + 'x', 6 * DPR, gy - 4 * DPR);
                }
                for (var s = 2; s <= maxT; s += 2) {
                        var gx = 10 * DPR + (W - 20 * DPR) * s / maxT;
                        ctx.textAlign = 'center';
                        ctx.fillText(s + 's', gx, H - 6 * DPR);
                }
                if (curva.length < 2) return;
                var pts = curva.map(function (pt) {
                        return [10 * DPR + (W - 20 * DPR) * pt[0] / maxT, H - 20 * DPR - (H - 40 * DPR) * (pt[1] - 1) / Math.max(0.5, maxM - 1)];
                });
                ctx.strokeStyle = peteEn ? '#ff5566' : '#37e88f';
                ctx.shadowColor = peteEn ? 'rgba(255,85,102,.8)' : 'rgba(55,232,143,.75)';
                ctx.shadowBlur = 12 * DPR;
                ctx.lineWidth = 3 * DPR;
                ctx.beginPath();
                pts.forEach(function (pt, i) { if (i === 0) ctx.moveTo(pt[0], pt[1]); else ctx.lineTo(pt[0], pt[1]); });
                ctx.stroke();
                ctx.shadowBlur = 0;
                var n = pts.length, tip = pts[n - 1], prev = pts[Math.max(0, n - 6)];
                var ang = Math.atan2(tip[1] - prev[1], tip[0] - prev[0]) * 0.7;
                cohete(tip[0], tip[1], ang, Date.now());
        }

        function curvaHasta(tFin, mFin) {
                /* puntos m(t)=exp(0.045t) de 0 a tFin (mFin opcional en la explosion) */
                var c = [];
                if (tFin <= 0) return c;
                var N = 90, i, t;
                for (i = 0; i <= N; i++) {
                        t = tFin * i / N;
                        c.push([t, mult(t)]);
                }
                if (mFin) {
                        c.push([tFin + 0.06, mFin]);
                }
                return c;
        }

        function pinta() {
                ajustaCanvas(); /* v7.47: resolucion interna siempre = CSS x DPR */
                var F = S.fase;
                if (F === 'vuelo') {
                        /* el grafico sigue SIEMPRE hasta la explosion, salten o no los jugadores */
                        var t = Math.max(0.03, nowServ() - S.launchAt);
                        var m = mult(t);
                        multEl.className = 'astrocrash_mult';
                        multEl.textContent = m.toFixed(2) + '\u00d7';
                        dibuja(curvaHasta(t), false);
                } else if (F === 'explotada') {
                        var tC = Math.log(Math.max(1, S.d.crash)) / 0.045;
                        var rest = Math.max(0, S.finResult - nowServ());
                        multEl.className = 'astrocrash_mult peto';
                        multEl.textContent = S.d.crash.toFixed(2) + '\u00d7';
                        dibuja(curvaHasta(tC, S.d.crash), true);
                        ctx.fillStyle = 'rgba(255,255,255,.95)';
                        ctx.font = 'bold ' + (16 * DPR) + 'px Segoe UI, sans-serif';
                        ctx.textAlign = 'center';
                        ctx.fillText('\u00a1LA NAVE EXPLOT\u00d3!', canvas.width / 2, 96 * DPR);
                        if (resCd) resCd.textContent = 'Nueva ronda en ' + rest.toFixed(1) + 's';
                        cdEl.textContent = rest.toFixed(1) + 's';
                } else if (F === 'apuestas') {
                        var cd = Math.max(0, S.betEnd - nowServ());
                        multEl.className = 'astrocrash_mult cdown';
                        multEl.textContent = cd.toFixed(1) + 's';
                        fondo();
                        cohete(70 * DPR, canvas.height - 36 * DPR, -0.15, Date.now());
                        ctx.fillStyle = 'rgba(255,255,255,.92)';
                        ctx.font = 'bold ' + (16 * DPR) + 'px Segoe UI, sans-serif';
                        ctx.textAlign = 'center';
                        ctx.fillText('LA NAVE SALE EN ' + cd.toFixed(1) + 's', canvas.width / 2, 62 * DPR);
                        ctx.font = (12 * DPR) + 'px Segoe UI, sans-serif';
                        ctx.fillStyle = 'rgba(255,255,255,.7)';
                        ctx.fillText('Apuesta ya: cada click es una apuesta independiente', canvas.width / 2, 86 * DPR);
                        cdEl.textContent = cd.toFixed(1) + 's';
                } else {
                        fondo();
                        cohete(70 * DPR, canvas.height - 36 * DPR, -0.15, Date.now());
                        multEl.className = 'astrocrash_mult';
                        multEl.textContent = '--';
                }
                window.requestAnimationFrame(pinta);
        }
        window.requestAnimationFrame(pinta);

        /* ============================================================
           LISTAS (mis apuestas / feed de jugadores / resultados / historial)
           ============================================================ */

        function chipClass(x) { return x >= 10 ? 'gold' : x >= 2 ? 'green' : x >= 1.2 ? 'gray' : 'red'; }

        function pintaChips(rondas) {
                if (!chipsEl) return;
                chipsEl.innerHTML = '';
                (rondas || []).forEach(function (r) {
                        var x = r.crash_x100 / 100;
                        var s = document.createElement('span');
                        s.className = 'astrocrash_chip ' + chipClass(x);
                        s.textContent = 'x' + x.toFixed(2);
                        chipsEl.appendChild(s);
                });
        }

        function nombreBet(b) {
                return (b.user_id === CFG.uid) ? 'Vos' : (b.username || 'Piloto');
        }

        function pintaMine(bets, fase) {
                var mios = (bets || []).filter(function (b) { return b.user_id === CFG.uid; }).reverse();
                if (!mios.length) {
                        mineEl.innerHTML = '<div class="astrocrash_histrow"><span>Sin apuestas en esta ronda</span></div>';
                        return;
                }
                mineEl.innerHTML = '';
                mios.forEach(function (b) {
                        var row = document.createElement('div');
                        row.className = 'astrocrash_histrow';
                        var izq = '<span>' + fmt(b.amount) + ' DM</span>';
                        var der = '';
                        if (b.status === 'cobrada') {
                                der = '<span class="astrocrash_ganado">salt\u00f3 x' + (b.cash_x100 / 100).toFixed(2) + ' +' + fmt(b.premio - b.amount) + '</span>';
                        } else if (b.status === 'perdida') {
                                der = '<span class="astrocrash_perdido">-' + fmt(b.amount) + '</span>';
                        } else if (fase === 'vuelo') {
                                der = '<button class="astrocrash_jump" data-bid="' + b.id + '">ABORDAR</button>';
                        } else {
                                der = '<span style="color:#94a3b8">en la nave</span>';
                        }
                        row.innerHTML = izq + der;
                        mineEl.appendChild(row);
                });
        }

        function pintaFeed(bets) {
                var bs = (bets || []).slice(-20);
                if (!bs.length) {
                        feedEl.innerHTML = '<div class="astrocrash_histrow"><span>A\u00fan no hay apuestas en esta ronda</span></div>';
                        return;
                }
                feedEl.innerHTML = '';
                bs.forEach(function (b) {
                        var row = document.createElement('div');
                        row.className = 'astrocrash_histrow';
                        var der;
                        if (b.status === 'cobrada') {
                                der = '<span class="astrocrash_ganado">salt\u00f3 x' + (b.cash_x100 / 100).toFixed(2) + ' +' + fmt(b.premio - b.amount) + '</span>';
                        } else if (b.status === 'perdida') {
                                der = '<span class="astrocrash_perdido">pet\u00f3 -' + fmt(b.amount) + '</span>';
                        } else {
                                der = '<span style="color:#94a3b8">' + fmt(b.amount) + ' DM en juego</span>';
                        }
                        row.innerHTML = '<span>' + String(nombreBet(b)).replace(/[<>&]/g, '') + '</span>' + der;
                        feedEl.appendChild(row);
                });
        }

        function pintaMisJugadas(rows) {
                if (!rows || !rows.length) {
                        histEl.innerHTML = '<div class="astrocrash_histrow"><span>Todav\u00eda no jugaste</span></div>';
                        return;
                }
                histEl.innerHTML = '';
                rows.forEach(function (r) {
                        var row = document.createElement('div');
                        row.className = 'astrocrash_histrow';
                        var izq = '<span>ronda x' + (r.crash_x100 / 100).toFixed(2) + '</span>';
                        var der;
                        if (r.status === 'cobrada') {
                                der = '<span class="astrocrash_ganado">x' + (r.cash_x100 / 100).toFixed(2) + ' +' + fmt(r.premio - r.amount) + '</span>';
                        } else {
                                der = '<span class="astrocrash_perdido">-' + fmt(r.amount) + '</span>';
                        }
                        row.innerHTML = izq + der;
                        histEl.appendChild(row);
                });
        }

        function pintaResultados(d) {
                if (d.fase !== 'explotada') {
                        if (S.fase === 'explotada') { /* sigue visible hasta que la poll cambia de fase */ }
                        else resBox.style.display = 'none';
                        return;
                }
                resBox.style.display = '';
                resTitle.textContent = '\u00a1Explot\u00f3 a x' + d.crash.toFixed(2) + '! \u2014 Registro de la ronda #' + d.round_id;
                resBody.innerHTML = '';
                var bs = (d.apuestas || []).slice();
                if (!bs.length) {
                        resBody.innerHTML = '<tr><td colspan="4">Nadie apost\u00f3 en esta ronda</td></tr>';
                        return;
                }
                bs.forEach(function (b) {
                        var tr = document.createElement('tr');
                        if (b.user_id === CFG.uid) tr.className = 'astrocrash_mine';
                        var salto = b.status === 'cobrada' ? 'x' + (b.cash_x100 / 100).toFixed(2) : '\u2014';
                        var res;
                        if (b.status === 'cobrada') res = '<span class="astrocrash_ganado">+' + fmt(b.premio - b.amount) + ' DM</span>';
                        else res = '<span class="astrocrash_perdido">-' + fmt(b.amount) + ' DM</span>';
                        tr.innerHTML = '<td>' + String(nombreBet(b)).replace(/[<>&]/g, '') + '</td><td>' + fmt(b.amount) + '</td><td>' + salto + '</td><td>' + res + '</td>';
                        resBody.appendChild(tr);
                });
        }

        function pintaFase(fase) {
                faseEl.className = 'astrocrash_fase f_' + fase;
                if (fase === 'apuestas') faseTxtEl.textContent = 'Fase de apuestas \u2014 la nave sale en:';
                else if (fase === 'vuelo') faseTxtEl.textContent = 'Vuelo \u2014 salt\u00e1 antes de que explote:';
                else faseTxtEl.textContent = '\u00a1Explot\u00f3! \u2014 nueva ronda en:';
        }

        function pintaBotones(fase) {
                betsEl.querySelectorAll('.astrocrash_bet').forEach(function (el) {
                        el.disabled = fase !== 'apuestas';
                });
        }

        /* ============================================================
           POLL del estado (700ms) — la unica fuente de verdad
           ============================================================ */
        function poll() {
                fetch('game.php?page=minijuegocrash&mode=estado', { credentials: 'same-origin' })
                        .then(function (r) { return r.json(); })
                        .then(function (d) {
                                if (!d || !d.ok) return;
                                S.d = d;
                                S.srvOff = d.now - Date.now() / 1000;
                                if (d.round_id !== S.roundId) {
                                        S.roundId = d.round_id;
                                        S.resShown = 0;
                                }
                                var faseAntes = S.fase;
                                S.fase = d.fase;
                                if (d.fase === 'apuestas' || d.fase === 'vuelo') S.vioVuelo = true; /* v7.48 */
                                S.launchAt = d.launch_at;
                                S.betEnd = d.bet_end;
                                S.finResult = d.fin_result;
                                escribeSaldo(d.saldo);
                                pintaChips(d.rondas);
                                pintaMine(d.apuestas, d.fase);
                                pintaFeed(d.apuestas);
                                pintaMisJugadas(d.mis_jugadas);
                                pintaBotones(d.fase);
                                pintaFase(d.fase);
                                /* v7.46 — boton ABORDAR TODO visible solo volando y con apuestas activas */
                                var nAct = 0;
                                (d.apuestas || []).forEach(function (b) {
                                        if (b.user_id === CFG.uid && b.status === 'activa') nAct++;
                                });
                                if (d.fase === 'vuelo' && nAct > 0) {
                                        allBtn.style.display = '';
                                        allBtn.disabled = false;
                                        allBtn.textContent = 'ABORDAR TODO (' + nAct + ')';
                                } else {
                                        allBtn.style.display = 'none';
                                }
                                if (d.fase === 'explotada') {
                                        pintaResultados(d);
                                        if (faseAntes !== 'explotada') {
                                                /* v7.48 — refresco automatico de la pagina al explotar la nave:
                                                   una sola vez por ronda y solo si esta pagina vio fases
                                                   anteriores (quien abre la pagina en plena explosion no
                                                   dispara refrescos en bucle). Al volver, el registro y el
                                                   saldo se re-muestran desde el server y se restituye el scroll. */
                                                if (S.vioVuelo && S.recargoRonda !== d.round_id) {
                                                        S.recargoRonda = d.round_id;
                                                        msgEl.className = 'astrocrash_msg bad';
                                                        msgEl.textContent = '\u00a1Explot\u00f3 a x' + d.crash.toFixed(2) + '\u00d7! Actualizando la p\u00e1gina...';
                                                        try { sessionStorage.setItem('astrocrashScroll', String(window.scrollY || 0)); } catch (e) {}
                                                        setTimeout(function () { window.location.reload(); }, 2500);
                                                } else {
                                                        msgEl.className = 'astrocrash_msg bad';
                                                        msgEl.textContent = '\u00a1Explot\u00f3 a x' + d.crash.toFixed(2) + '\u00d7! Mir\u00e1 el registro de la ronda';
                                                }
                                        }
                                } else {
                                        resBox.style.display = 'none';
                                }
                                if (d.fase === 'apuestas' && faseAntes !== 'apuestas') {
                                        msgEl.className = 'astrocrash_msg';
                                        msgEl.textContent = 'Nueva ronda: apuestas abiertas por ' + d.tapuestas + ' segundos';
                                }
                        })
                        .catch(function () {
                                msgEl.className = 'astrocrash_msg bad';
                                msgEl.textContent = 'Reconectando con el servidor...';
                        });
        }
        setInterval(poll, 700);
        poll();

        /* ============================================================
           APOSTAR: cada click de monto es UNA apuesta independiente
           ============================================================ */
        APUESTAS.forEach(function (b) {
                var btn = document.createElement('button');
                btn.className = 'astrocrash_bet';
                btn.textContent = (b >= 1000 ? (b / 1000) + 'K' : b) + ' DM';
                btn.addEventListener('click', function () {
                        if (S.fase !== 'apuestas' || S.busy) return;
                        S.busy = true;
                        var fd = new FormData();
                        fd.append('bet', b);
                        fetch('game.php?page=minijuegocrash&mode=apostar', { method: 'POST', body: fd, credentials: 'same-origin' })
                                .then(function (r) { return r.json(); })
                                .then(function (d) {
                                        S.busy = false;
                                        if (d.ok) {
                                                escribeSaldo(d.saldo);
                                                msgEl.className = 'astrocrash_msg ok';
                                                msgEl.textContent = 'Apuesta de ' + fmt(b) + ' DM en la ronda \u2014 pod\u00e9s agregar otra si quer\u00e9s';
                                        } else {
                                                msgEl.className = 'astrocrash_msg bad';
                                                msgEl.textContent = d.error === 'sin_saldo' ? 'No ten\u00e9s materia oscura para esa apuesta'
                                                        : (d.error === 'vuelo_iniciado' ? 'La nave ya sali\u00f3 \u2014 esper\u00e1 la pr\u00f3xima ronda'
                                                        : (d.error === 'muchas_apuestas' ? 'M\u00e1ximo ' + CFG.max_bets + ' apuestas activas por ronda'
                                                        : 'No se pudo apostar'));
                                        }
                                        poll();
                                })
                                .catch(function () { S.busy = false; });
                });
                betsEl.appendChild(btn);
        });

        /* ============================================================
           v7.46 — ABORDAR TODO: cobra TODAS las apuestas activas a la vez,
           al multiplicador de un solo instante del reloj del servidor.
           ============================================================ */
        allBtn.addEventListener('click', function () {
                if (allBtn.disabled || S.fase !== 'vuelo') return;
                allBtn.disabled = true;
                fetch('game.php?page=minijuegocrash&mode=abordartodo', { method: 'POST', credentials: 'same-origin' })
                        .then(function (r) { return r.json(); })
                        .then(function (d) {
                                if (d.ok) {
                                        escribeSaldo(d.saldo);
                                        msgEl.className = 'astrocrash_msg ok';
                                        msgEl.textContent = '\u00a1Abordaste ' + d.cobradas + ' apuesta' + (d.cobradas === 1 ? '' : 's') + ' a x' + d.multip.toFixed(2) + '! +' + fmt(d.total_premio) + ' DM \u2014 la nave sigue volando';
                                } else if (d.error === 'tarde') {
                                        msgEl.className = 'astrocrash_msg bad';
                                        msgEl.textContent = '\u00a1Demasiado tarde! La nave explot\u00f3 a x' + (d.crash || 0).toFixed(2);
                                } else if (d.error === 'sin_apuestas_activas') {
                                        msgEl.className = 'astrocrash_msg';
                                        msgEl.textContent = 'No ten\u00e9s apuestas activas en esta ronda';
                                } else {
                                        msgEl.className = 'astrocrash_msg bad';
                                        msgEl.textContent = 'No se pudo cobrar';
                                }
                                poll();
                        })
                        .catch(function () { allBtn.disabled = false; });
        });

        /* ============================================================
           ABORDAR por apuesta (cada apuesta se cobra por separado)
           El grafico NO se para: la nave sigue subiendo hasta explotar.
           ============================================================ */
        mineEl.addEventListener('click', function (e) {
                var btn = e.target.closest ? e.target.closest('.astrocrash_jump') : null;
                if (!btn || btn.disabled) return;
                if (S.fase !== 'vuelo') {
                        msgEl.className = 'astrocrash_msg';
                        msgEl.textContent = 'Solo pod\u00e9s saltar mientras la nave vuela';
                        return;
                }
                btn.disabled = true;
                var fd = new FormData();
                fd.append('bet_id', btn.getAttribute('data-bid'));
                fetch('game.php?page=minijuegocrash&mode=abordar', { method: 'POST', body: fd, credentials: 'same-origin' })
                        .then(function (r) { return r.json(); })
                        .then(function (d) {
                                if (d.ok) {
                                        escribeSaldo(d.saldo);
                                        msgEl.className = 'astrocrash_msg ok';
                                        msgEl.textContent = '\u00a1Saltaste a x' + d.multip.toFixed(2) + '! +' + fmt(d.premio) + ' DM \u2014 la nave sigue volando';
                                } else if (d.error === 'tarde') {
                                        msgEl.className = 'astrocrash_msg bad';
                                        msgEl.textContent = '\u00a1Demasiado tarde! La nave explot\u00f3 a x' + (d.crash || 0).toFixed(2);
                                } else if (d.error === 'ya_cobrada') {
                                        msgEl.className = 'astrocrash_msg';
                                        msgEl.textContent = 'Esa apuesta ya se cobr\u00f3';
                                } else {
                                        msgEl.className = 'astrocrash_msg bad';
                                        msgEl.textContent = 'No se pudo cobrar';
                                }
                                poll();
                        })
                        .catch(function () { btn.disabled = false; });
        });
})();
</script>

{/block}
