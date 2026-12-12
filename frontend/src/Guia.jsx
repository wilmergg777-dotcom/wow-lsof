import { useState } from 'react';

/* 🔥 GUÍA (BEGINNER'S GUIDE) — clon de MTT (captura 12-dic móvil):
   buscador + tabs con subrayado menta + tarjetas degradadas verdes con
   título menta y fichas 3D; debajo el título del artículo. Clic = accordion. */

const ARTICULOS = [
  {
    id: 'reglas',
    tab: 'tutorial',
    titulo: 'Reglas de Texas Hold\u2019em',
    sub: '¿Nuevo en el poker? Todo lo básico que necesitas saber en un solo artículo.',
    tituloLargo: 'Reglas de Texas Hold\u2019em en un solo artículo',
    ficha: '♠️',
    cuerpo: [
      'El Texas Hold\u2019em se juega con una baraja de 52 cartas y entre 2 y 9 jugadores. Cada jugador recibe dos cartas propias (boca abajo) que solo él puede ver, llamadas "hole cards". A lo largo de la mano se reparten cinco cartas comunitarias al centro de la mesa, visibles para todos, y se combinan con las tuyas para formar la mejor mano de cinco cartas.',
      'La mano tiene cuatro rondas de apuestas: el pre-flop (tras recibir tus dos cartas), el flop (tras las tres primeras comunitarias), el turn (cuarta carta) y el river (quinta carta). En cada ronda puedes tirarte (fold), pasar o igualar (check/call), o subir la apuesta (bet/raise). La mano termina cuando todos igualan la última apuesta y se muestran las cartas (showdown), o bien cuando todos los demás se retiran y el último en pie se lleva el bote sin mostrar cartas.',
      'Antes de repartir cartas, los dos jugadores a la izquierda del repartidor ponen las ciegas: la ciega pequeña (small blind) y la ciega grande (big blind, el doble de la pequeña). Estas apuestas obligatorias crean la acción y garantizan que siempre hay algo que ganar en cada mano.',
      'En RoyalBET la mesa funciona igual: la ciega pequeña y la ciega grande rotan cada mano, el botón blanco D marca al repartidor, y tienes un tiempo de acción limitado por turno (si no actúas, tu mano se pasa automáticamente).',
    ],
  },
  {
    id: 'manos',
    tab: 'tutorial',
    titulo: 'Fuerza de las Manos',
    sub: 'Qué combinaciones existen y qué mano le gana a cuál, de la más fuerte a la más débil.',
    tituloLargo: 'Introducción a todas las jugadas y su fuerza',
    ficha: '🃏',
    cuerpo: [
      'De la más fuerte a la más débil, estas son todas las manos del poker:',
      '1. Escalera de color (royal flush): A-K-Q-J-10 del mismo palo. 2. Escalera de color (straight flush): cinco cartas consecutivas del mismo palo. 3. Póker (four of a kind): cuatro cartas iguales. 4. Full house: tres cartas iguales más un par. 5. Color (flush): cinco cartas del mismo palo, sin importar el orden. 6. Escalera (straight): cinco cartas consecutivas de palos distintos. 7. Trío (three of a kind): tres cartas iguales. 8. Doble par (two pair). 9. Par (one pair): dos cartas iguales. 10. Carta alta: ninguna combinación anterior; gana la carta más alta.',
      'Si dos jugadores tienen la misma categoría de mano, gana la de mayor rango: un par de reyes le gana a un par de sietes, y un color con as alto le gana a un color con rey alto. En caso de empate total, el bote se divide entre los jugadores empatados (split pot).',
      'Truco para memorizar: piensa en la rareza. Cuanto más difícil es conseguir la combinación, más fuerte es. Por eso el trío le gana al doble par: matemáticamente es menos probable completarlo.',
    ],
  },
  {
    id: 'mesa',
    tab: 'tutorial',
    titulo: 'Tutorial de la Mesa',
    sub: 'Cómo usar la mesa de RoyalBET: timer, acciones, sizing y múltiples mesas.',
    tituloLargo: 'Cómo jugar en la mesa: guía visual paso a paso',
    ficha: '💠',
    cuerpo: [
      'Tu avatar aparece alrededor de la mesa con tu nombre y tu pila de fichas en amarillo. Cuando es tu turno, un anillo verde con contador de segundos gira alrededor de tu avatar: tienes ese tiempo para actuar. Si se agota, tu mano se pasa automáticamente.',
      'Los botones de acción aparecen en la parte inferior: NO IR (tirarte la mano), IGUALAR (cubrir la apuesta actual), SUBIR (aumentar la apuesta, elige el monto con el teclado) y ALL-IN (apostar todo lo que tienes en la mesa). La fila de atajos (Pot, ciegas, CG) te permite subir con los tamaños más comunes sin escribir nada.',
      'La píldora "Pot" al centro muestra el bote total de la mano. Las fichas pequeñas junto a cada jugador son sus apuestas de la ronda actual. Las cajas con "SB" y "BB" marcan quién paga las ciegas en esta mano, y el disco blanco D marca al repartidor.',
      'Como en MTT, puedes jugar en varias mesas a la vez: las mesas activas siguen vivas en segundo plano y las cambias desde el menú hamburguesa de la mesa. También puedes ver cualquier mesa como espectador desde el lobby de Salas Casual.',
    ],
  },
  {
    id: 'gto',
    tab: 'tutorial',
    titulo: 'GTO Básico',
    sub: 'Estrategia fundamental: rangos de inicio, posición y c-bet sin complicaciones.',
    tituloLargo: 'Estrategia fundamental para empezar a ganar',
    ficha: '🧠',
    cuerpo: [
      'La posición es oro: jugar "en posición" (actuando después que tus rivales en la ronda) te da información gratis en cada mano. Por eso las manos que juegas desde el botón (D) pueden ser mucho más amplias que las que juegas desde la ciega grande.',
      'Manos de inicio: desde posiciones tempranas juega solo pares medios y altos, A-K, A-Q y A-J con el mismo palo. Desde el botón puedes ampliar a pares pequeños, conectores del mismo palo (7-8, 8-9) y ases con cualquier kicker. Cuanto más estrecho es tu rango en posición temprana, menos problemas tendrás después.',
      'La c-bet (continuación bet): si subiste antes del flop y el flop favorece tu rango, apostar entre el 33% y el 66% del bote presiona a los rivales y te permite ganar manos sin mostrar cartas. No hagas c-bet contra dos o tres rivales sin nada: los tableros con parejas conectadas favorecen sus rangos.',
      'Gestión de banca: no subas de nivel si la entrada de la mesa supera el 5% de tu banca total. En RoyalBET empieza en mesas de ciegas bajas (0.5/1 y 1/2 NTX) hasta tener una muestra de mil manos ganadas.',
    ],
  },
  {
    id: 'torneos',
    tab: 'torneos',
    titulo: 'Formato de Torneos',
    sub: 'Ciegas crecientes, recaudación, premios y la burbuja explicados simples.',
    tituloLargo: 'Cómo funcionan los torneos y la burbuja',
    ficha: '🏆',
    cuerpo: [
      'En un torneo todos pagan la misma entrada y reciben la misma pila de fichas de torneo (que no valen dinero real: solo los premios lo valen). Las ciegas suben cada cierto tiempo, así que la presión crece y el juego se vuelve más agresivo hacia el final.',
      'El bote de premios se reparte entre las posiciones finales (normalmente el 10-15% de los jugadores cobra). La "burbuja" es el momento en el que falta una eliminación para que se pague: ahí se juega con más cuidado, porque pasar de nada a algo importa más que acumular fichas.',
      'Estrategia corta: con pocas fichas (menos de 10 ciegas) no te tiras desde el botón con cualquier par o as; empuja all-in antes de quedarte sin opciones. Con pilas grandes, presiona a los jugadores cortos con subidas en lugar de igualar.',
      'En RoyalBET los torneos se anuncian en la sección Torneos con su entrada, su bote estimado y su hora de inicio: puedes inscribirte con antelación y la mesa se te asigna automáticamente cuando comienza.',
    ],
  },
  {
    id: 'ntx',
    tab: 'fichas',
    titulo: 'Fichas NTX',
    sub: 'Cómo funcionan las fichas del servidor, la banca y los retiros.',
    tituloLargo: 'Fichas NTX: banca, mesas y retiros',
    ficha: '🪙',
    cuerpo: [
      'Las NTX son las fichas de RoyalBET. Tu saldo vive en tu cartera (sección Cartera) y de ahí cargas las mesas: cuando entras a una mesa eliges el buy-in (cuánto llevas a esa mesa) y cuando te levantas (CASH OUT) las fichas vuelven a tu cartera automáticamente.',
      'La banca se organiza en tres capas: cartera (saldo disponible), mesa (fichas jugando ahora mismo) y retiros (solicitudes a revisión). Ten siempre en la cartera lo suficiente para cubrir 20 buy-ins del nivel al que juegas.',
      'Si pierdes la conexión en plena mano, la mesa te mantiene sentado unos segundos y después juega en modo automático (check/fold) hasta que vuelvas. Tu dinero nunca se pierde por una desconexión: al reconectarte vuelves a tu mesa con tus fichas.',
      'Los retiros de NTX se procesan desde la Cartera; el sistema muestra el estado de cada solicitud. Si una mesa muestra resultados extraños, usa el botón de reporte del chat: la revisión de manos está disponible para todas las mesas.',
    ],
  },
];

