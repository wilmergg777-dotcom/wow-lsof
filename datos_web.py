#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# datos_web.py - v7.33 · DATOS REALES DEL XNOVA WEB, GENERADOS AUTOMÁTICAMENTE
# ═════════════════════════════════════════════════════════════════════════
# Contenido EXTRAÍDO del respaldo real del universo 1 de la web
# (uni1_vars + uni1_vars_requriements + las 133 filas completadas en web v7.32):
#   · EDIFICIOS_WEB (23)   · INVESTIGACIONES_WEB (21)
#   · NAVES_WEB (36)       · DEFENSAS_WEB (26, misiles incluidos)
#   · OFICIALES_WEB (20)   · MAPEO_WEB_BOT / REQUISITOS_WEB / REQUISITOS_BOT
# Cada entrada: id web, nombre ES canónico, clave_bot, costos reales, factor,
# estadísticas (ataque/escudo/capacidad/velocidad/consumo), fórmulas de
# producción/almacenamiento y requisitos (ids web).
# NO EDITAR A MANO: se regenera con scripts/generar_datos_web_bot.py

EDIFICIOS_WEB = {
 "1": {
  "id": 1,
  "nombre": "Mina de Metal",
  "clave_bot": "metal",
  "costos": {
   "metal": 60,
   "cristal": 15,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "(30 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "2": {
  "id": 2,
  "nombre": "Mina de Cristal",
  "clave_bot": "cristal",
  "costos": {
   "metal": 48,
   "cristal": 24,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "(20 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)",
   "deuterio": "NULL",
   "energia": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor);"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "3": {
  "id": 3,
  "nombre": "Sintetizador de Deuterio",
  "clave_bot": "deuterio",
  "costos": {
   "metal": 225,
   "cristal": 75,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "(10 * $BuildLevel * pow((1.1), $BuildLevel) * (-0.002 * $BuildTemp + 1.28) * (0.1 * $BuildLevelFactor))",
   "energia": "- (30 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "4": {
  "id": 4,
  "nombre": "Planta de Energía Solar",
  "clave_bot": "energia",
  "costos": {
   "metal": 75,
   "cristal": 30,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "(20 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "6": {
  "id": 6,
  "nombre": "Universidad",
  "clave_bot": "universidad",
  "costos": {
   "metal": 100000000,
   "cristal": 50000000,
   "deuterio": 25000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 50000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "14": 20,
   "31": 22,
   "15": 4,
   "108": 12,
   "123": 3
  }
 },
 "7": {
  "id": 7,
  "nombre": "Mina de Norio",
  "clave_bot": "mina_norio",
  "costos": {
   "metal": 500,
   "cristal": 150,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)",
   "energia": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4
  }
 },
 "12": {
  "id": 12,
  "nombre": "Planta de Fusión",
  "clave_bot": "fusion",
  "costos": {
   "metal": 900,
   "cristal": 360,
   "deuterio": 180,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "- (10 * $BuildLevel * pow(1.1,$BuildLevel) * (0.1 * $BuildLevelFactor))",
   "energia": "(30 * $BuildLevel * pow((1.05 + $BuildEnergy * 0.01), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "3": 5,
   "113": 3
  }
 },
 "14": {
  "id": 14,
  "nombre": "Fábrica de Robots",
  "clave_bot": "fabrica_robot",
  "costos": {
   "metal": 400,
   "cristal": 120,
   "deuterio": 200,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 150
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "15": {
  "id": 15,
  "nombre": "Fábrica de Nanobots",
  "clave_bot": "nano_bot",
  "costos": {
   "metal": 1000000,
   "cristal": 500000,
   "deuterio": 100000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 5000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "14": 10,
   "108": 10
  }
 },
 "17": {
  "id": 17,
  "nombre": "Mina de Germanio",
  "clave_bot": "mina_germanio",
  "costos": {
   "metal": 400,
   "cristal": 120,
   "deuterio": 200,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.6,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)",
   "energia": "-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4
  }
 },
 "21": {
  "id": 21,
  "nombre": "Hangar",
  "clave_bot": "hangar",
  "costos": {
   "metal": 400,
   "cristal": 200,
   "deuterio": 100,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "14": 2
  }
 },
 "22": {
  "id": 22,
  "nombre": "Almacén de Metal",
  "clave_bot": "almacen_metal",
  "costos": {
   "metal": 2000,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "floor(2.5 * pow(1.8331954764, $BuildLevel)) * 5000",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "23": {
  "id": 23,
  "nombre": "Almacén de Cristal",
  "clave_bot": "almacen_cristal",
  "costos": {
   "metal": 2000,
   "cristal": 1000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "floor(2.5 * pow(1.8331954764, $BuildLevel)) * 5000",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "24": {
  "id": 24,
  "nombre": "Contenedor de Deuterio",
  "clave_bot": "almacen_deuterio",
  "costos": {
   "metal": 2000,
   "cristal": 2000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "floor(2.5 * pow(1.8331954764, $BuildLevel)) * 5000"
  },
  "requisitos": {}
 },
 "25": {
  "id": 25,
  "nombre": "Almacén de Norio",
  "clave_bot": "almacen_norio",
  "costos": {
   "metal": 1000,
   "cristal": 3000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "22": 2
  }
 },
 "26": {
  "id": 26,
  "nombre": "Almacén de Germanio",
  "clave_bot": "almacen_germanio",
  "costos": {
   "metal": 1000,
   "cristal": 3000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "23": 2
  }
 },
 "31": {
  "id": 31,
  "nombre": "Laboratorio de Investigación",
  "clave_bot": "laboratorio",
  "costos": {
   "metal": 200,
   "cristal": 400,
   "deuterio": 200,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "33": {
  "id": 33,
  "nombre": "Terraformer",
  "clave_bot": "terraformer",
  "costos": {
   "metal": 0,
   "cristal": 50000,
   "deuterio": 100000,
   "energia": 1000,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 10000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "15": 1,
   "113": 12
  }
 },
 "34": {
  "id": 34,
  "nombre": "Depósito de la Alianza",
  "clave_bot": "deposito_alianza",
  "costos": {
   "metal": 20000,
   "cristal": 40000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "41": {
  "id": 41,
  "nombre": "Base Lunar",
  "clave_bot": "base_lunar",
  "costos": {
   "metal": 20000,
   "cristal": 40000,
   "deuterio": 20000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 1000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "42": {
  "id": 42,
  "nombre": "Sensor Phalanx",
  "clave_bot": "sensor_phalanx",
  "costos": {
   "metal": 20000,
   "cristal": 40000,
   "deuterio": 20000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 1200
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "41": 1
  }
 },
 "43": {
  "id": 43,
  "nombre": "Salto Cuántico",
  "clave_bot": "salto_cuantico",
  "costos": {
   "metal": 2000000,
   "cristal": 4000000,
   "deuterio": 2000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 20000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "41": 1,
   "114": 7
  }
 },
 "44": {
  "id": 44,
  "nombre": "Silo",
  "clave_bot": "silo_misiles",
  "costos": {
   "metal": 20000,
   "cristal": 20000,
   "deuterio": 1000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 1
  }
 }
}

INVESTIGACIONES_WEB = {
 "106": {
  "id": 106,
  "nombre": "Tecnología de Espionaje",
  "clave_bot": "tecnologia_espionaje",
  "costos": {
   "metal": 200,
   "cristal": 1000,
   "deuterio": 200,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 100
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 3
  }
 },
 "108": {
  "id": 108,
  "nombre": "Tecnología de Computación",
  "clave_bot": "tecnologia_computacion",
  "costos": {
   "metal": 0,
   "cristal": 400,
   "deuterio": 600,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 150
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 1
  }
 },
 "109": {
  "id": 109,
  "nombre": "Tecnología Militar",
  "clave_bot": "tecnologia_militar",
  "costos": {
   "metal": 800,
   "cristal": 200,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 40
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 4
  }
 },
 "110": {
  "id": 110,
  "nombre": "Tecnología de Defensa",
  "clave_bot": "tecnologia_defensa",
  "costos": {
   "metal": 200,
   "cristal": 600,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 40
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 3,
   "31": 6
  }
 },
 "111": {
  "id": 111,
  "nombre": "Tecnología de Blindaje",
  "clave_bot": "tecnologia_blindaje",
  "costos": {
   "metal": 1000,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 50
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 2
  }
 },
 "113": {
  "id": 113,
  "nombre": "Tecnología de Energía",
  "clave_bot": "tecnologia_energia",
  "costos": {
   "metal": 0,
   "cristal": 800,
   "deuterio": 400,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 1
  }
 },
 "114": {
  "id": 114,
  "nombre": "Tecnología de Hiperespacio",
  "clave_bot": "tecnologia_hiperespacio",
  "costos": {
   "metal": 0,
   "cristal": 4000,
   "deuterio": 2000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 2000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 5,
   "110": 5,
   "31": 7
  }
 },
 "115": {
  "id": 115,
  "nombre": "Motor de Combustión",
  "clave_bot": "motor_combustion",
  "costos": {
   "metal": 400,
   "cristal": 0,
   "deuterio": 600,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 1,
   "31": 1
  }
 },
 "117": {
  "id": 117,
  "nombre": "Motor de Impulso",
  "clave_bot": "motor_impulso",
  "costos": {
   "metal": 2000,
   "cristal": 4000,
   "deuterio": 600,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 200
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 1,
   "31": 2
  }
 },
 "118": {
  "id": 118,
  "nombre": "Propulsor Hiperespacial",
  "clave_bot": "propulsor_hiperespacial",
  "costos": {
   "metal": 10000,
   "cristal": 20000,
   "deuterio": 6000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 800
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "114": 3,
   "31": 7
  }
 },
 "120": {
  "id": 120,
  "nombre": "Tecnología Láser",
  "clave_bot": "tecnologia_laser",
  "costos": {
   "metal": 200,
   "cristal": 100,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 1,
   "113": 2
  }
 },
 "121": {
  "id": 121,
  "nombre": "Tecnología Iónica",
  "clave_bot": "tecnologia_ionica",
  "costos": {
   "metal": 1000,
   "cristal": 300,
   "deuterio": 100,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 60
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 4,
   "120": 5,
   "113": 4
  }
 },
 "122": {
  "id": 122,
  "nombre": "Tecnología de Plasma",
  "clave_bot": "tecnologia_plasma",
  "costos": {
   "metal": 2000,
   "cristal": 4000,
   "deuterio": 1000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 150
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 5,
   "113": 8,
   "120": 10,
   "121": 5
  }
 },
 "123": {
  "id": 123,
  "nombre": "Red de Investigación Intergaláctica",
  "clave_bot": "red_investigacion_intergalactica",
  "costos": {
   "metal": 240000,
   "cristal": 400000,
   "deuterio": 160000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 4000
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 10,
   "108": 8,
   "114": 8
  }
 },
 "124": {
  "id": 124,
  "nombre": "Tecnología de Expedición",
  "clave_bot": "tecnologia_expedicion",
  "costos": {
   "metal": 4000,
   "cristal": 8000,
   "deuterio": 4000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 400
  },
  "factor": 1.75,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "106": 3,
   "117": 3,
   "31": 3
  }
 },
 "131": {
  "id": 131,
  "nombre": "Máxima Producción de Metal",
  "clave_bot": "max_produccion_metal",
  "costos": {
   "metal": 750,
   "cristal": 500,
   "deuterio": 250,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 150
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 8,
   "113": 5
  }
 },
 "132": {
  "id": 132,
  "nombre": "Máxima Producción de Cristal",
  "clave_bot": "max_produccion_cristal",
  "costos": {
   "metal": 1000,
   "cristal": 750,
   "deuterio": 500,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 200
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 8,
   "113": 5
  }
 },
 "133": {
  "id": 133,
  "nombre": "Máxima Producción de Deuterio",
  "clave_bot": "max_produccion_deuterio",
  "costos": {
   "metal": 1250,
   "cristal": 1000,
   "deuterio": 750,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 250
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 8,
   "113": 5
  }
 },
 "134": {
  "id": 134,
  "nombre": "Tecnología de Procesado de Norium",
  "clave_bot": "procesado_norium",
  "costos": {
   "metal": 1000,
   "cristal": 850,
   "deuterio": 610,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 200
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 5,
   "108": 8
  }
 },
 "135": {
  "id": 135,
  "nombre": "Tecnología de Procesado de Germanium",
  "clave_bot": "procesado_germanium",
  "costos": {
   "metal": 1200,
   "cristal": 900,
   "deuterio": 700,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 200
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 5,
   "108": 8
  }
 },
 "199": {
  "id": 199,
  "nombre": "Tecnología de Gravitón",
  "clave_bot": "tecnologia_graviton",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 300000,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 5000
  },
  "factor": 3,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "31": 12
  }
 }
}

NAVES_WEB = {
 "202": {
  "id": 202,
  "nombre": "Nave Pequeña de Carga",
  "clave_bot": "nave_carga_pequena",
  "costos": {
   "metal": 2000,
   "cristal": 2000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5,
   "escudo": 10,
   "capacidad": 5000,
   "velocidad": 5000,
   "consumo": 10
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 2,
   "115": 2
  }
 },
 "203": {
  "id": 203,
  "nombre": "Nave Grande de Carga",
  "clave_bot": "nave_carga_grande",
  "costos": {
   "metal": 6000,
   "cristal": 6000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 300,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5,
   "escudo": 25,
   "capacidad": 25000,
   "velocidad": 7500,
   "consumo": 50
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4,
   "115": 6
  }
 },
 "204": {
  "id": 204,
  "nombre": "Cazador Ligero",
  "clave_bot": "cazador_ligero",
  "costos": {
   "metal": 3000,
   "cristal": 1000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 50,
   "escudo": 10,
   "capacidad": 50,
   "velocidad": 12500,
   "consumo": 20
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 1,
   "115": 1
  }
 },
 "205": {
  "id": 205,
  "nombre": "Cazador Pesado",
  "clave_bot": "cazador_pesado",
  "costos": {
   "metal": 6000,
   "cristal": 4000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 150,
   "escudo": 25,
   "capacidad": 100,
   "velocidad": 10000,
   "consumo": 75
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 3,
   "111": 2,
   "117": 2
  }
 },
 "206": {
  "id": 206,
  "nombre": "Crucero",
  "clave_bot": "crucero",
  "costos": {
   "metal": 20000,
   "cristal": 7000,
   "deuterio": 2000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 6000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 400,
   "escudo": 50,
   "capacidad": 800,
   "velocidad": 15000,
   "consumo": 300
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 5,
   "117": 4,
   "121": 2
  }
 },
 "207": {
  "id": 207,
  "nombre": "Nave de Batalla",
  "clave_bot": "nave_batalla",
  "costos": {
   "metal": 45000,
   "cristal": 15000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 10000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1000,
   "escudo": 200,
   "capacidad": 1500,
   "velocidad": 10000,
   "consumo": 250
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 7,
   "118": 4
  }
 },
 "208": {
  "id": 208,
  "nombre": "Colonizador",
  "clave_bot": "colonizador",
  "costos": {
   "metal": 10000,
   "cristal": 20000,
   "deuterio": 10000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1200,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 50,
   "escudo": 100,
   "capacidad": 7500,
   "velocidad": 2500,
   "consumo": 1000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4,
   "117": 3
  }
 },
 "209": {
  "id": 209,
  "nombre": "Reciclador",
  "clave_bot": "reciclador",
  "costos": {
   "metal": 10000,
   "cristal": 6000,
   "deuterio": 2000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 10,
   "capacidad": 20000,
   "velocidad": 2000,
   "consumo": 300
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4,
   "115": 6,
   "110": 2
  }
 },
 "210": {
  "id": 210,
  "nombre": "Sonda de Espionaje",
  "clave_bot": "sonda_espionaje",
  "costos": {
   "metal": 0,
   "cristal": 1000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 50,
   "germanio": 500
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 5,
   "velocidad": 100000000,
   "consumo": 1
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 3,
   "115": 3,
   "106": 2
  }
 },
 "211": {
  "id": 211,
  "nombre": "Bombardero",
  "clave_bot": "bombardero",
  "costos": {
   "metal": 50000,
   "cristal": 25000,
   "deuterio": 15000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 30000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1000,
   "escudo": 500,
   "capacidad": 500,
   "velocidad": 4000,
   "consumo": 1000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "117": 6,
   "21": 8,
   "122": 5
  }
 },
 "212": {
  "id": 212,
  "nombre": "Satélite Solar",
  "clave_bot": "satelite_solar",
  "costos": {
   "metal": 0,
   "cristal": 2000,
   "deuterio": 500,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "((($BuildTemp + 160) / 6) * (0.1 * $BuildLevelFactor) * $BuildLevel)"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 1
  }
 },
 "213": {
  "id": 213,
  "nombre": "Destructor",
  "clave_bot": "destructor",
  "costos": {
   "metal": 60000,
   "cristal": 50000,
   "deuterio": 15000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 40000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 2000,
   "escudo": 500,
   "capacidad": 2000,
   "velocidad": 5000,
   "consumo": 1000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 9,
   "118": 6,
   "114": 5
  }
 },
 "214": {
  "id": 214,
  "nombre": "Estrella de la Muerte",
  "clave_bot": "estrella_muerte",
  "costos": {
   "metal": 5000000,
   "cristal": 4000000,
   "deuterio": 1000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 9000000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 200000,
   "escudo": 50000,
   "capacidad": 1000000,
   "velocidad": 200,
   "consumo": 1
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 12,
   "118": 7,
   "114": 6,
   "199": 1
  }
 },
 "215": {
  "id": 215,
  "nombre": "Acorazado",
  "clave_bot": "acorazado",
  "costos": {
   "metal": 30000,
   "cristal": 40000,
   "deuterio": 15000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1400,
   "escudo": 400,
   "capacidad": 750,
   "velocidad": 10000,
   "consumo": 250
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "114": 5,
   "120": 12,
   "118": 5,
   "21": 8
  }
 },
 "216": {
  "id": 216,
  "nombre": "Luna Negra",
  "clave_bot": "luna_negra",
  "costos": {
   "metal": 8000000,
   "cristal": 2000000,
   "deuterio": 1500000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 80000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 180000,
   "escudo": 70000,
   "capacidad": 15000000,
   "velocidad": 900,
   "consumo": 250
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "106": 12,
   "21": 15,
   "109": 14,
   "110": 14,
   "111": 15,
   "114": 10,
   "120": 20,
   "199": 3
  }
 },
 "217": {
  "id": 217,
  "nombre": "Transporte Espacial",
  "clave_bot": "transporte_espacial",
  "costos": {
   "metal": 35000,
   "cristal": 20000,
   "deuterio": 1500,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1500,
   "germanio": 8000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 50,
   "escudo": 120,
   "capacidad": 400000000,
   "velocidad": 6000,
   "consumo": 90
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "111": 10,
   "21": 14,
   "114": 10,
   "110": 14,
   "117": 15
  }
 },
 "218": {
  "id": 218,
  "nombre": "Avatar",
  "clave_bot": "avatar",
  "costos": {
   "metal": 275000000,
   "cristal": 130000000,
   "deuterio": 60000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 120000000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 35000000,
   "escudo": 2000000,
   "capacidad": 50000000,
   "velocidad": 10,
   "consumo": 10000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 18,
   "109": 20,
   "110": 20,
   "111": 20,
   "114": 15,
   "118": 20,
   "120": 25,
   "199": 8
  }
 },
 "219": {
  "id": 219,
  "nombre": "Mega-Reciclador",
  "clave_bot": "mega_reciclador",
  "costos": {
   "metal": 1000000,
   "cristal": 600000,
   "deuterio": 200000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 300000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 1000,
   "capacidad": 200000000,
   "velocidad": 7500,
   "consumo": 300
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 15,
   "109": 15,
   "110": 15,
   "111": 15,
   "118": 8
  }
 },
 "220": {
  "id": 220,
  "nombre": "Colector Intergaláctico de Materia Oscura",
  "clave_bot": "extractor_mo",
  "costos": {
   "metal": 6000000,
   "cristal": 7000000,
   "deuterio": 3000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 100000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5,
   "escudo": 50000,
   "capacidad": 6000000,
   "velocidad": 100,
   "consumo": 100000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 9,
   "114": 5,
   "118": 6
  }
 },
 "221": {
  "id": 221,
  "nombre": "Titán Estelar",
  "clave_bot": "titan_estelar",
  "costos": {
   "metal": 350000000,
   "cristal": 170000000,
   "deuterio": 80000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 3500000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 70000000,
   "escudo": 4000000,
   "capacidad": 100000000,
   "velocidad": 11,
   "consumo": 12000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 23,
   "109": 25,
   "110": 25,
   "111": 25,
   "114": 20,
   "118": 25,
   "120": 30,
   "121": 18,
   "199": 13
  }
 },
 "222": {
  "id": 222,
  "nombre": "Coloso de Guerra",
  "clave_bot": "coloso_guerra",
  "costos": {
   "metal": 100000000,
   "cristal": 50000000,
   "deuterio": 20000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1500000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 15000000,
   "escudo": 1200000,
   "capacidad": 20000000,
   "velocidad": 50,
   "consumo": 2000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 15,
   "109": 17,
   "110": 17,
   "111": 17,
   "114": 12,
   "118": 12,
   "120": 22,
   "199": 5
  }
 },
 "223": {
  "id": 223,
  "nombre": "Acorazado de Elite",
  "clave_bot": "acorazado_elite",
  "costos": {
   "metal": 60000,
   "cristal": 40000,
   "deuterio": 15000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 2000,
   "escudo": 600,
   "capacidad": 1000,
   "velocidad": 10000,
   "consumo": 300
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 10,
   "111": 8,
   "114": 6,
   "118": 7,
   "120": 15,
   "199": 2
  }
 },
 "224": {
  "id": 224,
  "nombre": "Fragata Pesada",
  "clave_bot": "fragata_pesada",
  "costos": {
   "metal": 80000,
   "cristal": 60000,
   "deuterio": 25000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 3000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 2600,
   "escudo": 900,
   "capacidad": 1200,
   "velocidad": 9000,
   "consumo": 400
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 12,
   "109": 5,
   "110": 5,
   "111": 10,
   "114": 8,
   "118": 9,
   "120": 18,
   "199": 3
  }
 },
 "225": {
  "id": 225,
  "nombre": "Corbeta de Asalto",
  "clave_bot": "corbeta_asalto",
  "costos": {
   "metal": 40000,
   "cristal": 25000,
   "deuterio": 5000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1200,
   "escudo": 300,
   "capacidad": 1500,
   "velocidad": 8000,
   "consumo": 500
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 8,
   "110": 7,
   "117": 8,
   "619": 3
  }
 },
 "226": {
  "id": 226,
  "nombre": "Acorazado de Asedio",
  "clave_bot": "acorazado_asedio",
  "costos": {
   "metal": 140000,
   "cristal": 80000,
   "deuterio": 25000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 4000,
   "escudo": 1000,
   "capacidad": 4000,
   "velocidad": 4500,
   "consumo": 2000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 10,
   "110": 10,
   "114": 4,
   "619": 5
  }
 },
 "227": {
  "id": 227,
  "nombre": "Súper Carguero",
  "clave_bot": "super_carguero",
  "costos": {
   "metal": 30000,
   "cristal": 20000,
   "deuterio": 10000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 20,
   "escudo": 150,
   "capacidad": 100000,
   "velocidad": 6000,
   "consumo": 150
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 7,
   "115": 8,
   "619": 1
  }
 },
 "228": {
  "id": 228,
  "nombre": "Cazador Furtivo",
  "clave_bot": "cazador_furtivo",
  "costos": {
   "metal": 8000,
   "cristal": 4000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 300,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 150,
   "escudo": 40,
   "capacidad": 60,
   "velocidad": 14000,
   "consumo": 25
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "117": 5,
   "109": 8
  }
 },
 "229": {
  "id": 229,
  "nombre": "Fragata de Plasma",
  "clave_bot": "fragata_plasma",
  "costos": {
   "metal": 18000,
   "cristal": 14000,
   "deuterio": 3000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 800,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 500,
   "escudo": 120,
   "capacidad": 150,
   "velocidad": 11000,
   "consumo": 60
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "124": 4,
   "117": 8
  }
 },
 "230": {
  "id": 230,
  "nombre": "Crucero Blindado",
  "clave_bot": "crucero_blindado",
  "costos": {
   "metal": 30000,
   "cristal": 24000,
   "deuterio": 8000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1200,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 800,
   "escudo": 700,
   "capacidad": 400,
   "velocidad": 9000,
   "consumo": 90
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "110": 12,
   "121": 5
  }
 },
 "231": {
  "id": 231,
  "nombre": "Nodriza Ligera",
  "clave_bot": "nodriza_ligera",
  "costos": {
   "metal": 45000,
   "cristal": 35000,
   "deuterio": 12000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1800,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 180,
   "escudo": 400,
   "capacidad": 25000,
   "velocidad": 6000,
   "consumo": 140
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "108": 10,
   "114": 3,
   "111": 8
  }
 },
 "232": {
  "id": 232,
  "nombre": "Acorazado de Norio",
  "clave_bot": "acorazado_norio",
  "costos": {
   "metal": 60000,
   "cristal": 45000,
   "deuterio": 15000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1900,
   "escudo": 500,
   "capacidad": 2000,
   "velocidad": 9500,
   "consumo": 180
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "134": 3,
   "121": 10
  }
 },
 "233": {
  "id": 233,
  "nombre": "Portaestaciones",
  "clave_bot": "portaestaciones",
  "costos": {
   "metal": 120000,
   "cristal": 90000,
   "deuterio": 40000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 4000,
   "germanio": 8000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 600,
   "escudo": 1200,
   "capacidad": 10000,
   "velocidad": 5000,
   "consumo": 250
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "114": 6,
   "108": 15
  }
 },
 "234": {
  "id": 234,
  "nombre": "Taladrador de Norio",
  "clave_bot": "taladrador_norio",
  "costos": {
   "metal": 25000,
   "cristal": 10000,
   "deuterio": 5000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 20,
   "escudo": 60,
   "capacidad": 500,
   "velocidad": 7000,
   "consumo": 80
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "611": 2,
   "21": 8
  }
 },
 "235": {
  "id": 235,
  "nombre": "Corbeta del Destructor",
  "clave_bot": "corbeta_destructor",
  "costos": {
   "metal": 40000,
   "cristal": 30000,
   "deuterio": 10000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1200,
   "escudo": 250,
   "capacidad": 300,
   "velocidad": 13000,
   "consumo": 120
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "612": 1
  }
 },
 "236": {
  "id": 236,
  "nombre": "Fragata del General",
  "clave_bot": "fragata_general",
  "costos": {
   "metal": 150000,
   "cristal": 110000,
   "deuterio": 45000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 3000,
   "germanio": 2000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5000,
   "escudo": 900,
   "capacidad": 1500,
   "velocidad": 10500,
   "consumo": 280
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "613": 2
  }
 },
 "237": {
  "id": 237,
  "nombre": "Dreadnought del Emperador",
  "clave_bot": "dreadnought_emperador",
  "costos": {
   "metal": 220000000,
   "cristal": 90000000,
   "deuterio": 35000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2000000,
   "germanio": 500000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 25000000,
   "escudo": 900000,
   "capacidad": 8000000,
   "velocidad": 30,
   "consumo": 100000
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "615": 1,
   "199": 5
  }
 }
}

DEFENSAS_WEB = {
 "401": {
  "id": 401,
  "nombre": "Lanzamisiles",
  "clave_bot": "lanza_misiles",
  "costos": {
   "metal": 2000,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 80,
   "escudo": 20,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 1
  }
 },
 "402": {
  "id": 402,
  "nombre": "Láser Pequeño",
  "clave_bot": "laser_ligero",
  "costos": {
   "metal": 1500,
   "cristal": 500,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 100,
   "escudo": 25,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 1,
   "21": 2,
   "120": 3
  }
 },
 "403": {
  "id": 403,
  "nombre": "Láser Grande",
  "clave_bot": "laser_pesado",
  "costos": {
   "metal": 6000,
   "cristal": 2000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 150,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 250,
   "escudo": 100,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "113": 3,
   "21": 4,
   "120": 6
  }
 },
 "404": {
  "id": 404,
  "nombre": "Cañón Gauss",
  "clave_bot": "canion_gauss",
  "costos": {
   "metal": 20000,
   "cristal": 15000,
   "deuterio": 2000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 3000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1100,
   "escudo": 200,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 6,
   "113": 6,
   "109": 3,
   "110": 1
  }
 },
 "405": {
  "id": 405,
  "nombre": "Cañón Iónico",
  "clave_bot": "canion_ionico",
  "costos": {
   "metal": 2000,
   "cristal": 6000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 150,
   "escudo": 500,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 4,
   "121": 4
  }
 },
 "406": {
  "id": 406,
  "nombre": "Cañón de Plasma",
  "clave_bot": "canion_plasma",
  "costos": {
   "metal": 50000,
   "cristal": 50000,
   "deuterio": 30000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 20000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5000,
   "escudo": 300,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 8,
   "122": 7
  }
 },
 "407": {
  "id": 407,
  "nombre": "Cúpula Pequeña de Protección",
  "clave_bot": "escudo_pequeno",
  "costos": {
   "metal": 10000,
   "cristal": 10000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 300,
   "germanio": 2000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 2000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "110": 2,
   "21": 1
  }
 },
 "408": {
  "id": 408,
  "nombre": "Cúpula Grande de Protección",
  "clave_bot": "escudo_grande",
  "costos": {
   "metal": 50000,
   "cristal": 50000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1000,
   "germanio": 8000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 10000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "110": 6,
   "21": 6
  }
 },
 "409": {
  "id": 409,
  "nombre": "Protección Planetaria",
  "clave_bot": "proteccion_planetaria",
  "costos": {
   "metal": 10000000,
   "cristal": 5000000,
   "deuterio": 2500000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 50000,
   "germanio": 150000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 1500000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "609": 1
  }
 },
 "410": {
  "id": 410,
  "nombre": "Cañón de Gravitón",
  "clave_bot": "canion_graviton",
  "costos": {
   "metal": 15000000,
   "cristal": 15000000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 80000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 900000,
   "escudo": 80000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "199": 7,
   "21": 18,
   "109": 20
  }
 },
 "411": {
  "id": 411,
  "nombre": "Plataforma de Defensa Orbital",
  "clave_bot": "plataforma_orbital",
  "costos": {
   "metal": 5000000000,
   "cristal": 2000000000,
   "deuterio": 500000000,
   "energia": 1000000,
   "materia_oscura": 10000,
   "norio": 800000000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 400000000,
   "escudo": 2000000000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "199": 10,
   "110": 22,
   "122": 20,
   "108": 15,
   "111": 25,
   "113": 20,
   "608": 2,
   "21": 20
  }
 },
 "412": {
  "id": 412,
  "nombre": "Torreta de Riel",
  "clave_bot": "torreta_riel",
  "costos": {
   "metal": 15000,
   "cristal": 5000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 700,
   "escudo": 250,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 6,
   "109": 5,
   "120": 8
  }
 },
 "413": {
  "id": 413,
  "nombre": "Cañón de Antimateria",
  "clave_bot": "canion_antimateria",
  "costos": {
   "metal": 200000,
   "cristal": 150000,
   "deuterio": 50000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 15000,
   "escudo": 1500,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 10,
   "109": 10,
   "110": 8,
   "122": 8
  }
 },
 "414": {
  "id": 414,
  "nombre": "Bastión Estelar",
  "clave_bot": "bastion_estelar",
  "costos": {
   "metal": 60000000,
   "cristal": 30000000,
   "deuterio": 10000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 5000000,
   "escudo": 800000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 18,
   "109": 18,
   "110": 18,
   "111": 18,
   "199": 6
  }
 },
 "415": {
  "id": 415,
  "nombre": "Escudo Deflector",
  "clave_bot": "escudo_deflector",
  "costos": {
   "metal": 15000000,
   "cristal": 20000000,
   "deuterio": 4000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 30000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 300,
   "escudo": 1200000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "21": 15,
   "110": 15,
   "111": 15,
   "114": 10
  }
 },
 "416": {
  "id": 416,
  "nombre": "Cañón de Plasma Pesado",
  "clave_bot": "plasma_pesado",
  "costos": {
   "metal": 60000,
   "cristal": 50000,
   "deuterio": 20000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 2500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 4800,
   "escudo": 500,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "124": 6
  }
 },
 "417": {
  "id": 417,
  "nombre": "Torre de Iones Avanzada",
  "clave_bot": "torre_iones_avanzada",
  "costos": {
   "metal": 12000,
   "cristal": 26000,
   "deuterio": 5000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 800,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 700,
   "escudo": 1700,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "121": 12
  }
 },
 "418": {
  "id": 418,
  "nombre": "Red Antimisiles Orbital",
  "clave_bot": "red_antimisiles_orbital",
  "costos": {
   "metal": 15000,
   "cristal": 10000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 400,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 60,
   "escudo": 1000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "110": 8,
   "44": 4
  }
 },
 "419": {
  "id": 419,
  "nombre": "Escudo Planetario",
  "clave_bot": "escudo_planetario",
  "costos": {
   "metal": 80000,
   "cristal": 80000,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1000,
   "germanio": 12000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 24000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "111": 15
  }
 },
 "420": {
  "id": 420,
  "nombre": "Cañón Gravitónico Mejorado",
  "clave_bot": "canion_graviton_mejorado",
  "costos": {
   "metal": 12000000,
   "cristal": 10000000,
   "deuterio": 2000000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 20000,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 900000,
   "escudo": 100000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "199": 3,
   "124": 15
  }
 },
 "421": {
  "id": 421,
  "nombre": "Torre del Defensor",
  "clave_bot": "torre_defensor",
  "costos": {
   "metal": 45000,
   "cristal": 35000,
   "deuterio": 8000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1500,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 3400,
   "escudo": 600,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "608": 3
  }
 },
 "422": {
  "id": 422,
  "nombre": "Bastión del Búnker",
  "clave_bot": "bastion_bunker",
  "costos": {
   "metal": 300000,
   "cristal": 250000,
   "deuterio": 60000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 5000,
   "germanio": 3000
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 20000,
   "escudo": 7000,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "609": 1
  }
 },
 "502": {
  "id": 502,
  "nombre": "Misil de Intercepción",
  "clave_bot": "misil_interceptor",
  "costos": {
   "metal": 8000,
   "cristal": 0,
   "deuterio": 2000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 1,
   "escudo": 1,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "44": 2,
   "21": 1
  }
 },
 "503": {
  "id": 503,
  "nombre": "Misil Interplanetario",
  "clave_bot": "misil_interplanetario",
  "costos": {
   "metal": 12500,
   "cristal": 2500,
   "deuterio": 10000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 12000,
   "escudo": 1,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "44": 4,
   "21": 1,
   "117": 1
  }
 },
 "504": {
  "id": 504,
  "nombre": "Misil Antimateria",
  "clave_bot": "misil_antimateria",
  "costos": {
   "metal": 40000,
   "cristal": 30000,
   "deuterio": 20000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 1200,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 40000,
   "escudo": 1,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "44": 8,
   "21": 6,
   "117": 5,
   "118": 3,
   "109": 12,
   "111": 10
  }
 },
 "505": {
  "id": 505,
  "nombre": "Interceptor Avanzado",
  "clave_bot": "interceptor_avanzado",
  "costos": {
   "metal": 20000,
   "cristal": 10000,
   "deuterio": 8000,
   "energia": 0,
   "materia_oscura": 0,
   "norio": 800,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 3,
   "escudo": 3,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "44": 6,
   "21": 5,
   "111": 12,
   "109": 10,
   "121": 5
  }
 }
}

OFICIALES_WEB = {
 "601": {
  "id": 601,
  "nombre": "Geólogo",
  "clave_bot": "geologo",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "602": {
  "id": 602,
  "nombre": "Almirante",
  "clave_bot": "almirante",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {}
 },
 "603": {
  "id": 603,
  "nombre": "Ingeniero",
  "clave_bot": "ingeniero",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1250,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.3,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "601": 5
  }
 },
 "604": {
  "id": 604,
  "nombre": "Tecnócrata",
  "clave_bot": "tecnocrata",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1250,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.3,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "602": 5
  }
 },
 "605": {
  "id": 605,
  "nombre": "Constructor",
  "clave_bot": "constructor",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1700,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.4,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "601": 10,
   "603": 2
  }
 },
 "606": {
  "id": 606,
  "nombre": "Científico",
  "clave_bot": "cientifico",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1700,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.4,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "601": 10,
   "603": 2
  }
 },
 "607": {
  "id": 607,
  "nombre": "Almacenista",
  "clave_bot": "almacenista",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 2500,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.55,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "605": 1
  }
 },
 "608": {
  "id": 608,
  "nombre": "Defensor",
  "clave_bot": "defensor",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 2500,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.55,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "606": 1
  }
 },
 "609": {
  "id": 609,
  "nombre": "Protector",
  "clave_bot": "protector",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "601": 20,
   "603": 10,
   "605": 3,
   "606": 3,
   "607": 2,
   "608": 2
  }
 },
 "610": {
  "id": 610,
  "nombre": "Espía",
  "clave_bot": "espia",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 2500,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.55,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "602": 10,
   "604": 5
  }
 },
 "611": {
  "id": 611,
  "nombre": "Comandante",
  "clave_bot": "comandante",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1700,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.4,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "602": 10,
   "604": 5
  }
 },
 "612": {
  "id": 612,
  "nombre": "Destructor (oficial)",
  "clave_bot": "destructor_oficial",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "610": 1
  }
 },
 "613": {
  "id": 613,
  "nombre": "General (oficial)",
  "clave_bot": "general_oficial",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1700,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.4,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "611": 1
  }
 },
 "614": {
  "id": 614,
  "nombre": "Conquistador",
  "clave_bot": "conquistador",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "602": 20,
   "604": 10,
   "610": 2,
   "611": 2,
   "612": 1,
   "613": 3
  }
 },
 "615": {
  "id": 615,
  "nombre": "Emperador",
  "clave_bot": "emperador",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 5000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "614": 1,
   "609": 1
  }
 },
 "616": {
  "id": 616,
  "nombre": "Astrónomo",
  "clave_bot": "astronomo",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "106": 8,
   "602": 10
  }
 },
 "617": {
  "id": 617,
  "nombre": "Comerciante",
  "clave_bot": "comerciante",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "605": 3,
   "606": 2,
   "601": 7
  }
 },
 "618": {
  "id": 618,
  "nombre": "Navegante",
  "clave_bot": "navegante",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.2,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "610": 3,
   "602": 7,
   "604": 6
  }
 },
 "619": {
  "id": 619,
  "nombre": "Supervisor",
  "clave_bot": "supervisor",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 2000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1.5,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "605": 5,
   "603": 5,
   "602": 5
  }
 },
 "620": {
  "id": 620,
  "nombre": "Cartógrafo",
  "clave_bot": "cartografo",
  "costos": {
   "metal": 0,
   "cristal": 0,
   "deuterio": 0,
   "energia": 0,
   "materia_oscura": 1000,
   "norio": 0,
   "germanio": 0
  },
  "factor": 1,
  "estadisticas": {
   "ataque": 0,
   "escudo": 0,
   "capacidad": 0,
   "velocidad": 0,
   "consumo": 0
  },
  "produccion": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL",
   "energia": "NULL"
  },
  "almacenamiento": {
   "metal": "NULL",
   "cristal": "NULL",
   "deuterio": "NULL"
  },
  "requisitos": {
   "610": 1,
   "106": 10
  }
 }
}

