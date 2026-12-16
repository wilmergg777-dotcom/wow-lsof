{block name="title" prepend}Guía inicial{/block}
{block name="content"}
{* ══════════════════════════════════════════════════════════════
   ASTROIO MINI TUTORIAL v1.1 (v7.52) — Guía inicial de cuenta nueva
   ══════════════════════════════════════════════════════════════
   Sale UNA vez a las cuentas creadas DESPUES del despliegue v7.51,
   justo despues de elegir Raza y Faccion (gate racefaction v4.0).
   Se puede OMITIR en cualquier momento (boton arriba) y al terminar
   (o omitir) el juego guarda {p}tutorial_state y el jugador pasa a
   la vista principal. NUNCA vuelve a salir.

   v1.1 (v7.52) — peticion del propietario: la guia tiene que ensenar
   CLARAMENTE que hacer PRIMERO: (1) subir la ENERGIA a nivel 2,
   (2) subir la MINA DE METAL a nivel 1 y (3) subir la MINA DE
   CRISTAL a nivel 1 (bloque "Tu primer objetivo" en el paso 4,
   con el orden exacto y donde esta cada boton Mejorar); explicar
   que SON los edificios (que hace cada tipo); y ensenar BASE DE
   FLOTAS: que naves construir al principio y COMO se envia una
   flota paso a paso (Flota -> naves -> destino -> mision).

   - 8 pasos: Bienvenida, Raza y Faccion (los datos REALES elegidos),
     Recursos, Edificios, Hangar y Defensas, Investigacion, Mapa y
     Flota, Comunidad y extras + consejos.
   - Fotos reales del juego (gebaeude/{id}.gif) y nombres oficiales
     de TECH.php / barra de recursos.
   - Iconos SVG inline (0 emoji). Sin overflow en movil: objetivos
     tactiles de 44px garantizados contra ingame.css.
   ══════════════════════════════════════════════════════════════ *}

