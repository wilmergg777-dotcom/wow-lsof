{block name="content"}
<div class="ws-cats commnav gamestopnav">
    {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
    <a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg> Pachinko</a>
    <a href="game.php?page=minijuegocrash" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg> Crash</a>
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
</div>

<style>
/* ============================================================
   ASTROIO — MINIJUEGO CRASH de la Cueva
   Prefijo: .astrocrash_   |   Apuestas de Materia Oscura
   v7.26: INTERFAZ 3D con el MISMO estilo del proyecto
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
	.astrocrash_body { grid-template-columns: 1fr; }
}
.astrocrash_board {
	background: linear-gradient(180deg, #3f7fe8 0%, #2b5fd0 45%, #1c3f9e 75%, #142a70 100%);
	border: 1px solid rgba(94, 180, 255, 0.28);
	border-radius: 14px;
	padding: 10px;
	position: relative;
	min-height: 360px;
	display: flex;
	flex-direction: column;
	box-shadow: inset 0 2px 14px rgba(0, 0, 0, 0.35), 0 6px 18px rgba(0, 0, 0, 0.45);
}
/* v7.29 — chips de historial como el casino de la foto */
.astrocrash_chips {
	display: flex;
	flex-wrap: nowrap;
	gap: 6px;
	overflow: hidden;
	margin: 2px 2px 8px;
	z-index: 2;
}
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
.astrocrash_mult.peto { color: #ff5566; text-shadow: 0 0 22px rgba(255, 85, 102, 0.6); }
.astrocrash_mult.retirado { color: #4ade80; text-shadow: 0 0 22px rgba(74, 222, 128, 0.5); }
.astrocrash_canvas { width: 100%; height: 300px; display: block; touch-action: manipulation; }
.astrocrash_panel { display: flex; flex-direction: column; gap: 10px; }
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
.astrocrash_bet.sel {
	background: linear-gradient(180deg, rgba(240, 192, 64, 0.32), rgba(160, 110, 20, 0.42));
	border-color: #f0c040;
	color: #ffe9a8;
	text-shadow: 0 0 6px rgba(255, 210, 90, 0.8);
	box-shadow: 0 0 14px rgba(240, 192, 64, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.2);
}
.astrocrash_play {
	width: 100%;
	background: linear-gradient(180deg, #46e893, #22b358);
	color: #04150a;
	border: 1px solid rgba(160, 255, 190, 0.8);
	border-radius: 10px;
	padding: 13px;
	font-size: 16px;
	font-weight: 800;
	cursor: pointer;
	box-shadow: 0 6px 18px rgba(46, 220, 130, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.35);
	text-shadow: 0 1px 0 rgba(255, 255, 255, 0.3);
	transition: transform .1s, box-shadow .12s;
}
.astrocrash_play:hover { transform: translateY(-1px); box-shadow: 0 8px 22px rgba(240, 192, 64, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.4); }
.astrocrash_play:disabled { opacity: .55; cursor: not-allowed; transform: none; }
.astrocrash_cashout {
	width: 100%;
	background: linear-gradient(180deg, #4ade80, #1f8f4a);
	color: #04150a;
	border: 1px solid rgba(160, 255, 190, 0.7);
	border-radius: 10px;
	padding: 13px;
	font-size: 16px;
	font-weight: 800;
	cursor: pointer;
	box-shadow: 0 6px 18px rgba(74, 222, 128, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.3);
	text-shadow: 0 1px 0 rgba(255, 255, 255, 0.25);
	display: none;
}
.astrocrash_hist {
	background: linear-gradient(180deg, rgba(10, 24, 44, 0.75), rgba(8, 16, 32, 0.85));
	border: 1px solid rgba(94, 180, 255, 0.25);
	border-radius: 14px;
	padding: 10px;
	box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.5);
	flex: 1;
	min-height: 90px;
}
.astrocrash_hist h4 { margin: 0 0 8px; font-size: 12px; color: #94a3b8; text-transform: uppercase; letter-spacing: .5px; }
.astrocrash_histrow { display: flex; justify-content: space-between; font-size: 12px; padding: 4px 0; border-bottom: 1px dashed rgba(148, 163, 184, .18); }
.astrocrash_histrow:last-child { border-bottom: none; }
.astrocrash_ganado { color: #4ade80; font-weight: 700; }
.astrocrash_perdido { color: #ff5566; font-weight: 700; }
.astrocrash_msg { min-height: 20px; font-size: 13px; color: #94a3b8; text-align: center; }
.astrocrash_msg.ok { color: #4ade80; font-weight: 700; }
.astrocrash_msg.bad { color: #ff5566; font-weight: 700; }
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
			{* v7.29 — chips de historial como el casino de la foto *}
			<div class="astrocrash_chips" id="astrocrashChips">
				{foreach $historial as $h}
				{if $h.multip}<span class="astrocrash_chip {if $h.multip >= 10}gold{elseif $h.multip >= 2}green{elseif $h.multip >= 1.2}gray{else}red{/if}">x{$h.multip}</span>{/if}
				{/foreach}
			</div>
			<div class="astrocrash_mult" id="astrocrashMult">1.00×</div>
			<canvas id="astrocrashCanvas" class="astrocrash_canvas" width="560" height="300"></canvas>
			<div class="astrocrash_msg" id="astrocrashMsg">Apuesta y salta antes de que pete el motor</div>
		</div>

		<div class="astrocrash_panel">
			<div class="astrocrash_bets" id="astrocrashBets"></div>
			<button class="astrocrash_play" id="astrocrashPlay">ABORDAR</button>
			<button class="astrocrash_cashout" id="astrocrashCash">RETIRARSE</button>
			<div class="astrocrash_hist">
				<h4>Últimas jugadas</h4>
				<div id="astrocrashHist">
					{foreach $historial as $h}
					<div class="astrocrash_histrow">
						<span>{if $h.tipo == 'win'}Retirada {elseif $h.tipo == 'bust'}Pete{/if}</span>
						<span>{if $h.tipo == 'win'}<span class="astrocrash_ganado">{$h.multip}× +{$h.premio - $h.bet|number}</span>{else}<span class="astrocrash_perdido">-{$h.bet|number}</span>{/if}</span>
					</div>
					{/foreach}
				</div>
			</div>
			<div class="astrocrash_rules">
				El multiplicador sube desde 1.00× y el motor puede petar en
				cualquier momento. Si te retiras antes del pete, ganas tu
				apuesta por el multiplicador del instante del salto; si no,
				la pierdes. El punto de explosión lo guarda el servidor y
				cada salto se valida ahí: no hay trampas.
			</div>
		</div>
	</div>
</div>

<script>
(function () {
	var saldo = {$saldo};
	var multEl = document.getElementById('astrocrashMult');
	var canvas = document.getElementById('astrocrashCanvas');
	var ctx = canvas.getContext('2d');
	var msgEl = document.getElementById('astrocrashMsg');
	var saldoEl = document.getElementById('astrocrashSaldo');
	var playBtn = document.getElementById('astrocrashPlay');
	var cashBtn = document.getElementById('astrocrashCash');
	var histEl = document.getElementById('astrocrashHist');
	var betsEl = document.getElementById('astrocrashBets');

	var apuesta = {$apuestas[0]};
	/* apuestas desde el servidor */
	var CFG = {$crashConfigJson};
	var APUESTAS = CFG.apuestas;

	/* ---- botones de apuesta ---- */
	APUESTAS.forEach(function (b, i) {
		var btn = document.createElement('button');
		btn.className = 'astrocrash_bet' + (i === 0 ? ' sel' : '');
		btn.textContent = (b >= 1000 ? (b / 1000) + 'K' : b) + ' DM';
		btn.addEventListener('click', function () {
			apuesta = b;
			betsEl.querySelectorAll('.astrocrash_bet').forEach(function (el) { el.classList.remove('sel'); });
			btn.classList.add('sel');
		});
		betsEl.appendChild(btn);
	});

	/* ---- curva (la MISMA que valida el servidor) ---- */
	function mult(t) { return Math.exp(0.045 * t); }

	var ronda = null; // token, crash, bet, t0, raf
	var graf = [];    // puntos [t, mult]

	/* ---- v7.29: escena tipo casino (foto de referencia): estrellas
	   titilantes, planeta curvado abajo, ejes (multiplicadores izq.,
	   segundos abajo), curva verde con brillo y cohete con llama
	   dibujado por código ---- */
	var estrellas = [];
	(function () {
		var seed = 1234567;
		function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
		for (var i = 0; i < 70; i++) estrellas.push([rnd() * 560, rnd() * 190, rnd() * 1.4 + 0.4, rnd() * Math.PI * 2]);
	})();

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
		var pc = ctx.createRadialGradient(W * 0.5, H + 170, 60, W * 0.5, H + 170, 260);
		pc.addColorStop(0, '#2f7ae0'); pc.addColorStop(.75, '#16336f'); pc.addColorStop(1, '#0e1f4a');
		ctx.fillStyle = pc;
		ctx.beginPath();
		ctx.arc(W * 0.5, H + 170, 250, 0, Math.PI * 2);
		ctx.fill();
		ctx.strokeStyle = 'rgba(120,220,255,.55)';
		ctx.lineWidth = 2;
		ctx.shadowColor = 'rgba(120,220,255,.8)';
		ctx.shadowBlur = 14;
		ctx.beginPath();
		ctx.arc(W * 0.5, H + 170, 250, 0, Math.PI * 2);
		ctx.stroke();
		ctx.shadowBlur = 0;
	}

	function cohete(x, y, ang, t) {
		ctx.save();
		ctx.translate(x, y);
		ctx.rotate(ang);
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
		ctx.font = '11px Segoe UI, sans-serif';
		ctx.fillStyle = 'rgba(255,255,255,.65)';
		ctx.strokeStyle = 'rgba(255,255,255,.16)';
		ctx.lineWidth = 1;
		for (var i = 1; i <= 4; i++) {
			var gy = H - 20 - (H - 40) * i / 4;
			ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
			ctx.textAlign = 'left';
			ctx.fillText((1 + (maxM - 1) * i / 4).toFixed(1) + 'x', 6, gy - 4);
		}
		for (var s = 2; s <= maxT; s += 2) {
			var gx = 10 + (W - 20) * s / maxT;
			ctx.textAlign = 'center';
			ctx.fillText(s + 's', gx, H - 6);
		}
		if (curva.length < 2) return;
		var pts = curva.map(function (pt) {
			return [10 + (W - 20) * pt[0] / maxT, H - 20 - (H - 40) * (pt[1] - 1) / Math.max(0.5, maxM - 1)];
		});
		ctx.strokeStyle = peteEn ? '#ff5566' : '#37e88f';
		ctx.shadowColor = peteEn ? 'rgba(255,85,102,.8)' : 'rgba(55,232,143,.75)';
		ctx.shadowBlur = 12;
		ctx.lineWidth = 3;
		ctx.beginPath();
		pts.forEach(function (pt, i) { if (i === 0) ctx.moveTo(pt[0], pt[1]); else ctx.lineTo(pt[0], pt[1]); });
		ctx.stroke();
		ctx.shadowBlur = 0;
		var n = pts.length, tip = pts[n - 1], prev = pts[Math.max(0, n - 6)];
		var ang = Math.atan2(tip[1] - prev[1], tip[0] - prev[0]) * 0.7;
		cohete(tip[0], tip[1], ang, Date.now());
	}

	function dibujaIdle() {
		var W = canvas.width, H = canvas.height;
		fondo();
		cohete(70, H - 36, -0.15, Date.now());
		ctx.fillStyle = 'rgba(255,255,255,.92)';
		ctx.font = 'bold 15px Segoe UI, sans-serif';
		ctx.textAlign = 'center';
		ctx.fillText('PULSA ABORDAR PARA DESPEGAR', W / 2, 64);
		ctx.font = '12px Segoe UI, sans-serif';
		ctx.fillStyle = 'rgba(255,255,255,.65)';
		ctx.fillText('El motor puede petar en cualquier momento: salta antes para ganar', W / 2, 86);
	}
	dibujaIdle();

	/* chips de historial en vivo, colores como la foto */
	var chipsEl = document.getElementById('astrocrashChips');
	function addChip(m) {
		if (!chipsEl || !m) return;
		var s = document.createElement('span');
		s.className = 'astrocrash_chip ' + (m >= 10 ? 'gold' : m >= 2 ? 'green' : m >= 1.2 ? 'gray' : 'red');
		s.textContent = 'x' + m.toFixed(2);
		chipsEl.insertBefore(s, chipsEl.firstChild);
		while (chipsEl.children.length > 9) chipsEl.removeChild(chipsEl.lastChild);
	}

	function anima(ts) {
		if (!ronda) return;
		var t = (ts - ronda.t0) / 1000;
		var m = mult(t);
		if (m >= ronda.crash) {
			m = ronda.crash;
			pete();
			return;
		}
		multEl.textContent = m.toFixed(2) + '×';
		graf.push([t, m]);
		dibuja(graf, false);
		ronda.raf = window.requestAnimationFrame(anima);
	}

	function pete() {
		if (!ronda) return;
		multEl.className = 'astrocrash_mult peto';
		multEl.textContent = ronda.crash.toFixed(2) + '×';
		graf.push([graf.length ? graf[graf.length - 1][0] + 0.1 : 0.1, ronda.crash]);
		dibuja(graf, true);
		addChip(ronda.crash);
		msgEl.className = 'astrocrash_msg bad';
		msgEl.textContent = '¡PETÓ a ' + ronda.crash.toFixed(2) + '×! Perdiste ' + ronda.bet.toLocaleString('de-DE') + ' DM';
		var row = document.createElement('div');
		row.className = 'astrocrash_histrow';
		row.innerHTML = '<span>Pete</span><span class="astrocrash_perdido">-' + ronda.bet.toLocaleString('de-DE') + '</span>';
		histEl.insertBefore(row, histEl.firstChild);
		while (histEl.children.length > 10) histEl.removeChild(histEl.lastChild);
		var fd = new FormData();
		fd.append('token', ronda.token);
		fetch('game.php?page=minijuegocrash&mode=bust', { method: 'POST', body: fd, credentials: 'same-origin' });
		finRonda();
	}

	function finRonda() {
		ronda = null;
		cashBtn.style.display = 'none';
		playBtn.style.display = '';
		playBtn.disabled = false;
	}

	function escribeSaldo(v) {
		saldo = v;
		saldoEl.textContent = v.toLocaleString('de-DE', { maximumFractionDigits: 0 });
	}

	playBtn.addEventListener('click', function () {
		if (ronda) return;
		if (apuesta > saldo) {
			msgEl.className = 'astrocrash_msg bad';
			msgEl.textContent = 'No tienes materia oscura para esa apuesta';
			return;
		}
		msgEl.className = 'astrocrash_msg';
		msgEl.textContent = 'Subiendo el multiplicador...';
		var fd = new FormData();
		fd.append('bet', apuesta);
		fetch('game.php?page=minijuegocrash&mode=start', { method: 'POST', body: fd, credentials: 'same-origin' })
			.then(function (r) { return r.json(); })
			.then(function (d) {
				if (!d.ok) {
					msgEl.className = 'astrocrash_msg bad';
					msgEl.textContent = d.error === 'sin_saldo' ? 'Materia oscura insuficiente'
						: (d.error === 'ronda_abierta' ? 'Ya tienes una ronda abierta' : 'No se pudo jugar');
					return;
				}
				escribeSaldo(d.saldo);
				graf = [];
				multEl.className = 'astrocrash_mult';
				multEl.textContent = '1.00×';
				ronda = { token: d.token, crash: d.crash, bet: d.bet, t0: performance.now(), raf: null };
				playBtn.style.display = 'none';
				cashBtn.style.display = '';
				ronda.raf = window.requestAnimationFrame(anima);
			})
			.catch(function () {
				msgEl.className = 'astrocrash_msg bad';
				msgEl.textContent = 'Sin conexión con el servidor';
			});
	});

	cashBtn.addEventListener('click', function () {
		if (!ronda) return;
		var betLocal = ronda.bet;
		var t = (performance.now() - ronda.t0) / 1000;
		var x100 = Math.floor(mult(t) * 100);
		var fd = new FormData();
		fd.append('token', ronda.token);
		fd.append('x100', x100);
		fetch('game.php?page=minijuegocrash&mode=cashout', { method: 'POST', body: fd, credentials: 'same-origin' })
			.then(function (r) { return r.json(); })
			.then(function (d) {
				if (d.ok) {
					multEl.className = 'astrocrash_mult retirado';
					multEl.textContent = d.multip.toFixed(2) + '×';
					msgEl.className = 'astrocrash_msg ok';
					msgEl.textContent = '¡Retirada a ' + d.multip.toFixed(2) + '×! +' + d.premio.toLocaleString('de-DE') + ' DM';
					escribeSaldo(d.saldo);
					var row = document.createElement('div');
					row.className = 'astrocrash_histrow';
					row.innerHTML = '<span>Retirada ' + d.multip.toFixed(2) + '×</span><span class="astrocrash_ganado">+' + (d.premio - betLocal).toLocaleString('de-DE') + '</span>';
					histEl.insertBefore(row, histEl.firstChild);
					while (histEl.children.length > 10) histEl.removeChild(histEl.lastChild);
					addChip(d.multip);
					window.cancelAnimationFrame(ronda.raf);
					finRonda();
					} else {
						/* demasiado tarde: ya explotó -> pintar el pete */
						multEl.className = 'astrocrash_mult peto';
						msgEl.className = 'astrocrash_msg bad';
						msgEl.textContent = '¡Demasiado tarde! El motor petó a ' + (d.crash || ronda.crash).toFixed(2) + '×';
						addChip(d.crash || ronda.crash);
					window.cancelAnimationFrame(ronda.raf);
					finRonda();
				}
			});
	});
})();
</script>
{/block}