MAPEO_WEB_BOT = {
 "1": "metal",
 "2": "cristal",
 "3": "deuterio",
 "4": "energia",
 "6": "universidad",
 "7": "mina_norio",
 "12": "fusion",
 "14": "fabrica_robot",
 "15": "nano_bot",
 "17": "mina_germanio",
 "21": "hangar",
 "22": "almacen_metal",
 "23": "almacen_cristal",
 "24": "almacen_deuterio",
 "25": "almacen_norio",
 "26": "almacen_germanio",
 "31": "laboratorio",
 "33": "terraformer",
 "34": "deposito_alianza",
 "41": "base_lunar",
 "42": "sensor_phalanx",
 "43": "salto_cuantico",
 "44": "silo_misiles",
 "106": "tecnologia_espionaje",
 "108": "tecnologia_computacion",
 "109": "tecnologia_militar",
 "110": "tecnologia_defensa",
 "111": "tecnologia_blindaje",
 "113": "tecnologia_energia",
 "114": "tecnologia_hiperespacio",
 "115": "motor_combustion",
 "117": "motor_impulso",
 "118": "propulsor_hiperespacial",
 "120": "tecnologia_laser",
 "121": "tecnologia_ionica",
 "122": "tecnologia_plasma",
 "123": "red_investigacion_intergalactica",
 "124": "tecnologia_expedicion",
 "131": "max_produccion_metal",
 "132": "max_produccion_cristal",
 "133": "max_produccion_deuterio",
 "134": "procesado_norium",
 "135": "procesado_germanium",
 "199": "tecnologia_graviton",
 "202": "nave_carga_pequena",
 "203": "nave_carga_grande",
 "204": "cazador_ligero",
 "205": "cazador_pesado",
 "206": "crucero",
 "207": "nave_batalla",
 "208": "colonizador",
 "209": "reciclador",
 "210": "sonda_espionaje",
 "211": "bombardero",
 "212": "satelite_solar",
 "213": "destructor",
 "214": "estrella_muerte",
 "215": "acorazado",
 "216": "luna_negra",
 "217": "transporte_espacial",
 "218": "avatar",
 "219": "mega_reciclador",
 "220": "extractor_mo",
 "221": "titan_estelar",
 "222": "coloso_guerra",
 "223": "acorazado_elite",
 "224": "fragata_pesada",
 "225": "corbeta_asalto",
 "226": "acorazado_asedio",
 "227": "super_carguero",
 "228": "cazador_furtivo",
 "229": "fragata_plasma",
 "230": "crucero_blindado",
 "231": "nodriza_ligera",
 "232": "acorazado_norio",
 "233": "portaestaciones",
 "234": "taladrador_norio",
 "235": "corbeta_destructor",
 "236": "fragata_general",
 "237": "dreadnought_emperador",
 "401": "lanza_misiles",
 "402": "laser_ligero",
 "403": "laser_pesado",
 "404": "canion_gauss",
 "405": "canion_ionico",
 "406": "canion_plasma",
 "407": "escudo_pequeno",
 "408": "escudo_grande",
 "409": "proteccion_planetaria",
 "410": "canion_graviton",
 "411": "plataforma_orbital",
 "412": "torreta_riel",
 "413": "canion_antimateria",
 "414": "bastion_estelar",
 "415": "escudo_deflector",
 "416": "plasma_pesado",
 "417": "torre_iones_avanzada",
 "418": "red_antimisiles_orbital",
 "419": "escudo_planetario",
 "420": "canion_graviton_mejorado",
 "421": "torre_defensor",
 "422": "bastion_bunker",
 "502": "misil_interceptor",
 "503": "misil_interplanetario",
 "504": "misil_antimateria",
 "505": "interceptor_avanzado",
 "601": "geologo",
 "602": "almirante",
 "603": "ingeniero",
 "604": "tecnocrata",
 "605": "constructor",
 "606": "cientifico",
 "607": "almacenista",
 "608": "defensor",
 "609": "protector",
 "610": "espia",
 "611": "comandante",
 "612": "destructor_oficial",
 "613": "general_oficial",
 "614": "conquistador",
 "615": "emperador",
 "616": "astronomo",
 "617": "comerciante",
 "618": "navegante",
 "619": "supervisor",
 "620": "cartografo"
}