<div class="tut" id="tut">
  <div class="tut-stars"></div>
  <div class="tut-box" role="dialog" aria-label="Guía inicial del juego">

    <header class="tut-head">
      <div class="tut-head-main">
        <div class="tut-kicker">Guía inicial</div>
        <h1 class="tut-title">Bienvenido a {$tutGameName|escape}</h1>
        <div class="tut-sub">Universo {$tutUniName|escape} —Hola, <strong>{$tutUsername|escape}</strong></div>
      </div>
      <form class="tut-skip" method="post" action="game.php?page=tutorial&amp;mode=done">
        <button type="submit" class="tut-btn-skip">Omitir tutorial</button>
      </form>
    </header>

    <div class="tut-progress" aria-hidden="true">
      <div class="tut-fill" id="tutFill"></div>
    </div>
    <div class="tut-count" id="tutCount">Paso 1 de 8</div>

    <div class="tut-steps" id="tutSteps">

      {* ── PASO 1 — BIENVENIDA ──────────────────────────────────── *}
      <section class="tut-step active" data-step="1">
        <div class="tut-hero">
          <div class="tut-orb">
            <svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="tgOrb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#67e8ff"/><stop offset="1" stop-color="#7c5cff"/></linearGradient></defs><circle cx="32" cy="32" r="14" fill="url(#tgOrb)"/><ellipse cx="32" cy="32" rx="26" ry="9" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="1.6" transform="rotate(-18 32 32)"/><circle cx="12" cy="14" r="1.6" fill="#fff"/><circle cx="52" cy="10" r="1.2" fill="#fff"/><circle cx="56" cy="48" r="1.4" fill="#fff"/><circle cx="8" cy="44" r="1.2" fill="#fff"/></svg>
          </div>
          <p class="tut-lead">Este es tu imperio: empieza con <strong>un solo planeta</strong> y puede llegar tan lejos como quieras.</p>
          <p class="tut-text">Esta guía rápida te enseña <strong>lo básico en 8 pasos</strong>: los recursos, cómo construir, cómo investigar, cómo mover flota y dónde está todo lo demás (mensajes, mercado, minijuegos).</p>
          <p class="tut-text">Al crear tu cuenta elegiste tu <strong>Raza</strong> y tu <strong>Facción</strong>: en el paso siguiente te contamos qué significan. Si ya quieres empezar a jugar solo, pulsa <strong>Omitir tutorial</strong> arriba en cualquier momento.</p>
        </div>
      </section>

      {* ── PASO 2 — TU RAZA Y TU FACCIÓN ────────────────────────── *}
      <section class="tut-step" data-step="2">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><path d="M32 6 L54 14 V30 C54 46 44 56 32 60 C20 56 10 46 10 30 V14 Z" fill="none" stroke="#67e8ff" stroke-width="2.4"/><path d="M32 16 L36 26 L47 27 L39 34 L42 45 L32 39 L22 45 L25 34 L17 27 L28 26 Z" fill="rgba(103,232,255,.9)"/></svg>
          Tu Raza y tu Facción
        </h2>
        {if $tutRace || $tutFaction}
        <div class="tut-cards2">
          {if $tutRace}
          <div class="tut-card" style="border-color:{$tutRace.race_color|escape|default:'#67e8ff'};">
            <div class="tut-card-ico{if $tutRace.race_img} tut-photo{/if}"{if $tutRace.race_img} style="background-image:url('{$dpath}{$tutRace.race_img}');"{/if}>
              {if !$tutRace.race_img}<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 4 L54 12 V30 C54 45 44 55 32 60 C20 55 10 45 10 30 V12 Z" fill="{$tutRace.race_color|escape|default:'#67e8ff'}" opacity=".28"/><path d="M32 14 L36.5 24.5 L48 25.5 L39.5 33 L42.5 44 L32 38 L21.5 44 L24.5 33 L16 25.5 L27.5 24.5 Z" fill="rgba(255,255,255,.92)"/></svg>{/if}
            </div>
            <div class="tut-card-kind">Tu Raza</div>
            <div class="tut-card-name" style="color:{$tutRace.race_color|escape};">{$tutRace.race_name|escape}</div>
            {if $tutRace.race_desc}<div class="tut-card-desc">{$tutRace.race_desc}</div>{/if}
          </div>
          {/if}
          {if $tutFaction}
          <div class="tut-card" style="border-color:{$tutFaction.faction_color|escape|default:'#7c5cff'};">
            <div class="tut-card-ico{if $tutFaction.faction_img} tut-photo{/if}"{if $tutFaction.faction_img} style="background-image:url('{$dpath}{$tutFaction.faction_img}');"{/if}>
              {if !$tutFaction.faction_img}<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M6 34 C14 24 22 22 32 26 C42 22 50 24 58 34 C50 32 44 33 38 37 L32 33 L26 37 C20 33 14 32 6 34 Z" fill="{$tutFaction.faction_color|escape|default:'#7c5cff'}" opacity=".3"/><path d="M32 10 L43 28 L32 52 L21 28 Z" fill="{$tutFaction.faction_color|escape|default:'#7c5cff'}" opacity=".55"/><path d="M32 20 L38 30 L32 44 L26 30 Z" fill="rgba(255,255,255,.92)"/></svg>{/if}
            </div>
            <div class="tut-card-kind">Tu Facción</div>
            <div class="tut-card-name" style="color:{$tutFaction.faction_color|escape};">{$tutFaction.faction_name|escape}</div>
            {if $tutFaction.faction_desc}<div class="tut-card-desc">{$tutFaction.faction_desc}</div>{/if}
          </div>
          {/if}
        </div>
        {else}
        <p class="tut-text">Al crear tu cuenta se elige una <strong>Raza</strong> y una <strong>Facción</strong>: cada una da bonos distintos de producción, combate, costes o velocidad. Los puedes ver y mejorar en el menú, en <strong>Raza</strong> y <strong>Facción</strong>.</p>
        {/if}
        <p class="tut-note">Los bonos de raza y facción <strong>se suman</strong> y afectan a todo lo que hagas. Más adelante podrás desbloquear <strong>talentos</strong> desde el mismo menú (Raza y Facción) para reforzar tu estilo de juego.</p>
      </section>

      {* ── PASO 3 — LOS RECURSOS ────────────────────────────────── *}
      <section class="tut-step" data-step="3">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><rect x="8" y="34" width="20" height="20" rx="3" fill="rgba(180,190,210,.85)"/><rect x="30" y="26" width="20" height="20" rx="3" fill="rgba(103,232,255,.8)"/><rect x="18" y="10" width="20" height="20" rx="3" fill="rgba(124,92,255,.8)"/></svg>
          Los recursos: tu combustible diario
        </h2>
        <p class="tut-text">Todo lo que construyes cuesta recursos. Se producen <strong>solo</strong> con tus minas y se ven en la <strong>barra superior</strong>, siempre a la vista:</p>
        <div class="tut-res-grid">
          <div class="tut-res"><span class="tut-res-ico tut-ri-metal"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 22 L13 9 H19 L26 22 Z" fill="#c8d2e0"/><path d="M10 22 L15 12 H17 L22 22 Z" fill="#8fa0b6"/></svg></span><span class="tut-res-name">Metal</span></div>
          <div class="tut-res"><span class="tut-res-ico tut-ri-crystal"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 4 L24 14 L16 28 L8 14 Z" fill="#67e8ff"/><path d="M16 4 L20 14 L16 28 L12 14 Z" fill="#b8f4ff"/></svg></span><span class="tut-res-name">Cristal</span></div>
          <div class="tut-res"><span class="tut-res-ico tut-ri-deut"><svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="10" fill="rgba(80,150,255,.85)"/><path d="M10 14 c4 -6 8 6 12 0" stroke="#dbeaff" stroke-width="2" fill="none"/></svg></span><span class="tut-res-name">Deutério</span></div>
          <div class="tut-res"><span class="tut-res-ico tut-ri-energy"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M18 3 L8 18 H15 L13 29 L24 13 H17 Z" fill="#ffd45c"/></svg></span><span class="tut-res-name">Energía</span></div>
          <div class="tut-res"><span class="tut-res-ico tut-ri-norium"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 24 L12 8 L16 16 L20 6 L26 24 Z" fill="#7cf0b2"/></svg></span><span class="tut-res-name">Norium</span></div>
          <div class="tut-res"><span class="tut-res-ico tut-ri-germ"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 4 L26 12 L22 26 L10 26 L6 12 Z" fill="#e6ecff"/><path d="M16 9 L21 13 L19 21 L13 21 L11 13 Z" fill="#a9b8d8"/></svg></span><span class="tut-res-name">Germanium</span></div>
        </div>
        <p class="tut-note">Aparte está la <strong>Materia Oscura</strong>, la moneda rara: se gana en <strong>expediciones</strong> y en los <strong>minijuegos</strong> y sirve para oficiales, el Comerciante y cosas especiales. Al principio, gástala con cabeza.</p>
      </section>

      {* ── PASO 4 — CONSTRUIR EDIFICIOS ─────────────────────────── *}
      <section class="tut-step" data-step="4">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><rect x="10" y="30" width="12" height="24" fill="rgba(103,232,255,.75)"/><rect x="24" y="20" width="12" height="34" fill="rgba(124,92,255,.75)"/><rect x="38" y="10" width="12" height="44" fill="rgba(255,212,92,.75)"/><path d="M41 6 L50 10 L41 14 Z" fill="#ffd45c"/></svg>
          Construye y mejora tus edificios
        </h2>
        <p class="tut-text">¿Qué son los <strong>edificios</strong>? Son las construcciones de tu planeta, y cada uno hace algo distinto: las <strong>minas</strong> producen recursos, los <strong>almacenes</strong> guardan lo producido, el <strong>Hangar</strong> fabrica naves y defensas, la <strong>Universidad</strong> investiga y otros edificios desbloquean funciones nuevas. Están en el menú, en <strong>Producción y almacenes</strong> (y en <strong>Edificios</strong>): pulsa <strong>Mejorar</strong> para subir de nivel un edificio y cada nivel produce o permite más.</p>
        <div class="tut-plan">
          <div class="tut-plan-t">
            <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#7cf0b2" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/></svg>
            Tu PRIMER objetivo — hazlo en este orden
          </div>
          <div class="tut-plan-step"><span class="tut-plan-n">1</span><div class="tut-plan-txt"><strong>Sube la ENERGÍA hasta nivel 2</strong>: entra en <strong>Producción y almacenes</strong> y pulsa <strong>Mejorar</strong> en la <strong>Planta de energía solar</strong> hasta nivel 2. La energía alimenta las minas: sin energía, las minas no producen al máximo.</div></div>
          <div class="tut-plan-step"><span class="tut-plan-n">2</span><div class="tut-plan-txt"><strong>Sube la MINA DE METAL hasta nivel 1</strong>: el metal es el recurso que más vas a usar al principio (naves, edificios, defensas).</div></div>
          <div class="tut-plan-step"><span class="tut-plan-n">3</span><div class="tut-plan-txt"><strong>Sube la MINA DE CRISTAL hasta nivel 1</strong>: con la energía ya asegurada, el cristal es el segundo recurso clave para casi todo lo que construyas.</div></div>
        </div>
        <p class="tut-text">Después sigue subiendo <strong>metal y cristal</strong> (y la energía cuando falte): es el ritmo clásico del principio del juego. Cuando el planeta crezca, añade el <strong>Sintetizador de deuterio</strong> y tus primeros <strong>almacenes</strong>.</p>
        <div class="tut-foto-grid">
          <div class="tut-foto"><img src="{$dpath}gebaeude/1.webp" alt="Mina de metal" loading="lazy"><span>Mina de metal</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/2.webp" alt="Mina de cristal" loading="lazy"><span>Mina de cristal</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/4.webp" alt="Planta de energía solar" loading="lazy"><span>Planta solar</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/3.webp" alt="Sintetizador de deuterio" loading="lazy"><span>Sintetizador de deutério</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/7.webp" alt="Mina de Norio" loading="lazy"><span>Mina de Norio</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/17.webp" alt="Mina de Germanio" loading="lazy"><span>Mina de Germanio</span></div>
        </div>
        <p class="tut-note">Los <strong>almacenes</strong> guardan lo producido (si un almacén se llena, la mina para). El <strong>Norium</strong> y el <strong>Germanium</strong> son los recursos raros para naves capitales y defensas avanzadas: necesitarán sus propias minas y almacenes.</p>
      </section>

      {* ── PASO 5 — HANGAR Y DEFENSAS ───────────────────────────── *}
      <section class="tut-step" data-step="5">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><path d="M32 6 C40 16 44 30 40 44 L36 54 H28 L24 44 C20 30 24 16 32 6 Z" fill="rgba(103,232,255,.8)"/><circle cx="32" cy="26" r="5" fill="#0b1020"/><path d="M24 44 L14 52 M40 44 L50 52" stroke="rgba(255,255,255,.6)" stroke-width="2.4"/></svg>
          Hangar: tus naves y tus defensas
        </h2>
        <p class="tut-text">En el <strong>Hangar</strong> (menú) construyes <strong>naves</strong>: para transportar recursos, explorar, atacar y colonizar. En <strong>Defensas</strong> construyes lanzamisiles, láseres y escudos para que nadie te saquee fácilmente.</p>
        <div class="tut-foto-grid tut-foto-grid3">
          <div class="tut-foto"><img src="{$dpath}gebaeude/21.webp" alt="Hangar" loading="lazy"><span>Hangar</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/202.webp" alt="Nave de carga pequeña" loading="lazy"><span>Nave de carga</span></div>
          <div class="tut-foto"><img src="{$dpath}gebaeude/401.webp" alt="Lanzamisiles" loading="lazy"><span>Lanzamisiles</span></div>
        </div>
        <p class="tut-note">Tu flota completa se gestiona en <strong>Flota</strong>, y cada nave tiene su ficha en el <strong>Árbol tecnológico</strong>. <strong>Base de flotas</strong> para empezar: <strong>naves de carga pequeña</strong> para mover recursos, unas pocas <strong>sondas de espionaje</strong> para mirar antes de saltar y, cuando tengas energía y cristal, tus primeros <strong>cazadores</strong> para defender y atacar.</p>
      </section>

      {* ── PASO 6 — INVESTIGACIÓN ───────────────────────────────── *}
      <section class="tut-step" data-step="6">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><path d="M20 6 h24 v10 c0 6 -5 9 -8 12 v14 h4 v6 h-16 v-6 h4 v-14 c-3 -3 -8 -6 -8 -12 Z" fill="none" stroke="#67e8ff" stroke-width="2.6"/><circle cx="32" cy="20" r="4" fill="#67e8ff"/></svg>
          Investigación: desbloquea el resto
        </h2>
        <p class="tut-text">En <strong>Investigaciones</strong> mejoras tu imperio con ciencia: energías más eficientes, motores más rápidos, naves nuevas y mejor espionaje. Investigar cuesta <strong>recursos y tiempo</strong>.</p>
        <div class="tut-foto-grid tut-foto-grid1">
          <div class="tut-foto"><img src="{$dpath}gebaeude/6.webp" alt="Universidad" loading="lazy"><span>Universidad</span></div>
        </div>
        <p class="tut-note">La <strong>Universidad</strong> (edificio) acorta el tiempo de investigación. Las tecnologías grandes desbloquean naves y defensas avanzadas: consulta el <strong>Árbol tecnológico</strong> del menú para ver qué necesitas.</p>
      </section>

      {* ── PASO 7 — MAPA Y FLOTA ────────────────────────────────── *}
      <section class="tut-step" data-step="7">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="24" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1.6"/><circle cx="32" cy="32" r="14" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="1.4"/><circle cx="32" cy="32" r="6" fill="#67e8ff"/><circle cx="48" cy="20" r="3" fill="#7cf0b2"/><circle cx="16" cy="44" r="3" fill="#ffd45c"/><path d="M48 20 L34 29 M16 44 L28 37" stroke="rgba(255,255,255,.5)" stroke-width="1.6"/></svg>
          Mapa, flota y expediciones
        </h2>
        <p class="tut-text">En el <strong>Mapa</strong> ves tu sistema y el de alrededor: planetas de otros jugadores, escombros y posiciones libres. Para <strong>colonizar</strong> un planeta nuevo necesitas una nave colonizadora; para <strong>ver</strong> lo que tiene otro jugador, envía sondas de espionaje.</p>
        <div class="tut-plan">
          <div class="tut-plan-t">
            <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#7cf0b2" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/></svg>
            Cómo se envía una flota — paso a paso
          </div>
          <div class="tut-plan-step"><span class="tut-plan-n">1</span><div class="tut-plan-txt"><strong>Elige las naves</strong>: menú <strong>Flota</strong>, marca cuántas naves de cada tipo envías (cargas, sondas, cazadores...) y pulsa continuar.</div></div>
          <div class="tut-plan-step"><span class="tut-plan-n">2</span><div class="tut-plan-txt"><strong>Elige el destino</strong>: galaxia, sistema y planeta (o posición 16 para expediciones) y la <strong>velocidad</strong> del viaje.</div></div>
          <div class="tut-plan-step"><span class="tut-plan-n">3</span><div class="tut-plan-txt"><strong>Elige la misión</strong> y confirma: transporte, despliegue, expedición, saqueo, ataque... cada misión tiene su casilla.</div></div>
        </div>
        <ul class="tut-list">
          <li><strong>Transporte</strong> — mueve recursos entre tus planetas o a un amigo.</li>
          <li><strong>Expediciones</strong> — manda flota a posiciones 16 y gana recursos, naves o Materia Oscura (con riesgo); con suerte también caen <strong>cofres del juego</strong> (comunes, raros o legendarios) para abrir en Contenedores.</li>
          <li><strong>PvE / PvP</strong> — misiones contra enemigos del juego y retos contra otros jugadores.</li>
          <li><strong>Saqueo</strong> — ataca planetas con recursos y trae botín; cuidado con las defensas y con las venganzas.</li>
        </ul>
        <p class="tut-note">Únete pronto a una <strong>Alianza</strong>: compañeros que te defienden, ayudan y organizan guerras de clanes. Los jugadores con alianza avanzan mucho más rápido.</p>
      </section>

      {* ── PASO 8 — COMUNIDAD Y EXTRAS + CONSEJOS ───────────────── *}
      <section class="tut-step" data-step="8">
        <h2 class="tut-h2">
          <svg class="tut-ico" viewBox="0 0 64 64" aria-hidden="true"><circle cx="24" cy="24" r="10" fill="rgba(103,232,255,.85)"/><circle cx="42" cy="30" r="8" fill="rgba(124,92,255,.85)"/><path d="M10 50 c4 -10 10 -12 14 -12 s10 2 14 12" fill="none" stroke="rgba(255,255,255,.6)" stroke-width="2.4"/><path d="M34 46 c3 -7 7 -9 10 -9 s6 1 9 8" fill="none" stroke="rgba(255,255,255,.4)" stroke-width="2.2"/></svg>
          Comunidad, mercado y extras del proyecto
        </h2>
        <div class="tut-chips">
          <span class="tut-chip"><strong>Mensajes</strong> — contacto y avisos</span>
          <span class="tut-chip"><strong>Chat</strong> — charla en vivo</span>
          <span class="tut-chip"><strong>Alianza</strong> — tu equipo</span>
          <span class="tut-chip"><strong>Mercado</strong> — compra y venta</span>
          <span class="tut-chip"><strong>Comerciante</strong> — cambia recursos</span>
          <span class="tut-chip"><strong>Mercado de Flotas</strong> — mejoras de naves</span>
          <span class="tut-chip"><strong>Banco</strong> — tu wallet</span>
          <span class="tut-chip"><strong>Contenedores</strong> — bóveda extra</span>
          <span class="tut-chip"><strong>Oficiales</strong> — ventajas temporales</span>
          <span class="tut-chip"><strong>Tienda NTX-20</strong> — artículos raros</span>
          <span class="tut-chip"><strong>Pase de Batalla</strong> — premios por jugar</span>
          <span class="tut-chip"><strong>Minijuegos</strong> — Crash del Corsario, Memoria, Pachinko, Topo: Materia Oscura gratis cada día</span>
        </div>
        <div class="tut-tips">
          <div class="tut-tip"><strong>1.</strong> Mejora tus minas cada día: la producción crece en cadena.</div>
          <div class="tut-tip"><strong>2.</strong> Antes de dormir, gasta o esconde recursos y deja algo de defensa.</div>
          <div class="tut-tip"><strong>3.</strong> Espía antes de atacar; nunca ataques a quien no ves en el ranking.</div>
          <div class="tut-tip"><strong>4.</strong> Alíate temprano: la alianza es la mitad de este juego.</div>
          <div class="tut-tip"><strong>5.</strong> Pasa por los minijuegos: Materia Oscura fácil para tus oficiales.</div>
        </div>
        <p class="tut-text tut-final">Eso es todo lo esencial. <strong>El resto se aprende jugando</strong> — tu imperio te espera, comandante.</p>
      </section>
    </div>

    <footer class="tut-foot">
      <button type="button" class="tut-btn tut-btn-back" id="tutBack" disabled>Atrás</button>
      <div class="tut-dots" id="tutDots" aria-hidden="true"></div>
      <button type="button" class="tut-btn tut-btn-next" id="tutNext">Siguiente</button>
      <form class="tut-finish" id="tutFormFinish" method="post" action="game.php?page=tutorial&amp;mode=done">
        <button type="submit" class="tut-btn tut-btn-go" id="tutGo">¡A jugar!</button>
      </form>
    </footer>
  </div>
