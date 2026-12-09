{block name="content"}
<div class="ws-cats commnav gamestopnav">
    {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOPACHINKO)}<a href="game.php?page=minijuegopachinko" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg> Pachinko</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOCRASH)}<a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg> Crash</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
</div>

<style>
/* ============================================================
   ASTROIO — MINIJUEGO PACHINKO (Plinko de la Cueva)
   Prefijo: .astropac_   |   Apuestas de Materia Oscura
   ============================================================ */
.astropac_wrap {
	background: rgba(15, 23, 42, 0.75);
	backdrop-filter: blur(6px);
	-webkit-backdrop-filter: blur(6px);
	border: 1px solid #1e293b;
	border-radius: 12px;
	padding: 15px;
	box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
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
	margin-bottom: 12px;
}
.astropac_title {
	font-size: 18px;
	font-weight: 700;
	color: #f0c040;
	display: flex;
	align-items: center;
	gap: 8px;
}
.astropac_saldo {
	display: flex;
	align-items: center;
	gap: 6px;
	background: rgba(80, 40, 120, 0.35);
	border: 1px solid rgba(170, 68, 255, 0.5);
	border-radius: 999px;
	padding: 6px 14px;
	color: #dd99ff;
	font-weight: 700;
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
	background: rgba(10, 16, 30, 0.85);
	border: 1px solid #1e293b;
	border-radius: 10px;
	padding: 10px;
	position: relative;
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
	background: rgba(30, 41, 59, 0.8);
	border: 1px solid #2b3b52;
	color: #cbd5e1;
	border-radius: 8px;
	padding: 8px 4px;
	font-size: 13px;
	font-weight: 600;
	cursor: pointer;
	transition: all .15s;
}
.astropac_bet:hover { border-color: #f0c040; color: #fff; }
.astropac_bet.sel {
	background: rgba(240, 192, 64, 0.18);
	border-color: #f0c040;
	color: #f0c040;
	box-shadow: 0 0 10px rgba(240, 192, 64, 0.25);
}
.astropac_play {
	width: 100%;
	background: linear-gradient(180deg, #f7c948, #d69e2e);
	color: #1a1005;
	border: none;
	border-radius: 10px;
	padding: 13px;
	font-size: 16px;
	font-weight: 800;
	cursor: pointer;
	box-shadow: 0 4px 14px rgba(240, 192, 64, 0.35);
	transition: transform .1s;
}
.astropac_play:hover { transform: translateY(-1px); }
.astropac_play:disabled {
	opacity: .55;
	cursor: not-allowed;
	transform: none;
}
.astropac_hist {
	background: rgba(30, 41, 59, 0.55);
	border: 1px solid #1e293b;
	border-radius: 10px;
	padding: 10px;
	flex: 1;
	min-height: 90px;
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
	color: #7d8ba1;
	line-height: 1.5;
	background: rgba(30, 41, 59, 0.4);
	border-radius: 10px;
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
			<button class="astropac_play" id="astropacPlay">TIRAR LA BOLA</button>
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
	var apuesta = CFG.apuestas[0];
	CFG.apuestas.forEach(function (b, i) {
		var btn = document.createElement('button');
		btn.className = 'astropac_bet' + (i === 0 ? ' sel' : '');
		btn.textContent = (b >= 1000 ? (b / 1000) + 'K' : b) + ' DM';
		btn.addEventListener('click', function () {
			apuesta = b;
			betsEl.querySelectorAll('.astropac_bet').forEach(function (el) { el.classList.remove('sel'); });
			btn.classList.add('sel');
		});
		betsEl.appendChild(btn);
	});

	/* ---- geometria del tablero ---- */
	function W() { return canvas.width; }
	function H() { return canvas.height; }
	var topY = 40;
	var pegY0 = 90;
	var pegGapY = Math.floor((H() - 150 - pegY0) / FILAS);
	var pegGapX = W() / (FILAS + 3);
	var centerX = W() / 2;

	function slotX(k) { return centerX + (k - FILAS / 2) * pegGapX; }
	function slotY() { return pegY0 + FILAS * pegGapY + 24; }

	/* ---- dibujo ---- */
	function colorSlot(k) {
		var m = MULTS[k];
		if (m >= 8) return '#4ade80';
		if (m >= 3) return '#f0c040';
		if (m >= 1) return '#38bdf8';
		return '#64748b';
	}

	function draw(ballX, ballY) {
		ctx.clearRect(0, 0, W(), H());
		/* clavijas */
		ctx.fillStyle = '#94a3b8';
		for (var f = 0; f < FILAS; f++) {
			var y = pegY0 + f * pegGapY;
			var offset = (f % 2 === 0) ? 0 : pegGapX / 2;
			var n = Math.floor((W() - 40) / pegGapX) - 1;
			for (var i = 0; i <= n; i++) {
				ctx.beginPath();
				ctx.arc(20 + offset + i * pegGapX, y, 4, 0, Math.PI * 2);
				ctx.fill();
			}
		}
		/* casillas */
		for (var k = 0; k <= FILAS; k++) {
			var x = slotX(k);
			ctx.fillStyle = colorSlot(k);
			ctx.font = 'bold 12px Segoe UI, sans-serif';
			ctx.textAlign = 'center';
			ctx.fillText(MULTS[k] + 'x', x, slotY() - 12);
			ctx.strokeStyle = colorSlot(k);
			ctx.lineWidth = 2;
			ctx.beginPath();
			ctx.roundRect ? ctx.roundRect(x - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26, 6)
			              : ctx.rect(x - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26);
			ctx.stroke();
		}
		/* bola */
		if (ballX !== null) {
			ctx.fillStyle = '#ffcc55';
			ctx.beginPath();
			ctx.arc(ballX, ballY, 7, 0, Math.PI * 2);
			ctx.fill();
			ctx.strokeStyle = '#fff8dc';
			ctx.stroke();
		}
	}

	draw(null, null);

	/* ---- animacion de la caida siguiendo el path del servidor ---- */
	function animar(path, casilla, premio) {
		return new Promise(function (done) {
			var fila = 0;
			var x = centerX;
			var y = topY + 10;
			var t0 = null;
			var durFila = 260;

			function paso(ts) {
				if (t0 === null) t0 = ts;
				var p = Math.min(1, (ts - t0) / durFila);
				var der = path.charAt(fila) === 'R';
				var destX = x + (der ? pegGapX / 2 : -pegGapX / 2);
				var destY = pegY0 + fila * pegGapY;
				/* rebote: baja y lateral con seno */
				var px = x + (destX - x) * p;
				var py = y + (destY - y) * p + Math.sin(p * Math.PI) * 10;
				draw(px, py);
				if (p >= 1) {
					x = destX;
					y = destY;
					fila++;
					t0 = null;
					if (fila >= FILAS) {
						caidaFinal(casilla, premio);
						done();
						return;
					}
				}
				window.requestAnimationFrame(paso);
			}
			window.requestAnimationFrame(paso);
		});
	}

	function caidaFinal(casilla, premio) {
		var x = slotX(casilla);
		var y = slotY() - 10;
		var t0 = null;
		function paso(ts) {
			if (t0 === null) t0 = ts;
			var p = Math.min(1, (ts - t0) / 220);
			draw(x, y + p * 14);
			if (p >= 1) {
				/* brillo de la casilla */
				ctx.fillStyle = colorSlot(casilla) + '55';
				ctx.fillRect(slotX(casilla) - pegGapX / 2 + 3, slotY() - 6, pegGapX - 6, 26);
				ctx.fillStyle = '#ffcc55';
				ctx.beginPath();
				ctx.arc(x, y + 14, 7, 0, Math.PI * 2);
				ctx.fill();
				return;
			}
			window.requestAnimationFrame(paso);
		}
		window.requestAnimationFrame(paso);
	}

	/* ---- jugada ---- */
	var jugando = false;
	playBtn.addEventListener('click', function () {
		if (jugando) return;
		jugando = true;
		playBtn.disabled = true;
		msgEl.className = 'astropac_msg';
		msgEl.textContent = 'La bola está cayendo...';
		if (apuesta > saldo) {
			msgEl.className = 'astropac_msg bad';
			msgEl.textContent = 'No tienes materia oscura para esa apuesta';
			jugando = false;
			playBtn.disabled = false;
			return;
		}
		var fd = new FormData();
		fd.append('bet', apuesta);
		fetch('game.php?page=minijuegopachinko&mode=play', { method: 'POST', body: fd, credentials: 'same-origin' })
			.then(function (r) { return r.json(); })
			.then(function (d) {
				if (!d.ok) {
					msgEl.className = 'astropac_msg bad';
					msgEl.textContent = d.error === 'sin_saldo' ? 'Materia oscura insuficiente' : 'No se pudo jugar, inténtalo de nuevo';
					jugando = false;
					playBtn.disabled = false;
					return;
				}
				saldo = d.saldo;
				saldoEl.textContent = d.saldo.toLocaleString('de-DE', { maximumFractionDigits: 0 });
				return animar(d.path, d.casilla, d.premio).then(function () {
					var neto = d.premio - apuesta;
					msgEl.className = 'astropac_msg ' + (neto >= 0 ? 'ok' : 'bad');
					msgEl.textContent = 'Casilla ' + d.casilla + ' (' + d.multiplicador + '×): ' + (neto >= 0 ? '¡+' : '-') + Math.abs(neto).toLocaleString('de-DE') + ' DM';
					/* historial en vivo */
					var row = document.createElement('div');
					row.className = 'astropac_histrow';
					row.innerHTML = '<span>' + apuesta + ' DM</span><span class="' + (neto >= 0 ? 'astropac_ganado' : 'astropac_perdido') + '">' + (neto >= 0 ? '+' : '-') + Math.abs(neto).toLocaleString('de-DE') + '</span>';
					histEl.insertBefore(row, histEl.firstChild);
					while (histEl.children.length > 10) histEl.removeChild(histEl.lastChild);
					jugando = false;
					playBtn.disabled = false;
				});
			})
			.catch(function () {
				msgEl.className = 'astropac_msg bad';
				msgEl.textContent = 'Sin conexión con el servidor';
				jugando = false;
				playBtn.disabled = false;
			});
	});
})();
</script>
{/block}
