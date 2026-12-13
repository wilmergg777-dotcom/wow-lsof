export const changelogData = [
  {
    version: "RoyalBET Beta v0.0.3",
    date: "13.12.2026",
    changes: [
      { title: "🔊 Voces reales de la mesa: el frontend detecta la acción de cada rival y pone la voz correcta (subió → 'Raise', igualó → 'Call', pasó → 'Fold', check → 'Check', all-in → 'All-in') con sonidos de victoria y knockout." },
      { title: "🎰 Mesa estilo MTT Sports real: rail antracita, paño verde MTT, cartas coloreadas por palo con rank gigante, dorso rojo MTT, fichas reales y panel de sizing 2BB-6BB con slider blanco." },
      { title: "⏱️ Anillo de turno con segundos y efecto bounce-in al sentarse en la mesa." },
      { title: "📱 Vista móvil estilo MTT: mesa retrato más alta y redonda, pot horizontal, marcas de agua y splash negro con logo + login negro con pestañas y botón menta." },
      { title: "🔒 Zona privada completa: Settings con pestañas menta y toggles iOS, hub Me en el Perfil con tarjetas agrupadas e Invite Friends con banda de rebate 25%." },
      { title: "💬 Frases rápidas de chat en la mesa: 12 frases estilo MTT que se envían con un toque." },
      { title: "🗂️ Tabs multimesa estilo MTT: píldoras verde/naranja para saltar entre mesas abiertas y cerrarlas." },
      { title: "🎮 3 mini juegos nuevos: Video Poker (con tabla de pagos exacta), Mines y Flip." },
      { title: "🏆 Ranking renovado con podio de plata/oro/bronce y pestañas, conectado al nuevo endpoint del servidor." },
      { title: "📚 Guía de Principiantes con buscador, pestañas y artículos completos." },
      { title: "🛠️ Fix: el Ranking ahora consulta la ruta correcta del API (antes quedaba vacío)." },
      { title: "🚪 Salida de mesa de dinero real renovada: al confirmar se libera el asiento, se muestra pantalla de carga y la página se refresca sola con el saldo actualizado." },
      { title: "💰 Recarga de fichas fiable: el botón de pagar acredita al primer toque, con reintento automático y saldo siempre fresco de la wallet." }
    ]
  },
  {
    version: "RoyalBET Beta v0.0.2",
    date: "12.11.2026",
    changes: [
      { title: "🎨 Rediseño visual estilo MTT Sports: Mesa de 6 asientos rotativa (siempre juegas desde abajo)." },
      { title: "🖼️ Avatares generados automáticamente para cada jugador en la mesa." },
      { title: "🃏 Ajuste en el tamaño de las cartas para una mejor legibilidad." },
      { title: "💬 Chat en vivo funcional en la mesa (con auto-scroll) tanto para Práctica como para Dinero Real." },
      { title: "🚀 Botón de ALL-IN añadido a la barra de acciones." },
      { title: "💰 Lógica de Side Pots (Botes Paralelos): Si un jugador va All-In con menos fichas, solo puede ganar la parte proporcional que aportó, protegiendo el resto del bote." },
      { title: "⚖️ Reparto de bote exacto en caso de empate (Split Pot), sin perder fichas sobrantes." },
      { title: "🔄 Sistema de Recarga (Rebuy) sin salir de la mesa: Si te quedas sin fichas, puedes comprar más en el mismo asiento." },
      { title: "🛠️ Fix crítico: La mesa ya no se queda en 'Esperando nueva mano' después de que un jugador recarga sus fichas." },
      { title: "🔒 Seguridad y Red: Configuración de Proxy Inverso en Apache (HTTPS) y reconexión de WebSockets para evitar bloqueos de contenido mixto." }
    ]
  },
  {
    version: "RoyalBET Beta v0.0.1",
    date: "08.11.2026",
    changes: [
      { title: "🛡️ Despliegue inicial del frontend en el VPS con certificados SSL." },
      { title: "🚫 Corrección de la base de datos y variables de entorno (.env) para el backend." },
      { title: "🛠️ Implementación del motor de juego base y sistema de apuestas." },
      { title: "🎄 Primeros avatares y diseño preliminar de la mesa de póker." }
    ]
  },
  {
    version: "RoyalBET Beta v0.0.0",
    date: "28.10.2026",
    changes: [
      { title: "🚧 Inicio del desarrollo de la plataforma RoyalBET." }
    ]
  }
];