REQUISITOS_WEB = {
 "6": {
  "14": 20,
  "31": 22,
  "15": 4,
  "108": 12,
  "123": 3
 },
 "12": {
  "3": 5,
  "113": 3
 },
 "15": {
  "14": 10,
  "108": 10
 },
 "21": {
  "14": 2
 },
 "33": {
  "15": 1,
  "113": 12
 },
 "42": {
  "41": 1
 },
 "43": {
  "41": 1,
  "114": 7
 },
 "44": {
  "21": 1
 },
 "106": {
  "31": 3
 },
 "108": {
  "31": 1
 },
 "109": {
  "31": 4
 },
 "110": {
  "113": 3,
  "31": 6
 },
 "111": {
  "31": 2
 },
 "113": {
  "31": 1
 },
 "114": {
  "113": 5,
  "110": 5,
  "31": 7
 },
 "115": {
  "113": 1,
  "31": 1
 },
 "117": {
  "113": 1,
  "31": 2
 },
 "118": {
  "114": 3,
  "31": 7
 },
 "120": {
  "31": 1,
  "113": 2
 },
 "121": {
  "31": 4,
  "120": 5,
  "113": 4
 },
 "122": {
  "31": 5,
  "113": 8,
  "120": 10,
  "121": 5
 },
 "123": {
  "31": 10,
  "108": 8,
  "114": 8
 },
 "124": {
  "106": 3,
  "117": 3,
  "31": 3
 },
 "131": {
  "31": 8,
  "113": 5
 },
 "132": {
  "31": 8,
  "113": 5
 },
 "133": {
  "31": 8,
  "113": 5
 },
 "199": {
  "31": 12
 },
 "202": {
  "21": 2,
  "115": 2
 },
 "203": {
  "21": 4,
  "115": 6
 },
 "204": {
  "21": 1,
  "115": 1
 },
 "205": {
  "21": 3,
  "111": 2,
  "117": 2
 },
 "206": {
  "21": 5,
  "117": 4,
  "121": 2
 },
 "207": {
  "21": 7,
  "118": 4
 },
 "208": {
  "21": 4,
  "117": 3
 },
 "209": {
  "21": 4,
  "115": 6,
  "110": 2
 },
 "210": {
  "21": 3,
  "115": 3,
  "106": 2
 },
 "211": {
  "117": 6,
  "21": 8,
  "122": 5
 },
 "212": {
  "21": 1
 },
 "213": {
  "21": 9,
  "118": 6,
  "114": 5
 },
 "214": {
  "21": 12,
  "118": 7,
  "114": 6,
  "199": 1
 },
 "215": {
  "114": 5,
  "120": 12,
  "118": 5,
  "21": 8
 },
 "216": {
  "106": 12,
  "21": 15,
  "109": 14,
  "110": 14,
  "111": 15,
  "114": 10,
  "120": 20,
  "199": 3
 },
 "217": {
  "111": 10,
  "21": 14,
  "114": 10,
  "110": 14,
  "117": 15
 },
 "218": {
  "21": 18,
  "109": 20,
  "110": 20,
  "111": 20,
  "114": 15,
  "118": 20,
  "120": 25,
  "199": 8
 },
 "219": {
  "21": 15,
  "109": 15,
  "110": 15,
  "111": 15,
  "118": 8
 },
 "220": {
  "21": 9,
  "114": 5,
  "118": 6
 },
 "401": {
  "21": 1
 },
 "402": {
  "113": 1,
  "21": 2,
  "120": 3
 },
 "403": {
  "113": 3,
  "21": 4,
  "120": 6
 },
 "404": {
  "21": 6,
  "113": 6,
  "109": 3,
  "110": 1
 },
 "405": {
  "21": 4,
  "121": 4
 },
 "406": {
  "21": 8,
  "122": 7
 },
 "407": {
  "110": 2,
  "21": 1
 },
 "408": {
  "110": 6,
  "21": 6
 },
 "409": {
  "609": 1
 },
 "410": {
  "199": 7,
  "21": 18,
  "109": 20
 },
 "411": {
  "199": 10,
  "110": 22,
  "122": 20,
  "108": 15,
  "111": 25,
  "113": 20,
  "608": 2,
  "21": 20
 },
 "502": {
  "44": 2,
  "21": 1
 },
 "503": {
  "44": 4,
  "21": 1,
  "117": 1
 },
 "603": {
  "601": 5
 },
 "604": {
  "602": 5
 },
 "605": {
  "601": 10,
  "603": 2
 },
 "606": {
  "601": 10,
  "603": 2
 },
 "607": {
  "605": 1
 },
 "608": {
  "606": 1
 },
 "609": {
  "601": 20,
  "603": 10,
  "605": 3,
  "606": 3,
  "607": 2,
  "608": 2
 },
 "610": {
  "602": 10,
  "604": 5
 },
 "611": {
  "602": 10,
  "604": 5
 },
 "612": {
  "610": 1
 },
 "613": {
  "611": 1
 },
 "614": {
  "602": 20,
  "604": 10,
  "610": 2,
  "611": 2,
  "612": 1,
  "613": 3
 },
 "615": {
  "614": 1,
  "609": 1
 },
 "221": {
  "21": 23,
  "109": 25,
  "110": 25,
  "111": 25,
  "114": 20,
  "118": 25,
  "120": 30,
  "121": 18,
  "199": 13
 },
 "222": {
  "21": 15,
  "109": 17,
  "110": 17,
  "111": 17,
  "114": 12,
  "118": 12,
  "120": 22,
  "199": 5
 },
 "223": {
  "21": 10,
  "111": 8,
  "114": 6,
  "118": 7,
  "120": 15,
  "199": 2
 },
 "224": {
  "21": 12,
  "109": 5,
  "110": 5,
  "111": 10,
  "114": 8,
  "118": 9,
  "120": 18,
  "199": 3
 },
 "412": {
  "21": 6,
  "109": 5,
  "120": 8
 },
 "413": {
  "21": 10,
  "109": 10,
  "110": 8,
  "122": 8
 },
 "414": {
  "21": 18,
  "109": 18,
  "110": 18,
  "111": 18,
  "199": 6
 },
 "415": {
  "21": 15,
  "110": 15,
  "111": 15,
  "114": 10
 },
 "504": {
  "44": 8,
  "21": 6,
  "117": 5,
  "118": 3,
  "109": 12,
  "111": 10
 },
 "505": {
  "44": 6,
  "21": 5,
  "111": 12,
  "109": 10,
  "121": 5
 },
 "616": {
  "106": 8,
  "602": 10
 },
 "617": {
  "605": 3,
  "606": 2,
  "601": 7
 },
 "618": {
  "610": 3,
  "602": 7,
  "604": 6
 },
 "619": {
  "605": 5,
  "603": 5,
  "602": 5
 },
 "227": {
  "21": 7,
  "115": 8,
  "619": 1
 },
 "225": {
  "21": 8,
  "110": 7,
  "117": 8,
  "619": 3
 },
 "226": {
  "21": 10,
  "110": 10,
  "114": 4,
  "619": 5
 },
 "228": {
  "117": 5,
  "109": 8
 },
 "229": {
  "124": 4,
  "117": 8
 },
 "230": {
  "110": 12,
  "121": 5
 },
 "231": {
  "108": 10,
  "114": 3,
  "111": 8
 },
 "232": {
  "134": 3,
  "121": 10
 },
 "233": {
  "114": 6,
  "108": 15
 },
 "234": {
  "611": 2,
  "21": 8
 },
 "235": {
  "612": 1
 },
 "236": {
  "613": 2
 },
 "237": {
  "615": 1,
  "199": 5
 },
 "416": {
  "124": 6
 },
 "417": {
  "121": 12
 },
 "418": {
  "110": 8,
  "44": 4
 },
 "419": {
  "111": 15
 },
 "420": {
  "199": 3,
  "124": 15
 },
 "421": {
  "608": 3
 },
 "422": {
  "609": 1
 },
 "134": {
  "113": 5,
  "108": 8
 },
 "135": {
  "113": 5,
  "108": 8
 },
 "7": {
  "21": 4
 },
 "17": {
  "21": 4
 },
 "25": {
  "22": 2
 },
 "26": {
  "23": 2
 },
 "620": {
  "610": 1,
  "106": 10
 }
}