const TABS = [
  { id: 'tutorial', label: 'Tutorial de Poker' },
  { id: 'torneos', label: 'Info de Torneos' },
  { id: 'fichas', label: 'Fichas NTX' },
];

export default function Guia({ onBack }) {
  const [tab, setTab] = useState('tutorial');
  const [busqueda, setBusqueda] = useState('');
  const [abierto, setAbierto] = useState(null);

  const visibles = ARTICULOS.filter(a =>
    a.tab === tab &&
    (a.titulo + a.sub + a.tituloLargo).toLowerCase().includes(busqueda.toLowerCase())
  );

  return (
    <div style={{ minHeight: '100vh', background: '#0a0c10', color: '#e8eaee', paddingBottom: '40px' }}>
      {/* Header estilo MTT: Back + título + soporte */}
      <div style={{
        position: 'sticky', top: 0, zIndex: 20, display: 'flex', alignItems: 'center',
        background: 'rgba(10,12,16,0.92)', backdropFilter: 'blur(8px)', borderBottom: '1px solid #1c1f26',
        padding: 'calc(10px + env(safe-area-inset-top)) 14px 10px',
      }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: '#c8cdd6', fontSize: '0.95rem', cursor: 'pointer' }}>‹ Volver</button>
        <div style={{ flex: 1, textAlign: 'center', fontWeight: 900, fontSize: '1.1rem' }}>Guía para Principiantes</div>
        <div style={{ width: 60, textAlign: 'right', fontSize: '1.1rem' }}>🎧</div>
      </div>

      <div style={{ padding: '14px' }}>
        {/* Buscador (MTT: "What do you want to know") */}
        <div style={{
          display: 'flex', alignItems: 'center', gap: 8, background: '#12151b',
          border: '1px solid #23252b', borderRadius: 12, padding: '11px 14px', marginBottom: 16,
        }}>
          <span style={{ color: '#5a5f69' }}>🔍</span>
          <input
            value={busqueda}
            onChange={e => setBusqueda(e.target.value)}
            placeholder="¿Qué quieres saber?"
            style={{ flex: 1, background: 'transparent', border: 'none', outline: 'none', color: '#e8eaee', fontSize: '0.95rem' }}
          />
        </div>

        {/* Tabs con subrayado menta (MTT: Poker Tutorial / Tournament Info / Tokens) */}
        <div style={{ display: 'flex', gap: 18, borderBottom: '1px solid #1c1f26', marginBottom: 16 }}>
          {TABS.map(t => (
            <button key={t.id} onClick={() => { setTab(t.id); setAbierto(null); }} style={{
              background: 'none', border: 'none', cursor: 'pointer', padding: '8px 2px 10px',
              color: tab === t.id ? '#3cf2b6' : '#8b919c', fontWeight: 800, fontSize: '0.88rem',
              borderBottom: tab === t.id ? '2px solid #3cf2b6' : '2px solid transparent', marginBottom: -1,
            }}>{t.label} ▾</button>
          ))}
        </div>

        {visibles.length === 0 && (
          <div style={{ textAlign: 'center', color: '#8b919c', padding: '30px 0' }}>No hay artículos para esa búsqueda</div>
        )}

        {/* Tarjetas degradadas verdes con ficha 3D (MTT: Beginner Guide cards) */}
        <div style={{ fontWeight: 900, fontSize: '1.1rem', marginBottom: 12 }}>
          {tab === 'tutorial' ? 'Guía Principiante' : tab === 'torneos' ? 'Torneos' : 'Fichas y Banca'}
        </div>
        {visibles.map(a => (
          <div key={a.id} style={{ marginBottom: 18 }}>
            <button onClick={() => setAbierto(abierto === a.id ? null : a.id)} style={{
              width: '100%', textAlign: 'left', border: 'none', cursor: 'pointer', borderRadius: 16, overflow: 'hidden',
              background: 'linear-gradient(115deg, #0e3d2e 0%, #0a2a22 55%, #071712 100%)',
              boxShadow: '0 8px 20px rgba(0,0,0,0.45)', padding: '18px 16px', display: 'flex', gap: 12, alignItems: 'center',
            }}>
              <div style={{ flex: 1 }}>
                <div style={{ color: '#3cf2b6', fontWeight: 900, fontSize: '1.3rem', lineHeight: 1.15 }}>{a.titulo}</div>
                <div style={{ color: '#9fb3ab', fontSize: '0.78rem', marginTop: 8, lineHeight: 1.45 }}>{a.sub}</div>
              </div>
              <div style={{ fontSize: '2.6rem', filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.5))', transform: 'rotate(-8deg)' }}>{a.ficha}</div>
            </button>
            <div style={{ fontWeight: 800, fontSize: '0.95rem', margin: '10px 2px 0', color: abierto === a.id ? '#3cf2b6' : '#e8eaee' }}>
              {a.tituloLargo} {abierto === a.id ? '▲' : '▼'}
            </div>
            {abierto === a.id && (
              <div style={{
                background: '#12151b', border: '1px solid #20242c', borderRadius: 12,
                padding: '14px 16px', marginTop: 10, display: 'flex', flexDirection: 'column', gap: 10,
              }}>
                {a.cuerpo.map((p, i) => (
                  <p key={i} style={{ margin: 0, color: '#c8cdd6', fontSize: '0.88rem', lineHeight: 1.65 }}>{p}</p>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