</div>

<style>
/* ═══════════════ MINI TUTORIAL v1.0 (v7.51) ═══════════════ */
#tut{
  --tg-cyan:#00e0ff; --tg-violet:#7c5cff; --tg-green:#7cf0b2;
  --tg-ink:#eaf2ff; --tg-dim:#a8b6d4;
  position:relative; max-width:880px; margin:10px auto 24px; padding:0;
  box-sizing:border-box; font-family:inherit; color:var(--tg-ink);
}
#tut *, #tut *::before, #tut *::after{ box-sizing:border-box; }
.tut-stars{ position:absolute; inset:0; pointer-events:none; opacity:.5;
  background-image:radial-gradient(1.5px 1.5px at 12% 18%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 28% 62%, #fff 50%, transparent 51%),
  radial-gradient(1.6px 1.6px at 46% 30%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 64% 74%, #fff 50%, transparent 51%),
  radial-gradient(1.4px 1.4px at 82% 22%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 90% 58%, #fff 50%, transparent 51%),
  radial-gradient(1.2px 1.2px at 20% 84%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 55% 90%, #fff 50%, transparent 51%); }
.tut-box{ position:relative; overflow:hidden; border-radius:18px;
  border:1px solid rgba(0,224,255,.28);
  background:linear-gradient(160deg, rgba(13,20,40,.94), rgba(9,14,30,.97));
  box-shadow:0 18px 50px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.06);
  padding:22px 24px 18px; }
.tut-head{ display:flex; align-items:flex-start; justify-content:space-between; gap:14px; }
.tut-kicker{ font-size:11px; letter-spacing:.22em; text-transform:uppercase;
  color:var(--tg-cyan); font-weight:700; }
.tut-title{ margin:4px 0 2px; font-size:26px; line-height:1.15; color:#fff; }
.tut-sub{ font-size:13.5px; color:var(--tg-dim); }
.tut-sub strong{ color:#fff; }
.tut-skip{ flex:0 0 auto; }
.tut-btn-skip{ display:inline-flex; align-items:center; justify-content:center;
  min-height:44px; padding:8px 16px; border-radius:10px; cursor:pointer;
  border:1px solid rgba(255,255,255,.22); background:rgba(255,255,255,.06);
  color:#dbe6ff; font-size:13px; font-weight:600; }
.tut-btn-skip:hover{ background:rgba(255,255,255,.12); border-color:rgba(255,255,255,.4); }
.tut-progress{ margin:16px 0 4px; height:8px; border-radius:99px; overflow:hidden;
  background:rgba(255,255,255,.09); border:1px solid rgba(255,255,255,.12); }
.tut-fill{ height:100%; width:12.5%; border-radius:99px;
  background:linear-gradient(90deg, var(--tg-cyan), var(--tg-violet));
  transition:width .28s ease; }
.tut-count{ font-size:12px; color:var(--tg-dim); margin:4px 0 10px; }

.tut-steps{ position:relative; }
.tut-step{ display:none; animation:tutIn .28s ease; }
.tut-step.active{ display:block; }
@keyframes tutIn{ from{ opacity:0; transform:translateY(8px); } to{ opacity:1; transform:none; } }

.tut-hero{ text-align:center; padding:8px 6px 2px; }
.tut-orb{ width:96px; height:96px; margin:2px auto 10px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  background:radial-gradient(circle at 30% 25%, rgba(103,232,255,.22), rgba(124,92,255,.12) 60%, transparent);
  border:1px solid rgba(103,232,255,.3); }
.tut-orb svg{ width:72px; height:72px; }
.tut-lead{ font-size:17px; color:#fff; margin:0 0 8px; }
.tut-text{ font-size:14.5px; line-height:1.6; color:#d6e0f5; margin:6px 0; }
.tut-text strong{ color:#fff; }
.tut-h2{ display:flex; align-items:center; gap:10px; font-size:19px; color:#fff;
  margin:2px 0 10px; }
.tut-ico{ width:30px; height:30px; flex:0 0 auto; }
.tut-note{ font-size:13px; line-height:1.55; color:var(--tg-dim);
  background:rgba(0,224,255,.06); border:1px solid rgba(0,224,255,.18);
  border-radius:10px; padding:10px 12px; margin:10px 0 2px; }
.tut-note strong{ color:#cfeeff; }

/* v7.52 — plan numerado ("Tu PRIMER objetivo" / "Cómo se envía una flota") */
.tut-plan{ margin:12px 0 4px; border:1px solid rgba(124,240,178,.32); border-radius:12px;
  background:rgba(124,240,178,.06); padding:12px; }
.tut-plan-t{ display:flex; align-items:center; gap:8px; font-size:14px; font-weight:800;
  color:#a7f3cf; letter-spacing:.02em; margin:0 0 10px; text-transform:uppercase; }
.tut-plan-t svg{ width:20px; height:20px; flex:0 0 auto; }
.tut-plan-step{ display:flex; align-items:flex-start; gap:10px; margin:8px 0; min-width:0; }
.tut-plan-n{ flex:0 0 auto; width:26px; height:26px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  background:linear-gradient(135deg, rgba(124,240,178,.35), rgba(0,224,255,.25));
  border:1px solid rgba(124,240,178,.5); color:#ecfff5; font-weight:800; font-size:13px; }
.tut-plan-txt{ font-size:13.5px; line-height:1.55; color:#d6e0f5; min-width:0;
  overflow-wrap:anywhere; }
.tut-plan-txt strong{ color:#fff; }

.tut-cards2{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:12px 0; min-width:0; }
.tut-card{ border:1.5px solid rgba(103,232,255,.4); border-radius:14px;
  background:rgba(255,255,255,.045); padding:14px; text-align:center; min-width:0; }
.tut-card-ico{ width:64px; height:64px; margin:0 auto 8px; border-radius:14px;
  display:flex; align-items:center; justify-content:center;
  background:rgba(255,255,255,.07); overflow:hidden;
  background-size:cover; background-position:center; }
.tut-card-ico svg{ width:44px; height:44px; }
.tut-card-kind{ font-size:10.5px; letter-spacing:.18em; text-transform:uppercase;
  color:var(--tg-dim); font-weight:700; }
.tut-card-name{ font-size:17px; font-weight:800; margin:2px 0 6px; }
.tut-card-desc{ font-size:12.5px; line-height:1.5; color:#c3cfe8; }

.tut-res-grid{ display:grid; grid-template-columns:repeat(6,1fr); gap:8px; margin:12px 0; min-width:0; }
.tut-res{ display:flex; flex-direction:column; align-items:center; gap:6px;
  background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12);
  border-radius:12px; padding:10px 4px; min-width:0; }
.tut-res-ico{ width:34px; height:34px; display:flex; align-items:center; justify-content:center;
  border-radius:9px; }
.tut-res-ico svg{ width:26px; height:26px; }
.tut-ri-metal{ background:rgba(200,210,224,.15); }
.tut-ri-crystal{ background:rgba(103,232,255,.15); }
.tut-ri-deut{ background:rgba(80,150,255,.18); }
.tut-ri-energy{ background:rgba(255,212,92,.15); }
.tut-ri-norium{ background:rgba(124,240,178,.15); }
.tut-ri-germ{ background:rgba(230,236,255,.14); }
.tut-res-name{ font-size:11px; font-weight:700; color:#dfe8ff; text-align:center; }

.tut-foto-grid{ display:grid; grid-template-columns:repeat(6,1fr); gap:8px; margin:12px 0; min-width:0; }
.tut-foto-grid3{ grid-template-columns:repeat(3,1fr); }
.tut-foto-grid1{ grid-template-columns:1fr; max-width:240px; margin-left:auto; margin-right:auto; }
.tut-foto{ display:flex; flex-direction:column; align-items:center; gap:5px; min-width:0;
  background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12);
  border-radius:12px; padding:8px; }
.tut-foto img{ width:100%; max-width:100%; height:auto; aspect-ratio:1/1; object-fit:contain;
  border-radius:8px; background:rgba(0,0,0,.35); }
.tut-foto span{ font-size:10.5px; color:#c9d6ef; text-align:center; line-height:1.25; }

.tut-list{ margin:8px 0 4px; padding:0 0 0 4px; list-style:none; }
.tut-list li{ font-size:13.5px; line-height:1.55; color:#d6e0f5; margin:6px 0;
  padding-left:14px; position:relative; }
.tut-list li::before{ content:""; position:absolute; left:0; top:.55em; width:7px; height:7px;
  border-radius:50%; background:var(--tg-cyan); }
.tut-list li strong{ color:#fff; }

.tut-chips{ display:flex; flex-wrap:wrap; gap:7px; margin:10px 0; }
.tut-chip{ font-size:12px; color:#d6e0f5; background:rgba(255,255,255,.06);
  border:1px solid rgba(255,255,255,.16); border-radius:99px; padding:7px 12px; min-height:32px;
  display:inline-flex; align-items:center; }
.tut-chip strong{ color:#fff; }
.tut-tips{ margin:8px 0 4px; display:grid; gap:6px; }
.tut-tip{ font-size:13px; line-height:1.5; color:#d6e0f5;
  background:rgba(124,240,178,.07); border:1px solid rgba(124,240,178,.22);
  border-radius:10px; padding:8px 12px; }
.tut-tip strong{ color:#a7f3cf; }
.tut-final{ text-align:center; font-size:15.5px; margin-top:12px; }

.tut-foot{ display:flex; align-items:center; justify-content:space-between; gap:10px;
  margin-top:16px; padding-top:14px; border-top:1px solid rgba(255,255,255,.1); }
.tut-btn{ display:inline-flex; align-items:center; justify-content:center;
  min-height:46px; padding:10px 22px; border-radius:12px; cursor:pointer;
  font-size:14.5px; font-weight:700; }
.tut-btn-back{ border:1px solid rgba(255,255,255,.22); background:rgba(255,255,255,.06); color:#dbe6ff; }
.tut-btn-back:disabled{ opacity:.4; cursor:default; }
.tut-btn-next{ border:1px solid rgba(0,224,255,.45);
  background:linear-gradient(135deg, rgba(0,224,255,.22), rgba(124,92,255,.22)); color:#eaffff; }
.tut-btn-next:hover{ filter:brightness(1.25); }
.tut-finish{ display:none; }
#tut.show-go .tut-finish{ display:inline-flex; }
#tut.show-go .tut-btn-next{ display:none; }
.tut-btn-go{ border:1px solid rgba(124,240,178,.5);
  background:linear-gradient(135deg, rgba(124,240,178,.3), rgba(0,224,255,.22)); color:#ecfff5; }
.tut-btn-go:hover{ filter:brightness(1.25); }
.tut-dots{ display:flex; gap:6px; align-items:center; }
.tut-dot{ width:8px; height:8px; border-radius:50%; background:rgba(255,255,255,.22);
  transition:all .2s ease; }
.tut-dot.on{ background:var(--tg-cyan); transform:scale(1.25); }

/* ═════ MOVIL — compacto, 44px garantizados, sin overflow ═════ */
@media (max-width: 760px){
  #tut{ margin:6px 8px 16px; }
  .tut-box{ padding:16px 14px 14px; border-radius:15px; }
  .tut-title{ font-size:20px; }
  .tut-sub{ font-size:12.5px; }
  .tut-h2{ font-size:16.5px; }
  .tut-ico{ width:24px; height:24px; }
  .tut-text{ font-size:13.5px; }
  .tut-cards2{ grid-template-columns:1fr; gap:10px; }
  .tut-res-grid{ grid-template-columns:repeat(3,1fr); gap:7px; }
  .tut-foto-grid{ grid-template-columns:repeat(3,1fr); gap:7px; }
  .tut-list li{ font-size:13px; }
}
@media (max-width: 480px){
  .tut-head{ flex-direction:column-reverse; align-items:stretch; gap:10px; }
  .tut-skip{ align-self:flex-end; }
  .tut-btn-skip{ min-height:44px !important; }
  .tut-btn{ min-height:46px !important; }
  .tut-btn-back{ flex:0 0 auto; padding:10px 14px; }
  .tut-btn-next{ padding:10px 18px; }
  .tut-btn-go{ padding:10px 18px; }
  .tut-orb{ width:76px; height:76px; }
  .tut-orb svg{ width:58px; height:58px; }
  .tut-lead{ font-size:15px; }
  .tut-foot{ gap:7px; }
  .tut-dots{ display:none; }
  .tut-chip{ font-size:11.5px; padding:6px 10px; min-height:34px; }
  .tut-foto span{ font-size:9.5px; }
  .tut-res-name{ font-size:10px; }
  .tut-plan{ padding:10px; }
  .tut-plan-t{ font-size:12.5px; }
  .tut-plan-txt{ font-size:13px; }
  .tut-plan-n{ width:24px; height:24px; font-size:12px; }
}
</style>

<script>
{literal}
(function(){
  var root   = document.getElementById('tut');
  if(!root) return;
  var steps  = root.querySelectorAll('.tut-step');
  var fill   = document.getElementById('tutFill');
  var count  = document.getElementById('tutCount');
  var dots   = document.getElementById('tutDots');
  var back   = document.getElementById('tutBack');
  var next   = document.getElementById('tutNext');
  if(!steps.length || !fill || !count || !back || !next) return;

  var cur = 0, total = steps.length, i;

  /* puntos */
  for(i=0;i<total;i++){
    var d = document.createElement('span');
    d.className = 'tut-dot' + (i===0 ? ' on' : '');
    dots.appendChild(d);
  }
  var dotEls = dots.querySelectorAll('.tut-dot');

  function show(n){
    cur = Math.max(0, Math.min(total-1, n));
    for(var k=0;k<total;k++){
      steps[k].classList.toggle('active', k===cur);
      if(dotEls[k]) dotEls[k].classList.toggle('on', k===cur);
    }
    fill.style.width = (100*(cur+1)/total) + '%';
    count.textContent = 'Paso ' + (cur+1) + ' de ' + total;
    back.disabled = (cur===0);
    var ultimo = (cur === total-1);
    root.classList.toggle('show-go', ultimo);
    next.textContent = ultimo ? '¡A jugar!' : 'Siguiente';
    try{ root.scrollIntoView({behavior:'smooth', block:'start'}); }catch(e){}
  }

  back.addEventListener('click', function(){ show(cur-1); });
  next.addEventListener('click', function(){
    if(cur === total-1){
      /* ultimo paso: el boton Siguiente se convierte en envio */
      var f = document.getElementById('tutFormFinish');
      if(f){ f.submit(); return; }
    }
    show(cur+1);
  });

  show(0);
})();
{/literal}
</script>
{/block}