REQUISITOS_BOT = {
 "universidad": {
  "fabrica_robot": 20,
  "laboratorio": 22,
  "nano_bot": 4,
  "tecnologia_computacion": 12,
  "red_investigacion_intergalactica": 3
 },
 "fusion": {
  "deuterio": 5,
  "tecnologia_energia": 3
 },
 "nano_bot": {
  "fabrica_robot": 10,
  "tecnologia_computacion": 10
 },
 "hangar": {
  "fabrica_robot": 2
 },
 "terraformer": {
  "nano_bot": 1,
  "tecnologia_energia": 12
 },
 "sensor_phalanx": {
  "base_lunar": 1
 },
 "salto_cuantico": {
  "base_lunar": 1,
  "tecnologia_hiperespacio": 7
 },
 "silo_misiles": {
  "hangar": 1
 },
 "tecnologia_espionaje": {
  "laboratorio": 3
 },
 "tecnologia_computacion": {
  "laboratorio": 1
 },
 "tecnologia_militar": {
  "laboratorio": 4
 },
 "tecnologia_defensa": {
  "tecnologia_energia": 3,
  "laboratorio": 6
 },
 "tecnologia_blindaje": {
  "laboratorio": 2
 },
 "tecnologia_energia": {
  "laboratorio": 1
 },
 "tecnologia_hiperespacio": {
  "tecnologia_energia": 5,
  "tecnologia_defensa": 5,
  "laboratorio": 7
 },
 "motor_combustion": {
  "tecnologia_energia": 1,
  "laboratorio": 1
 },
 "motor_impulso": {
  "tecnologia_energia": 1,
  "laboratorio": 2
 },
 "propulsor_hiperespacial": {
  "tecnologia_hiperespacio": 3,
  "laboratorio": 7
 },
 "tecnologia_laser": {
  "laboratorio": 1,
  "tecnologia_energia": 2
 },
 "tecnologia_ionica": {
  "laboratorio": 4,
  "tecnologia_laser": 5,
  "tecnologia_energia": 4
 },
 "tecnologia_plasma": {
  "laboratorio": 5,
  "tecnologia_energia": 8,
  "tecnologia_laser": 10,
  "tecnologia_ionica": 5
 },
 "red_investigacion_intergalactica": {
  "laboratorio": 10,
  "tecnologia_computacion": 8,
  "tecnologia_hiperespacio": 8
 },
 "tecnologia_expedicion": {
  "tecnologia_espionaje": 3,
  "motor_impulso": 3,
  "laboratorio": 3
 },
 "max_produccion_metal": {
  "laboratorio": 8,
  "tecnologia_energia": 5
 },
 "max_produccion_cristal": {
  "laboratorio": 8,
  "tecnologia_energia": 5
 },
 "max_produccion_deuterio": {
  "laboratorio": 8,
  "tecnologia_energia": 5
 },
 "tecnologia_graviton": {
  "laboratorio": 12
 },
 "nave_carga_pequena": {
  "hangar": 2,
  "motor_combustion": 2
 },
 "nave_carga_grande": {
  "hangar": 4,
  "motor_combustion": 6
 },
 "cazador_ligero": {
  "hangar": 1,
  "motor_combustion": 1
 },
 "cazador_pesado": {
  "hangar": 3,
  "tecnologia_blindaje": 2,
  "motor_impulso": 2
 },
 "crucero": {
  "hangar": 5,
  "motor_impulso": 4,
  "tecnologia_ionica": 2
 },
 "nave_batalla": {
  "hangar": 7,
  "propulsor_hiperespacial": 4
 },
 "colonizador": {
  "hangar": 4,
  "motor_impulso": 3
 },
 "reciclador": {
  "hangar": 4,
  "motor_combustion": 6,
  "tecnologia_defensa": 2
 },
 "sonda_espionaje": {
  "hangar": 3,
  "motor_combustion": 3,
  "tecnologia_espionaje": 2
 },
 "bombardero": {
  "motor_impulso": 6,
  "hangar": 8,
  "tecnologia_plasma": 5
 },
 "satelite_solar": {
  "hangar": 1
 },
 "destructor": {
  "hangar": 9,
  "propulsor_hiperespacial": 6,
  "tecnologia_hiperespacio": 5
 },
 "estrella_muerte": {
  "hangar": 12,
  "propulsor_hiperespacial": 7,
  "tecnologia_hiperespacio": 6,
  "tecnologia_graviton": 1
 },
 "acorazado": {
  "tecnologia_hiperespacio": 5,
  "tecnologia_laser": 12,
  "propulsor_hiperespacial": 5,
  "hangar": 8
 },
 "luna_negra": {
  "tecnologia_espionaje": 12,
  "hangar": 15,
  "tecnologia_militar": 14,
  "tecnologia_defensa": 14,
  "tecnologia_blindaje": 15,
  "tecnologia_hiperespacio": 10,
  "tecnologia_laser": 20,
  "tecnologia_graviton": 3
 },
 "transporte_espacial": {
  "tecnologia_blindaje": 10,
  "hangar": 14,
  "tecnologia_hiperespacio": 10,
  "tecnologia_defensa": 14,
  "motor_impulso": 15
 },
 "avatar": {
  "hangar": 18,
  "tecnologia_militar": 20,
  "tecnologia_defensa": 20,
  "tecnologia_blindaje": 20,
  "tecnologia_hiperespacio": 15,
  "propulsor_hiperespacial": 20,
  "tecnologia_laser": 25,
  "tecnologia_graviton": 8
 },
 "mega_reciclador": {
  "hangar": 15,
  "tecnologia_militar": 15,
  "tecnologia_defensa": 15,
  "tecnologia_blindaje": 15,
  "propulsor_hiperespacial": 8
 },
 "extractor_mo": {
  "hangar": 9,
  "tecnologia_hiperespacio": 5,
  "propulsor_hiperespacial": 6
 },
 "lanza_misiles": {
  "hangar": 1
 },
 "laser_ligero": {
  "tecnologia_energia": 1,
  "hangar": 2,
  "tecnologia_laser": 3
 },
 "laser_pesado": {
  "tecnologia_energia": 3,
  "hangar": 4,
  "tecnologia_laser": 6
 },
 "canion_gauss": {
  "hangar": 6,
  "tecnologia_energia": 6,
  "tecnologia_militar": 3,
  "tecnologia_defensa": 1
 },
 "canion_ionico": {
  "hangar": 4,
  "tecnologia_ionica": 4
 },
 "canion_plasma": {
  "hangar": 8,
  "tecnologia_plasma": 7
 },
 "escudo_pequeno": {
  "tecnologia_defensa": 2,
  "hangar": 1
 },
 "escudo_grande": {
  "tecnologia_defensa": 6,
  "hangar": 6
 },
 "proteccion_planetaria": {
  "protector": 1
 },
 "canion_graviton": {
  "tecnologia_graviton": 7,
  "hangar": 18,
  "tecnologia_militar": 20
 },
 "plataforma_orbital": {
  "tecnologia_graviton": 10,
  "tecnologia_defensa": 22,
  "tecnologia_plasma": 20,
  "tecnologia_computacion": 15,
  "tecnologia_blindaje": 25,
  "tecnologia_energia": 20,
  "defensor": 2,
  "hangar": 20
 },
 "misil_interceptor": {
  "silo_misiles": 2,
  "hangar": 1
 },
 "misil_interplanetario": {
  "silo_misiles": 4,
  "hangar": 1,
  "motor_impulso": 1
 },
 "ingeniero": {
  "geologo": 5
 },
 "tecnocrata": {
  "almirante": 5
 },
 "constructor": {
  "geologo": 10,
  "ingeniero": 2
 },
 "cientifico": {
  "geologo": 10,
  "ingeniero": 2
 },
 "almacenista": {
  "constructor": 1
 },
 "defensor": {
  "cientifico": 1
 },
 "protector": {
  "geologo": 20,
  "ingeniero": 10,
  "constructor": 3,
  "cientifico": 3,
  "almacenista": 2,
  "defensor": 2
 },
 "espia": {
  "almirante": 10,
  "tecnocrata": 5
 },
 "comandante": {
  "almirante": 10,
  "tecnocrata": 5
 },
 "destructor_oficial": {
  "espia": 1
 },
 "general_oficial": {
  "comandante": 1
 },
 "conquistador": {
  "almirante": 20,
  "tecnocrata": 10,
  "espia": 2,
  "comandante": 2,
  "destructor_oficial": 1,
  "general_oficial": 3
 },
 "emperador": {
  "conquistador": 1,
  "protector": 1
 },
 "titan_estelar": {
  "hangar": 23,
  "tecnologia_militar": 25,
  "tecnologia_defensa": 25,
  "tecnologia_blindaje": 25,
  "tecnologia_hiperespacio": 20,
  "propulsor_hiperespacial": 25,
  "tecnologia_laser": 30,
  "tecnologia_ionica": 18,
  "tecnologia_graviton": 13
 },
 "coloso_guerra": {
  "hangar": 15,
  "tecnologia_militar": 17,
  "tecnologia_defensa": 17,
  "tecnologia_blindaje": 17,
  "tecnologia_hiperespacio": 12,
  "propulsor_hiperespacial": 12,
  "tecnologia_laser": 22,
  "tecnologia_graviton": 5
 },
 "acorazado_elite": {
  "hangar": 10,
  "tecnologia_blindaje": 8,
  "tecnologia_hiperespacio": 6,
  "propulsor_hiperespacial": 7,
  "tecnologia_laser": 15,
  "tecnologia_graviton": 2
 },
 "fragata_pesada": {
  "hangar": 12,
  "tecnologia_militar": 5,
  "tecnologia_defensa": 5,
  "tecnologia_blindaje": 10,
  "tecnologia_hiperespacio": 8,
  "propulsor_hiperespacial": 9,
  "tecnologia_laser": 18,
  "tecnologia_graviton": 3
 },
 "torreta_riel": {
  "hangar": 6,
  "tecnologia_militar": 5,
  "tecnologia_laser": 8
 },
 "canion_antimateria": {
  "hangar": 10,
  "tecnologia_militar": 10,
  "tecnologia_defensa": 8,
  "tecnologia_plasma": 8
 },
 "bastion_estelar": {
  "hangar": 18,
  "tecnologia_militar": 18,
  "tecnologia_defensa": 18,
  "tecnologia_blindaje": 18,
  "tecnologia_graviton": 6
 },
 "escudo_deflector": {
  "hangar": 15,
  "tecnologia_defensa": 15,
  "tecnologia_blindaje": 15,
  "tecnologia_hiperespacio": 10
 },
 "misil_antimateria": {
  "silo_misiles": 8,
  "hangar": 6,
  "motor_impulso": 5,
  "propulsor_hiperespacial": 3,
  "tecnologia_militar": 12,
  "tecnologia_blindaje": 10
 },
 "interceptor_avanzado": {
  "silo_misiles": 6,
  "hangar": 5,
  "tecnologia_blindaje": 12,
  "tecnologia_militar": 10,
  "tecnologia_ionica": 5
 },
 "astronomo": {
  "tecnologia_espionaje": 8,
  "almirante": 10
 },
 "comerciante": {
  "constructor": 3,
  "cientifico": 2,
  "geologo": 7
 },
 "navegante": {
  "espia": 3,
  "almirante": 7,
  "tecnocrata": 6
 },
 "supervisor": {
  "constructor": 5,
  "ingeniero": 5,
  "almirante": 5
 },
 "super_carguero": {
  "hangar": 7,
  "motor_combustion": 8,
  "supervisor": 1
 },
 "corbeta_asalto": {
  "hangar": 8,
  "tecnologia_defensa": 7,
  "motor_impulso": 8,
  "supervisor": 3
 },
 "acorazado_asedio": {
  "hangar": 10,
  "tecnologia_defensa": 10,
  "tecnologia_hiperespacio": 4,
  "supervisor": 5
 },
 "cazador_furtivo": {
  "motor_impulso": 5,
  "tecnologia_militar": 8
 },
 "fragata_plasma": {
  "tecnologia_expedicion": 4,
  "motor_impulso": 8
 },
 "crucero_blindado": {
  "tecnologia_defensa": 12,
  "tecnologia_ionica": 5
 },
 "nodriza_ligera": {
  "tecnologia_computacion": 10,
  "tecnologia_hiperespacio": 3,
  "tecnologia_blindaje": 8
 },
 "acorazado_norio": {
  "procesado_norium": 3,
  "tecnologia_ionica": 10
 },
 "portaestaciones": {
  "tecnologia_hiperespacio": 6,
  "tecnologia_computacion": 15
 },
 "taladrador_norio": {
  "comandante": 2,
  "hangar": 8
 },
 "corbeta_destructor": {
  "destructor_oficial": 1
 },
 "fragata_general": {
  "general_oficial": 2
 },
 "dreadnought_emperador": {
  "emperador": 1,
  "tecnologia_graviton": 5
 },
 "plasma_pesado": {
  "tecnologia_expedicion": 6
 },
 "torre_iones_avanzada": {
  "tecnologia_ionica": 12
 },
 "red_antimisiles_orbital": {
  "tecnologia_defensa": 8,
  "silo_misiles": 4
 },
 "escudo_planetario": {
  "tecnologia_blindaje": 15
 },
 "canion_graviton_mejorado": {
  "tecnologia_graviton": 3,
  "tecnologia_expedicion": 15
 },
 "torre_defensor": {
  "defensor": 3
 },
 "bastion_bunker": {
  "protector": 1
 },
 "procesado_norium": {
  "tecnologia_energia": 5,
  "tecnologia_computacion": 8
 },
 "procesado_germanium": {
  "tecnologia_energia": 5,
  "tecnologia_computacion": 8
 },
 "mina_norio": {
  "hangar": 4
 },
 "mina_germanio": {
  "hangar": 4
 },
 "almacen_norio": {
  "almacen_metal": 2
 },
 "almacen_germanio": {
  "almacen_cristal": 2
 },
 "cartografo": {
  "espia": 1,
  "tecnologia_espionaje": 10
 }
}

__all__ = ['EDIFICIOS_WEB','INVESTIGACIONES_WEB','NAVES_WEB','DEFENSAS_WEB','OFICIALES_WEB','MAPEO_WEB_BOT','REQUISITOS_WEB','REQUISITOS_BOT']
