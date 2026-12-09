{block name="content"}
<div class="ws-cats commnav gamestopnav">
    {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
    <a href="game.php?page=minijuegopachinko" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg> Pachinko</a>
    <a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg> Crash</a>
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
</div>

<style>
/* ============================================================
   ASTROIO — MINIJUEGO PACHINKO (Plinko de la Cueva)
   Prefijo: .astropac_   |   Apuestas de Materia Oscura
   v7.26: INTERFAZ 3D con el MISMO estilo del proyecto
   (panel y botones w3d: gradiente azul, borde cian, relieve)
   ============================================================ */
.astropac_wrap {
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
.astropac_head {
	display: flex;
	align-items: center;
	justify-content: space-between;
	flex-wrap: wrap;
	gap: 10px;
	margin-bottom: 14px;
}
.astropac_title {
	font-size: 18px;
	font-weight: 700;
	color: #bfe4ff;
	letter-spacing: .5px;
	display: flex;
	align-items: center;
	gap: 8px;
	text-shadow: 0 0 10px rgba(120, 210, 255, 0.5);
}
.astropac_saldo {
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
.astropac_saldo .astropac_saldonum { color: #fff; }
.astropac_body {
	display: grid;
	grid-template-columns: minmax(0, 1fr) 220px;
	gap: 14px;
}
@media (max-width: 760px) {
	.astropac_body { grid-template-columns: 1fr; }
}
.astropac_board {
	background: linear-gradient(180deg, rgba(10, 24, 44, 0.9), rgba(8, 16, 32, 0.92));
	border: 1px solid rgba(94, 180, 255, 0.28);
	border-radius: 14px;
	padding: 10px;
	position: relative;
	box-shadow: inset 0 2px 14px rgba(0, 0, 0, 0.6), 0 6px 18px rgba(0, 0, 0, 0.45);
}
.astropac_canvas {
	width: 100%;
	display: block;
	height: auto;
	touch-action: manipulation;
}
.astropac_panel {
	display: flex;
	flex-direction: column;
	gap: 10px;
}
.astropac_bets {
	display: grid;
	grid-template-columns: repeat(3, 1fr);
	gap: 6px;
}
@media (max-width: 420px) {
	.astropac_bets { grid-template-columns: repeat(2, 1fr); }
}
.astropac_bet {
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
.astropac_bet:hover { transform: translateY(-1px); box-shadow: 0 0 16px rgba(80, 180, 255, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.18); }
.astropac_bet.sel {
	background: linear-gradient(180deg, rgba(240, 192, 64, 0.32), rgba(160, 110, 20, 0.42));
	border-color: #f0c040;
	color: #ffe9a8;
	text-shadow: 0 0 6px rgba(255, 210, 90, 0.8);
	box-shadow: 0 0 14px rgba(240, 192, 64, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.2);
}
/* v7.26: SELECTOR de cuántas bolas tirar (1-10, salen una detrás de otra) */
.astropac_balls_label {
	font-size: 12px;
	color: #8fb8d8;
	text-transform: uppercase;
	letter-spacing: .5px;
	margin-top: 2px;
}
.astropac_balls {
	display: grid;
	grid-template-columns: repeat(5, 1fr);
	gap: 6px;
}
.astropac_ball {
	background: linear-gradient(180deg, rgba(40, 130, 210, 0.5), rgba(20, 70, 130, 0.6));
	border: 1px solid rgba(110, 210, 255, 0.55);
	color: #eaf6ff;
	border-radius: 10px;
	padding: 8px 2px;
	font-size: 14px;
	font-weight: 800;
	cursor: pointer;
	text-shadow: 0 0 6px rgba(120, 210, 255, 0.7);
	box-shadow: 0 0 10px rgba(60, 160, 255, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.12);
	transition: all .12s;
}
.astropac_ball:hover { transform: translateY(-1px); }
.astropac_ball.sel {
	background: linear-gradient(180deg, rgba(240, 192, 64, 0.32), rgba(160, 110, 20, 0.42));
	border-color: #f0c040;
	color: #ffe9a8;
	text-shadow: 0 0 6px rgba(255, 210, 90, 0.8);
	box-shadow: 0 0 14px rgba(240, 192, 64, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.2);
}
.astropac_coste {
	font-size: 13px;
	font-weight: 700;
	color: #bfe4ff;
	text-align: center;
	background: rgba(10, 24, 44, 0.6);
	border: 1px dashed rgba(94, 180, 255, 0.35);
	border-radius: 10px;
	padding: 7px;
}
.astropac_coste b { color: #ffe9a8; text-shadow: 0 0 6px rgba(255, 210, 90, 0.6); }
/* v7.28: steppers FILAS / BOLAS (− N +) como el Plinko de la foto */
.astropac_steps {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 8px;
}
@media (max-width: 420px) { .astropac_steps { grid-template-columns: 1fr; } }
.astropac_stepper {
	display: flex;
	align-items: stretch;
	justify-content: space-between;
	background: linear-gradient(180deg, rgba(10, 24, 44, 0.7), rgba(8, 16, 32, 0.85));
	border: 1px solid rgba(94, 180, 255, 0.3);
	border-radius: 10px;
	overflow: hidden;
}
.astropac_stepper button {
	width: 40px;
	background: linear-gradient(180deg, rgba(40, 130, 210, 0.5), rgba(20, 70, 130, 0.6));
	border: none;
	border-right: 1px solid rgba(110, 210, 255, 0.35);
	color: #eaf6ff;
	font-size: 18px;
	font-weight: 800;
	cursor: pointer;
	text-shadow: 0 0 6px rgba(120, 210, 255, 0.7);
}
.astropac_stepper button:last-child { border-right: none; border-left: 1px solid rgba(110, 210, 255, 0.35); }
.astropac_stepper button:active { transform: scale(0.94); }
.astropac_stepper span {
	flex: 1;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 16px;
	font-weight: 800;
	color: #fff;
	text-shadow: 0 0 8px rgba(120, 210, 255, 0.6);
}
.astropac_play {
	width: 100%;
	background: linear-gradient(180deg, #f7c948, #c78f1e);
	color: #1a1005;
	border: 1px solid rgba(255, 230, 150, 0.8);
	border-radius: 10px;
	padding: 13px;
	font-size: 16px;
	font-weight: 800;
	cursor: pointer;
	box-shadow: 0 6px 18px rgba(240, 192, 64, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.35);
	text-shadow: 0 1px 0 rgba(255, 255, 255, 0.3);
	transition: transform .1s, box-shadow .12s;
}
.astropac_play:hover { transform: translateY(-1px); box-shadow: 0 8px 22px rgba(240, 192, 64, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.4); }
.astropac_play:disabled {
	opacity: .55;
	cursor: not-allowed;
	transform: none;
}
.astropac_hist {
	background: linear-gradient(180deg, rgba(10, 24, 44, 0.75), rgba(8, 16, 32, 0.85));
	border: 1px solid rgba(94, 180, 255, 0.25);
	border-radius: 14px;
	padding: 10px;
	flex: 1;
	min-height: 90px;
	box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.5);
}
.astropac_hist h4 {
	margin: 0 0 8px;
	font-size: 12px;
	color: #94a3b8;
	text-transform: uppercase;
	letter-spacing: .5px;
}
.astropac_histrow {
	display: flex;
	justify-content: space-between;
	font-size: 12px;
	padding: 4px 0;
	border-bottom: 1px dashed rgba(148, 163, 184, .18);
}
.astropac_histrow:last-child { border-bottom: none; }
.astropac_ganado { color: #4ade80; font-weight: 700; }
.astropac_perdido { color: #ff5566; font-weight: 700; }
.astropac_msg {
	min-height: 20px;
	font-size: 13px;
	color: #94a3b8;
	text-align: center;
}
.astropac_msg.ok { color: #4ade80; font-weight: 700; }
.astropac_msg.bad { color: #ff5566; font-weight: 700; }
.astropac_rules {
	font-size: 12px;
	color: #8fb8d8;
	line-height: 1.5;
	background: linear-gradient(180deg, rgba(10, 24, 44, 0.7), rgba(8, 16, 32, 0.8));
	border: 1px dashed rgba(94, 180, 255, 0.3);
	border-radius: 12px;
	padding: 10px;
}
</style>

<div class="astropac_wrap">
	<div class="astropac_head">
		<div class="astropac_title">
			<svg class="mico" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg>
			Pachinko Pirata
		</div>
		<div class="astropac_saldo">
			<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6l1 4-4 5-4-5z"/><path d="M12 12v9"/></svg>
			Materia oscura: <span class="astropac_saldonum" id="astropacSaldo">{shortly_number($saldo)}</span>
		</div>
	</div>

	<div class="astropac_body">
		<div class="astropac_board">
			<canvas id="astropacCanvas" class="astropac_canvas" width="560" height="520"></canvas>
			<div class="astropac_msg" id="astropacMsg">Elige una apuesta y tira la bola</div>
		</div>

	<div class="astropac_panel">
		<div class="astropac_bets" id="astropacBets"></div>
		<div class="astropac_balls_label">Dificultad</div>
		<div class="astropac_balls" id="astropacDif" style="grid-template-columns: repeat(4, 1fr);"></div>
		<div class="astropac_steps">
			<div class="astropac_step">
				<div class="astropac_balls_label">Filas</div>
				<div class="astropac_stepper">
					<button type="button" id="astropacFilaMenos">−</button>
					<span id="astropacFilaNum">9</span>
					<button type="button" id="astropacFilaMas">+</button>
				</div>
			</div>
			<div class="astropac_step">
				<div class="astropac_balls_label">Bolas (salen todas a la vez)</div>
				<div class="astropac_stepper">
					<button type="button" id="astropacBolaMenos">−</button>
					<span id="astropacBolaNum">1</span>
					<button type="button" id="astropacBolaMas">+</button>
				</div>
			</div>
		</div>
		<div class="astropac_coste" id="astropacCoste">Coste total: <b>100 DM</b></div>
		<button class="astropac_play" id="astropacPlay">TIRAR</button>
			<div class="astropac_hist">
				<h4>Últimas jugadas</h4>
				<div id="astropacHist">
					{foreach $historial as $h}
					<div class="astropac_histrow">
						<span>{$h.bet|number} DM</span>
						<span>{if $h.premio >= $h.bet}<span class="astropac_ganado">+{$h.premio - $h.bet|number}</span>{else}<span class="astropac_perdido">-{$h.bet - $h.premio|number}</span>{/if}</span>
					</div>
					{/foreach}
				</div>
			</div>
			<div class="astropac_rules">
				Cada casilla multiplica tu apuesta: las de los bordes pagan más
				(8.9×, 3×) y las del centro son las más frecuentes (0.5×).
				La bola la tiran los dados del servidor: nada de trucos.
			</div>
		</div>
	</div>
</div>

<script>
(function () {
	var CFG = {$plinkoConfigJson};
	var FILAS = CFG.filas;
	var MULTS = {$multiplicadores};
	var saldo = {$saldo};

	var canvas = document.getElementById('astropacCanvas');
	var ctx = canvas.getContext('2d');
	var msgEl = document.getElementById('astropacMsg');
	var saldoEl = document.getElementById('astropacSaldo');
	var playBtn = document.getElementById('astropacPlay');
	var histEl = document.getElementById('astropacHist');
	var betsEl = document.getElementById('astropacBets');

	/* ---- apuestas ---- */
	var apuesta = CFG.apuestas[0]; /* v7.26: la MINIMA es 100 DM (primera del servidor) */
	CFG.apuestas.forEach(function (b, i) {
		var btn = document.createElement('button');
		btn.className = 'astropac_bet' + (i === 0 ? ' sel' : '');
		btn.textContent = (b >= 1000 ? (b / 1000) + 'K' : b) + ' DM';
		btn.addEventListener('click', function () {
			apuesta = b;
			betsEl.querySelectorAll('.astropac_bet').forEach(function (el) { el.classList.remove('sel'); });
			btn.classList.add('sel');
			pintaCoste();
		});
		betsEl.appendChild(btn);
	});

	/* ---- v7.28: DIFICULTAD (Bajo/Medio/Alto/Experto) + STEPPERS de
	   FILAS (8-12) y BOLAS (1-10) como el Plinko de la foto. Cada
	   cambio pide al SERVIDOR la configuracion real (mode=info) y el
	   tablero se redibuja con los multiplicadores oficiales. ---- */
	var costeEl = document.getElementById('astropacCoste');
	var bolasN = 1;
	var filasN = CFG.filas;
	var dificultad = 'medio';
	var DIFS = [['bajo', 'Bajo'], ['medio', 'Medio'], ['alto', 'Alto'], ['experto', 'Experto']];

	function costeTotal() { return apuesta * bolasN; }
	function pintaCoste() {
		costeEl.innerHTML = 'Coste total: <b>' + costeTotal().toLocaleString('de-DE') + ' DM</b>'
			+ ' (' + bolasN + ' bola' + (bolasN > 1 ? 's' : '') + ' × ' + apuesta + ' DM)';
	}

	/* Dificultad segmentada */
	var difEl = document.getElementById('astropacDif');
	DIFS.forEach(function (par, i) {
		var btn = document.createElement('button');
		btn.className = 'astropac_ball' + (par[0] === dificultad ? ' sel' : '');
		btn.textContent = par[1];
		btn.addEventListener('click', function () {
			dificultad = par[0];
			difEl.querySelectorAll('.astropac_ball').forEach(function (el) { el.classList.remove('sel'); });
			btn.classList.add('sel');
			pideInfo();
		});
		difEl.appendChild(btn);
	});

	/* Steppers FILAS y BOLAS */
	var filaNum = document.getElementById('astropacFilaNum');
	var bolaNum = document.getElementById('astropacBolaNum');
	function setFilas(n) {
		filasN = Math.min(12, Math.max(8, n));
		filaNum.textContent = filasN;
		pideInfo();
	}
	function setBolas(n) {
		bolasN = Math.min(10, Math.max(1, n));
		bolaNum.textContent = bolasN;
		pintaCoste();
	}
	document.getElementById('astropacFilaMenos').addEventListener('click', function () { setFilas(filasN - 1); });
	document.getElementById('astropacFilaMas').addEventListener('click', function () { setFilas(filasN + 1); });
	document.getElementById('astropacBolaMenos').addEventListener('click', function () { setBolas(bolasN - 1); });
	document.getElementById('astropacBolaMas').addEventListener('click', function () { setBolas(bolasN + 1); });

	/* Configuracion oficial del servidor para filas+dificultad */
	function aplicaInfo(d) {
		if (!d || !d.ok) return;
		FILAS = d.filas;
		MULTS = d.multiplicadores;
		filaNum.textContent = FILAS;
		recalculaGeo();
		draw(null, null);
	}
	function pideInfo() {
		fetch('game.php?page=minijuegopachinko&mode=info&filas=' + filasN + '&dif=' + dificultad, { credentials: 'same-origin' })
			.then(function (r) { return r.json(); })
			.then(aplicaInfo)
			.catch(function () {});
	}
	pintaCoste();

	/* ---- geometria del tablero: PIRÁMIDE como el Plinko de la foto ---- */
	function W() { return canvas.width; }
	function H() { return canvas.height; }
	var topY = 40;
	var pegY0 = 90;
	var pegGapY = Math.floor((H() - 150 - pegY0) / FILAS);
	var pegGapX = W() / (FILAS + 3);
	var centerX = W() / 2;

	/* v7.29: al cambiar las FILAS el tablero se recalcula entero */
	function recalculaGeo() {
		pegY0 = 90;
		pegGapY = Math.floor((H() - 150 - pegY0) / FILAS);
		pegGapX = W() / (FILAS + 3);
		centerX = W() / 2;
	}

	function slotX(k) { return centerX + (k - FILAS / 2) * pegGapX; }
	function slotY() { return pegY0 + FILAS * pegGapY + 24; }
	/* v7.29 — clavijas en PIRÁMIDE: la fila f tiene f+3 clavijas
	   centradas (3 arriba → FILAS+2 abajo); los espacios de la última
	   fila son exactamente los FILAS+1 slots de multiplicadores. */
	function pegsFila(f) {
		var n = f + 3;
		var arr = [];
		for (var i = 0; i < n; i++) arr.push(centerX + (i - (n - 1) / 2) * pegGapX);
		return arr;
	}

	/* v7.29 — bolas paralelas: cada bola activa vive aquí y un ÚNICO
	   bucle de animación las dibuja TODAS a la vez */
	var bolas = [];
	var destellos = [];
	var rafActivo = false;

	/* ---- dibujo ---- */
	function colorSlot(k) {
		var m = MULTS[k];
		/* paleta de la foto del Plinko: bordes rojos, medios naranjas,
		   centro azul oscuro */
		if (m >= 5) return '#ef4444';
		if (m >= 2) return '#f97316';
		if (m >= 1) return '#fb923c';
		if (m >= 0.7) return '#38bdf8';
		return '#2563eb';
	}

	function drawBoard() {
		ctx.clearRect(0, 0, W(), H());
		/* clavijas en PIRÁMIDE */
		ctx.fillStyle = '#e8eef5';
		ctx.shadowColor = 'rgba(255,255,255,0.9)';
		ctx.shadowBlur = 6;
		for (var f = 0; f < FILAS; f++) {
			var y = pegY0 + f * pegGapY;
			var xs = pegsFila(f);
			for (var i = 0; i < xs.length; i++) {
				ctx.beginPath();
				ctx.arc(xs[i], y, 4.5, 0, Math.PI * 2);
				ctx.fill();
			}
		}
		ctx.shadowBlur = 0;
		/* casillas rellenas como la foto: bordes rojos, medios naranjas,
		   centro azul, texto blanco */
		for (var k = 0; k <= FILAS; k++) {
			var x = slotX(k);
			ctx.fillStyle = colorSlot(k);
			ctx.beginPath();
			ctx.roundRect ? ctx.roundRect(x - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26, 6)
			              : ctx.rect(x - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26);
			ctx.fill();
			ctx.fillStyle = '#ffffff';
			ctx.font = 'bold 12px Segoe UI, sans-serif';
			ctx.textAlign = 'center';
			ctx.fillText(MULTS[k] + 'x', x, slotY() + 12);
		}
	}

	function pintaBola(x, y) {
		ctx.fillStyle = '#ffcc55';
		ctx.beginPath();
		ctx.arc(x, y, 7, 0, Math.PI * 2);
		ctx.fill();
		ctx.strokeStyle = '#fff8dc';
		ctx.stroke();
	}

	/* bucle único: tablero + TODAS las bolas + destellos de premio */
	function tick(ts) {
		drawBoard();
		for (var i = bolas.length - 1; i >= 0; i--) {
			var b = bolas[i];
			if (b.t0 === null) b.t0 = ts;
			var p = Math.min(1, (ts - b.t0) / b.dur);
			var der = b.path.charAt(b.fila) === 'R';
			var destX = b.x + (der ? pegGapX / 2 : -pegGapX / 2);
			var destY = pegY0 + b.fila * pegGapY;
			var px = b.x + (destX - b.x) * p;
			var py = b.y + (destY - b.y) * p + Math.sin(p * Math.PI) * 10;
			pintaBola(px, py);
			if (p >= 1) {
				b.x = destX; b.y = destY; b.fila++; b.t0 = null;
				if (b.fila >= b.total) {
					bolas.splice(i, 1);
					bolaTerminada(b); /* destello + historial + recuento */
				}
			}
		}
		for (var j = destellos.length - 1; j >= 0; j--) {
			var d = destellos[j];
			ctx.fillStyle = colorSlot(d.casilla) + '55';
			ctx.fillRect(slotX(d.casilla) - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26);
			ctx.fillStyle = '#ffcc55';
			ctx.beginPath();
			ctx.arc(slotX(d.casilla), slotY() + 4, 7, 0, Math.PI * 2);
			ctx.fill();
			if (ts - d.t > 450) destellos.splice(j, 1);
		}
		if (bolas.length || destellos.length) {
			window.requestAnimationFrame(tick);
		} else {
			rafActivo = false;
		}
	}

	function arrancaRaf() {
		if (!rafActivo) { rafActivo = true; window.requestAnimationFrame(tick); }
	}

	drawBoard();

	/* ---- animación PARALELA: cada bola cae siguiendo SU path del
	   servidor; todas avanzan a la vez en el mismo bucle ---- */
	function animarParalela(path, casilla, premio, alTerminar) {
		bolas.push({
			path: path, casilla: casilla, premio: premio, alTerminar: alTerminar,
			fila: 0, x: centerX, y: topY + 10, t0: null,
			dur: 260, total: path.length
		});
		arrancaRaf();
	}

	function bolaTerminada(b) {
		destellos.push({ casilla: b.casilla, t: performance.now() });
		arrancaRaf();
		b.alTerminar(b.premio);
	}

	/* ---- v7.29: jugada PARALELA ----
	   TIRAR lanza TODAS las bolas elegidas A LA VEZ: las peticiones al
	   servidor y las animaciones van en paralelo, SIN esperar a que una
	   bola llegue al fondo para lanzar la siguiente (si marcas 5, salen
	   5 bolas a la vez). El saldo se comprueba antes (apuesta × bolas);
	   cada bola lleva su propia cuenta y su propio historial. */
	var jugando = false;
	playBtn.addEventListener('click', function () {
		if (jugando) return;

		var total = costeTotal();
		if (total > saldo) {
			msgEl.className = 'astropac_msg bad';
			msgEl.textContent = 'No tienes materia oscura suficiente: tirar ' + bolasN
				+ ' bola' + (bolasN > 1 ? 's' : '') + ' de ' + apuesta + ' DM cuesta '
				+ total.toLocaleString('de-DE') + ' DM y tienes ' + Math.floor(saldo).toLocaleString('de-DE') + ' DM';
			return;
		}

		jugando = true;
		playBtn.disabled = true;
		msgEl.className = 'astropac_msg';
		msgEl.textContent = bolasN + ' bola' + (bolasN > 1 ? 's' : '') + ' cayendo a la vez...';

		var premioTotal = 0;
		var terminadas = 0;
		var fallos = 0;

		function cierraUna(premio) {
			terminadas++;
			if (premio !== null) premioTotal += premio;
			/* cuando TODAS las bolas resolvieron (animación o fallo) */
			if (terminadas + fallos >= bolasN) {
				if (fallos >= bolasN) {
					msgEl.className = 'astropac_msg bad';
					msgEl.textContent = 'Se acabó tu materia oscura. Actualizando tu saldo...';
					setTimeout(function () { location.reload(); }, 1600);
					return;
				}
				msgEl.className = 'astropac_msg ' + (premioTotal >= total ? 'ok' : 'bad');
				msgEl.textContent = 'Terminaste las ' + bolasN + ' bola' + (bolasN > 1 ? 's' : '')
					+ ': ganaste ' + premioTotal.toLocaleString('de-DE') + ' DM de ' + total.toLocaleString('de-DE')
					+ ' DM apostados. Actualizando tu materia oscura...';
				setTimeout(function () { location.reload(); }, 1400);
			}
		}

		for (var i = 1; i <= bolasN; i++) {
			(function () {
				var fd = new FormData();
				fd.append('bet', apuesta);
				fd.append('filas', filasN);
				fd.append('dif', dificultad);
				fetch('game.php?page=minijuegopachinko&mode=play', { method: 'POST', body: fd, credentials: 'same-origin' })
					.then(function (r) { return r.json(); })
					.then(function (d) {
						if (!d.ok) {
							fallos++;
							cierraUna(null);
							return;
						}
						saldo = d.saldo;
						saldoEl.textContent = Math.floor(d.saldo).toLocaleString('de-DE', { maximumFractionDigits: 0 });
						var neto = d.premio - apuesta;
						/* historial en vivo, una fila por bola */
						var row = document.createElement('div');
						row.className = 'astropac_histrow';
						row.innerHTML = '<span>' + apuesta + ' DM → ' + d.multiplicador + '×</span><span class="'
							+ (neto >= 0 ? 'astropac_ganado' : 'astropac_perdido') + '">'
							+ (neto >= 0 ? '+' : '-') + Math.abs(neto).toLocaleString('de-DE') + '</span>';
						histEl.insertBefore(row, histEl.firstChild);
						while (histEl.children.length > 10) histEl.removeChild(histEl.lastChild);
						animarParalela(d.path, d.casilla, d.premio, function (premio) {
							cierraUna(premio);
						});
					})
					.catch(function () {
						fallos++;
						cierraUna(null);
					});
			})();
		}
	});
})();
</script>
{/block}
