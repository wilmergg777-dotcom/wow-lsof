#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
paridad.py — v7.33 · PARIDAD WEB → BOT DE MENSAJERÍA
═══════════════════════════════════════════════════════════════════════
Aplica los DATOS REALES de la web XNova (datos_web.py, generados desde el
respaldo del universo 1) sobre las configuraciones del bot:

  · EDIFICIOS  → edificios.CONSTRUCCIONES      (12 existentes → 21 con la web)
  · INVESTIG.  → investigaciones.INVESTIGACIONES (19 → 21)
  · NAVES      → flota.CONFIG_NAVES             (23 → 36)
  · DEFENSAS   → defensa.CONFIG_DEFENSAS        (20 → 26)
  · OFICIALES  → oficiales.OFICIALES_CONFIG     (6 → 20)

Para cada elemento: nombre ES canónico, costos reales del web, factor real,
estadísticas reales (ataque/escudo/capacidad/velocidad/consumo) y el ÁRBOL
DE REQUISITOS EXACTO (REQUISITOS_BOT). Los elementos que el bot no tenía
se AÑADEN nuevos; los extra del bot (ifrit, segador, xwing…) se CONSERVAN.

También cablea:
  · Almacenes nuevos → más capacidad (obtener_capacidad_almacen).
  · Minas de Norio/Germanio → producen norio/germanio (recursos offline).
  · verificar_paridad() → informe para tests.

Idempotente y a prueba de fallos: si un módulo no está disponible, se
registra en el informe y el bot arranca igual.
"""
import logging

logger = logging.getLogger(__name__)

try:
    import datos_web
except Exception as e:                                     # pragma: no cover
    datos_web = None
    logger.error(f"❌ datos_web.py no disponible: {e}")

_MODULOS = {}


def _cargar(nombre: str):
    """Import perezoso y cacheado de los módulos del juego."""
    if nombre in _MODULOS:
        return _MODULOS[nombre]
    try:
        import importlib
        mod = importlib.import_module(nombre)
        _MODULOS[nombre] = mod
        return mod
    except Exception as e:
        logger.warning(f"⚠️ paridad: no se pudo importar {nombre}: {e}")
        _MODULOS[nombre] = None
        return None


# ═══════════════════════════════════════════════════════════════════
# PLANTILLAS para elementos NUEVOS
# ═══════════════════════════════════════════════════════════════════
ICONO_EDIFICIO = {
    "universidad": "🎓", "mina_norio": "🟣", "mina_germanio": "🟡",
    "almacen_metal": "📦", "almacen_cristal": "🧊", "almacen_deuterio": "🛢️",
    "almacen_norio": "🫙", "almacen_germanio": "🏺", "deposito_alianza": "🤝",
}
DESCRIPCION_EDIFICIO = {
    "universidad": "Reduce el tiempo de investigacion por nivel (paridad web).",
    "mina_norio": "Extrae NORIO, el metal raro de los cinturones profundos.",
    "mina_germanio": "Extrae GERMANIO, cristal raro de alta tecnologia.",
    "almacen_metal": "Aumenta el almacen maximo de METAL.",
    "almacen_cristal": "Aumenta el almacen maximo de CRISTAL.",
    "almacen_deuterio": "Aumenta el almacen maximo de DEUTERIO.",
    "almacen_norio": "Aumenta el almacen maximo de NORIO.",
    "almacen_germanio": "Aumenta el almacen maximo de GERMANIO.",
    "deposito_alianza": "Deposito compartido para ayudar a la alianza.",
}

# qué recurso produce / almacena cada edificio nuevo
RECURSO_EDIFICIO = {
    "mina_norio": "norio", "mina_germanio": "germanio",
    "almacen_metal": "metal", "almacen_cristal": "cristal",
    "almacen_deuterio": "deuterio", "almacen_norio": "norio",
    "almacen_germanio": "germanio",
}


def _estructura_desde_costos(costos: dict) -> int:
    """Casco estimado como en OGame: suma de costos / 10."""
    return int((costos.get("metal", 0) + costos.get("cristal", 0) + costos.get("deuterio", 0)) / 10) or 100


def _costos_web(ent: dict) -> dict:
    c = ent["costos"]
    return {k: c.get(k, 0) for k in ("metal", "cristal", "deuterio")}


# ═══════════════════════════════════════════════════════════════════
# EDIFICIOS
# ═══════════════════════════════════════════════════════════════════
def paridad_edificios(informe: dict) -> None:
    ed = _cargar("edificios")
    if ed is None or datos_web is None:
        informe["edificios"] = "SALTADO (módulo no disponible)"
        return
    cons = ed.CONSTRUCCIONES
    # clave bot → id web (para actualizar existentes con datos reales)
    id_por_clave = {v: int(k) for k, v in datos_web.MAPEO_WEB_BOT.items() if v}
    actualizados, anadidos = [], []

    for clave, datos in cons.items():
        eid = id_por_clave.get(clave)
        if eid is None or eid not in datos_web.EDIFICIOS_WEB:
            continue
        web = datos_web.EDIFICIOS_WEB[eid]
        datos["nombre"] = web["nombre"]
        datos["costo_base"] = _costos_web(web)
        datos["factor_costo"] = web["factor"] or datos.get("factor_costo", 1.2)
        try:
            ml = int(web.get("maxLevel") or 0) if "maxLevel" in web else web.get("max_nivel", 100)
        except Exception:
            ml = datos.get("max_nivel", 100)
        if ml and ml <= 255:
            datos["max_nivel"] = int(ml)
        reqs = datos_web.REQUISITOS_BOT.get(clave, {})
        datos["requisitos"] = {k: v for k, v in reqs.items() if k in cons}
        actualizados.append(clave)

    # el web tiene maxLevel dentro de la entrada; normalizar si llegó
    for eid, web in datos_web.EDIFICIOS_WEB.items():
        clave = web["clave_bot"]
        if not clave or clave in cons:
            continue
        # base lunar / phalanx / salto viven en luna.py → no duplicar
        if clave in ("base_lunar", "sensor_phalanx", "salto_cuantico"):
            continue
        max_nivel = 100
        raw_max = web.get("maxLevel")
        if raw_max is not None:
            try:
                max_nivel = max(1, min(255, int(raw_max)))
            except Exception:
                pass
        nuevo = {
            "nombre": web["nombre"],
            "tipo": "mina" if clave.startswith("mina_") else "edificio",
            "icono": ICONO_EDIFICIO.get(clave, "🏗️"),
            "descripcion": DESCRIPCION_EDIFICIO.get(clave, "Edificio del árbol tecnológico de la web."),
            "costo_base": _costos_web(web),
            "produccion_base": 40 if clave.startswith("mina_") else 0,
            "consumo_energia": 10 if clave.startswith("mina_") else 0,
            "campos": 1,
            "max_nivel": max_nivel,
            "tiempo_base": 240,
            "factor_costo": web["factor"] or 1.5,
            "factor_tiempo": 1.15,
            "factor_produccion": 1.25,
            "requisitos": {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in cons or k in [c for c in datos_web.EDIFICIOS_WEB and []]},
        }
        # los requisitos pueden referirse a edificios que se añaden AHORA mismo
        nuevo["requisitos"] = {k: v for k, v in nuevo["requisitos"].items() if k in cons or k in claves_nuevas_edificios()}
        cons[clave] = nuevo
        anadidos.append(clave)

    informe["edificios"] = f"{len(actualizados)} actualizados + {len(anadidos)} añadidos ({', '.join(sorted(anadidos))})"


def claves_nuevas_edificios():
    if datos_web is None:
        return []
    excluir = {"base_lunar", "sensor_phalanx", "salto_cuantico"}
    ya_en_bot = {"metal", "cristal", "deuterio", "energia", "fusion", "laboratorio",
                 "hangar", "terraformer", "nano_bot", "red_investigaciones",
                 "silo_misiles", "fabrica_robot"}
    return [web["clave_bot"] for web in datos_web.EDIFICIOS_WEB.values()
            if web["clave_bot"] and web["clave_bot"] not in excluir and web["clave_bot"] not in ya_en_bot]


# ═══════════════════════════════════════════════════════════════════
# INVESTIGACIONES
# ═══════════════════════════════════════════════════════════════════
def paridad_investigaciones(informe: dict) -> None:
    inv = _cargar("investigaciones")
    if inv is None or datos_web is None:
        informe["investigaciones"] = "SALTADO"
        return
    conf = inv.INVESTIGACIONES
    id_por_clave = {v: int(k) for k, v in datos_web.MAPEO_WEB_BOT.items() if v}
    actualizados, anadidos = [], []
    for clave, datos in conf.items():
        eid = id_por_clave.get(clave)
        if eid is None or eid not in datos_web.INVESTIGACIONES_WEB:
            continue
        web = datos_web.INVESTIGACIONES_WEB[eid]
        datos["nombre"] = web["nombre"]
        datos["costo_base"] = _costos_web(web)
        datos["factor_costo"] = web["factor"] or datos.get("factor_costo", 1.6)
        datos["requisitos"] = {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf}
        actualizados.append(clave)
    for eid, web in datos_web.INVESTIGACIONES_WEB.items():
        clave = web["clave_bot"]
        if not clave or clave in conf:
            continue
        conf[clave] = {
            "nombre": web["nombre"],
            "icono": "🧪" if "procesado" in clave else "🔬",
            "descripcion": DESCRIPCION_EDIFICIO.get(clave, f"{'Procesa' if 'procesado' in clave else 'Investiga'} según el árbol de la web."),
            "costo_base": _costos_web(web),
            "factor_costo": web["factor"] or 1.6,
            "tiempo_base": 300,
            "requisitos": {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf},
        }
        anadidos.append(clave)
    informe["investigaciones"] = f"{len(actualizados)} actualizados + {len(anadidos)} añadidos ({', '.join(sorted(anadidos))})"


# ═══════════════════════════════════════════════════════════════════
# NAVES
# ═══════════════════════════════════════════════════════════════════
ICONO_NAVE = {
    "colonizador": "🛰️", "luna_negra": "🌑", "titan_estelar": "🌟",
    "coloso_guerra": "🗿", "acorazado_elite": "🛡️", "fragata_pesada": "🚢",
    "corbeta_asalto": "⚡", "acorazado_asedio": "🔨", "super_carguero": "🚚",
    "cazador_furtivo": "👁️", "fragata_plasma": "🔥", "crucero_blindado": "🧱",
    "nodriza_ligera": "🐣", "acorazado_norio": "🟣", "portaestaciones": "⚓",
    "taladrador_norio": "⛏️", "corbeta_destructor": "🗡️", "fragata_general": "🎖️",
    "dreadnought_emperador": "👑",
}
NAVES_CIVILES = {"colonizador", "super_carguero", "nodriza_ligera", "portaestaciones",
                 "taladrador_norio", "fragata_general", "corbeta_destructor"}


def paridad_naves(informe: dict) -> None:
    fl = _cargar("flota")
    if fl is None or datos_web is None:
        informe["naves"] = "SALTADO"
        return
    conf = fl.CONFIG_NAVES
    id_por_clave = {v: int(k) for k, v in datos_web.MAPEO_WEB_BOT.items() if v}
    actualizados, anadidos = [], []
    for clave, datos in conf.items():
        eid = id_por_clave.get(clave)
        if eid is None or eid not in datos_web.NAVES_WEB:
            continue
        web = datos_web.NAVES_WEB[eid]
        st = web["estadisticas"]
        datos["nombre"] = web["nombre"]
        datos["costo"] = _costos_web(web)
        if st.get("ataque"):
            datos["ataque"] = st["ataque"]
        if st.get("escudo"):
            datos["escudo"] = st["escudo"]
        if st.get("capacidad"):
            datos["capacidad"] = st["capacidad"]
        if st.get("velocidad"):
            datos["velocidad"] = st["velocidad"]
        if st.get("consumo"):
            datos["consumo"] = st["consumo"]
        datos["requisitos"] = {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf}
        actualizados.append(clave)
    for eid, web in datos_web.NAVES_WEB.items():
        clave = web["clave_bot"]
        if not clave or clave in conf:
            continue
        st = web["estadisticas"]
        costo = _costos_web(web)
        conf[clave] = {
            "nombre": web["nombre"],
            "tipo": "civil" if clave in NAVES_CIVILES else "combate",
            "icono": ICONO_NAVE.get(clave, "🚀"),
            "descripcion": f"{web['nombre']} — nave del árbol real de la web.",
            "costo": costo,
            "ataque": st.get("ataque") or 50,
            "escudo": st.get("escudo") or 20,
            "estructura": _estructura_desde_costos(costo),
            "capacidad": st.get("capacidad") or 5000,
            "velocidad": st.get("velocidad") or 5000,
            "consumo": st.get("consumo") or 20,
            "tiempo_base": 480,
            "requisitos": {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf},
        }
        anadidos.append(clave)
    informe["naves"] = f"{len(actualizados)} actualizadas + {len(anadidos)} añadidas ({', '.join(sorted(anadidos))})"


# ═══════════════════════════════════════════════════════════════════
# DEFENSAS (incluye misiles)
# ═══════════════════════════════════════════════════════════════════
ICONO_DEF = {
    "proteccion_planetaria": "🌍", "canion_graviton": "🌀", "plataforma_orbital": "🛰️",
    "torreta_riel": "🎯", "canion_antimateria": "☢️", "bastion_estelar": "🏰",
    "escudo_deflector": "🛡️", "plasma_pesado": "🔥", "torre_iones_avanzada": "⚡",
    "red_antimisiles_orbital": "🕸️", "escudo_planetario": "🌐",
    "canion_graviton_mejorado": "🌌", "torre_defensor": "🗼", "bastion_bunker": "🧱",
    "misil_antimateria": "☢️", "interceptor_avanzado": "🚀",
}


def paridad_defensas(informe: dict) -> None:
    de = _cargar("defensa")
    if de is None or datos_web is None:
        informe["defensas"] = "SALTADO"
        return
    conf = de.CONFIG_DEFENSAS
    id_por_clave = {v: int(k) for k, v in datos_web.MAPEO_WEB_BOT.items() if v}
    actualizados, anadidos = [], []
    for clave, datos in conf.items():
        eid = id_por_clave.get(clave)
        if eid is None or eid not in datos_web.DEFENSAS_WEB:
            continue
        web = datos_web.DEFENSAS_WEB[eid]
        st = web["estadisticas"]
        datos["nombre"] = web["nombre"]
        datos["costo"] = _costos_web(web)
        if st.get("ataque"):
            datos["ataque"] = st["ataque"]
        if st.get("escudo"):
            datos["escudo"] = st["escudo"]
        datos["requisitos"] = {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf}
        actualizados.append(clave)
    for eid, web in datos_web.DEFENSAS_WEB.items():
        clave = web["clave_bot"]
        if not clave or clave in conf:
            continue
        st = web["estadisticas"]
        costo = _costos_web(web)
        conf[clave] = {
            "nombre": web["nombre"],
            "icono": ICONO_DEF.get(clave, "🛡️"),
            "descripcion": f"{web['nombre']} — defensa del árbol real de la web.",
            "costo": costo,
            "ataque": st.get("ataque") or 100,
            "escudo": st.get("escudo") or 50,
            "estructura": _estructura_desde_costos(costo),
            "tiempo_base": 300,
            "requisitos": {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf},
        }
        anadidos.append(clave)
    informe["defensas"] = f"{len(actualizados)} actualizadas + {len(anadidos)} añadidas ({', '.join(sorted(anadidos))})"


# ═══════════════════════════════════════════════════════════════════
# OFICIALES
# ═══════════════════════════════════════════════════════════════════
ICONO_OFI = {
    "constructor": "🧰", "cientifico": "🧬", "almacenista": "🗂️", "defensor": "🛡️",
    "espia": "🕵️", "destructor_oficial": "💀", "general_oficial": "🎖️",
    "conquistador": "⚔️", "emperador": "👑", "astronomo": "🔭",
    "comerciante": "💰", "navegante": "🧭", "supervisor": "📋", "cartografo": "🗺️",
}
BENEFICIO_OFI = {
    "constructor": {"base": {"construccion": -10}, "progresion": {"cada": 1, "bonus": "-2% tiempo de construccion"}},
    "cientifico": {"base": {"investigacion": -10}, "progresion": {"cada": 1, "bonus": "-2% tiempo de investigacion"}},
    "almacenista": {"base": {"capacidad_almacen": 5}, "progresion": {"cada": 1, "bonus": "+2% capacidad de almacen"}},
    "defensor": {"base": {"defensa": -20}, "progresion": {"cada": 1, "bonus": "-5% perdidas de defensa"}},
    "espia": {"base": {"espionaje": 3}, "progresion": {"cada": 1, "bonus": "+1 nivel de espionaje"}},
    "destructor_oficial": {"base": {"ataque": 10}, "progresion": {"cada": 1, "bonus": "+2% ataque"}},
    "general_oficial": {"base": {"ataque": 5, "flota": 5}, "progresion": {"cada": 1, "bonus": "+1% ataque y velocidad de flota"}},
    "conquistador": {"base": {"ataque": 15, "conquista": 1}, "progresion": {"cada": 1, "bonus": "+3% ataque"}},
    "emperador": {"base": {"todo": 10}, "progresion": {"cada": 1, "bonus": "+2% en todo"}},
    "astronomo": {"base": {"expedicion": 10}, "progresion": {"cada": 1, "bonus": "+2% hallazgos en expedicion"}},
    "comerciante": {"base": {"mercado": -10}, "progresion": {"cada": 1, "bonus": "-2% comision de mercado"}},
    "navegante": {"base": {"velocidad": 5}, "progresion": {"cada": 1, "bonus": "+2% velocidad de flota"}},
    "supervisor": {"base": {"colas": 1}, "progresion": {"cada": 5, "bonus": "+1 slot en colas"}},
    "cartografo": {"base": {"galaxia": 1}, "progresion": {"cada": 1, "bonus": "+1 vision de galaxia"}},
}


def paridad_oficiales(informe: dict) -> None:
    of = _cargar("oficiales")
    if of is None or datos_web is None:
        informe["oficiales"] = "SALTADO"
        return
    conf = of.OFICIALES_CONFIG
    id_por_clave = {v: int(k) for k, v in datos_web.MAPEO_WEB_BOT.items() if v}
    actualizados, anadidos = [], []
    for clave, datos in conf.items():
        eid = id_por_clave.get(clave)
        if eid is None or eid not in datos_web.OFICIALES_WEB:
            continue
        web = datos_web.OFICIALES_WEB[eid]
        costo_dm = web["costos"].get("materia_oscura") or datos.get("costo_base", 1000)
        datos["nombre"] = f"{datos.get('icono', '👑')} {web['nombre']}"
        datos["costo_base"] = costo_dm
        datos["requisitos"] = {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf}
        actualizados.append(clave)
    for eid, web in datos_web.OFICIALES_WEB.items():
        clave = web["clave_bot"]
        if not clave or clave in conf:
            continue
        costo_dm = web["costos"].get("materia_oscura") or 1000
        ben = BENEFICIO_OFI.get(clave, {"base": {}, "progresion": {"cada": 5, "bonus": "+1% bonus"}})
        conf[clave] = {
            "nombre": f"{ICONO_OFI.get(clave, '🎖️')} {web['nombre']}",
            "descripcion": f"{web['nombre']} — oficial del sistema real de la web (se paga con Materia Oscura).",
            "nivel_maximo": 50,
            "base": ben["base"],
            "progresion": ben["progresion"],
            "costo_base": costo_dm,
            "costo_por_nivel": max(250, int(costo_dm * 0.5)),
            "icono": ICONO_OFI.get(clave, "🎖️"),
            "color": "#FF7A18",
            "orden": 100 + int(web.get("id", 0)),
            "requisitos": {k: v for k, v in datos_web.REQUISITOS_BOT.get(clave, {}).items() if k in conf},
        }
        anadidos.append(clave)
    # segunda pasada: requisitos que apuntan a oficiales añadidos AHORA
    for clave, datos in conf.items():
        reqs = datos_web.REQUISITOS_BOT.get(clave, {})
        datos["requisitos"] = {k: v for k, v in reqs.items() if k in conf}
    informe["oficiales"] = f"{len(actualizados)} actualizados + {len(anadidos)} añadidos ({', '.join(sorted(anadidos))})"


# ═══════════════════════════════════════════════════════════════════
# CABLES: almacenamiento y producción de norio/germanio
# ═══════════════════════════════════════════════════════════════════
_cap_envuelta = False
_prod_envuelta = False


def _cablear_almacenamiento(informe: dict) -> None:
    """Los almacenes nuevos aumentan la capacidad real por recurso."""
    global _cap_envuelta
    if _cap_envuelta:
        return
    rec = _cargar("recursos")
    if rec is None or not hasattr(rec, "obtener_capacidad_almacen"):
        informe["almacenamiento"] = "SALTADO"
        return
    original = rec.obtener_capacidad_almacen

    def con_almacenes(user_id: int, *args, **kwargs):
        caps = original(user_id, *args, **kwargs)
        try:
            if isinstance(caps, dict):
                import edificios as _ed
                niveles = _ed.obtener_niveles_edificios(user_id) if hasattr(_ed, "obtener_niveles_edificios") else {}
                if not niveles:
                    return caps
                bonus_pct = {  # % por nivel de almacén (paridad web simplificada)
                    "metal": niveles.get("almacen_metal", 0) * 10,
                    "cristal": niveles.get("almacen_cristal", 0) * 10,
                    "deuterio": niveles.get("almacen_deuterio", 0) * 10,
                    "norio": niveles.get("almacen_norio", 0) * 10,
                    "germanio": niveles.get("almacen_germanio", 0) * 10,
                }
                for res, pct in bonus_pct.items():
                    if pct and res in caps and isinstance(caps[res], (int, float)):
                        caps[res] = int(caps[res] * (1 + pct / 100))
        except Exception as e:
            logger.debug(f"cablear_almacenamiento: {e}")
        return caps

    rec.obtener_capacidad_almacen = con_almacenes
    _cap_envuelta = True
    informe["almacenamiento"] = "OK (almacenes +10%/nivel sobre la capacidad)"


def _cablear_produccion_especiales(informe: dict) -> None:
    """Las minas de Norio/Germanio producen norio/germanio en la producción offline."""
    global _prod_envuelta
    if _prod_envuelta:
        return
    rp = _cargar("recursos_produccion")
    if rp is None or not hasattr(rp, "actualizar_recursos_offline_universo"):
        informe["produccion_norio"] = "SALTADO"
        return
    original = rp.actualizar_recursos_offline_universo

    def con_especiales(universo_id: int, desde):
        resultado = original(universo_id, desde)
        try:
            if not isinstance(resultado, tuple) or len(resultado) < 2:
                return resultado
            usuarios, minutos = resultado[0], resultado[1]
            if isinstance(usuarios, dict) and minutos:
                for uid, datos in usuarios.items():
                    if not isinstance(datos, dict):
                        continue
                    minas = datos.get("minas", {}) if isinstance(datos.get("minas", {}), dict) else {}
                    lv_n = int(minas.get("mina_norio", 0) or 0)
                    lv_g = int(minas.get("mina_germanio", 0) or 0)
                    recs = datos.get("recursos", {})
                    if isinstance(recs, dict):
                        if lv_n:
                            recs["norio"] = recs.get("norio", 0) + int(lv_n * 2 * minutos)
                        if lv_g:
                            recs["germanio"] = recs.get("germanio", 0) + int(lv_g * 2 * minutos)
        except Exception as e:
            logger.debug(f"cablear_produccion_especiales: {e}")
        return resultado

    rp.actualizar_recursos_offline_universo = con_especiales
    _prod_envuelta = True
    informe["produccion_norio"] = "OK (mina_norio/mina_germanio → norio/germanio por minuto)"


# ═══════════════════════════════════════════════════════════════════
# ENTRADA PRINCIPAL
# ═══════════════════════════════════════════════════════════════════
_aplicada = False


# ═══════════════════════════════════════════════════════════════════
# PASE FINAL GLOBAL: el árbol de requisitos CRUZA categorías (una nave
# pide hangar=edificio y propulsor=investigación), así que se aplica
# DESPUÉS de crear/actualizar las 5 categorías.
# ═══════════════════════════════════════════════════════════════════
def _configs_juego() -> dict:
    pares = [
        ("edificios", "CONSTRUCCIONES"),
        ("investigaciones", "INVESTIGACIONES"),
        ("flota", "CONFIG_NAVES"),
        ("defensa", "CONFIG_DEFENSAS"),
        ("oficiales", "OFICIALES_CONFIG"),
    ]
    out = {}
    for mod, attr in pares:
        m = _cargar(mod)
        if m is not None and hasattr(m, attr):
            out[mod] = getattr(m, attr)
    return out


def pase_final_requisitos(informe: dict) -> None:
    """Aplica el árbol EXACTO de la web a todos los elementos mapeados."""
    if datos_web is None:
        return
    configs = _configs_juego()
    claves_validas = set()
    for conf in configs.values():
        claves_validas.update(conf.keys())
    corregidos = 0
    for cat, conf in configs.items():
        for clave, datos in conf.items():
            if not isinstance(datos, dict):
                continue
            arbol = datos_web.REQUISITOS_BOT.get(clave)
            if arbol is None:
                continue                    # extra del bot: conserva los suyos
            nuevo = {k: v for k, v in arbol.items() if k in claves_validas}
            if datos.get("requisitos") != nuevo:
                datos["requisitos"] = nuevo
                corregidos += 1
    informe["requisitos_globales"] = f"OK ({corregidos} entradas con el árbol exacto de la web)"


def aplicar_paridad(forzar: bool = False) -> dict:
    """Aplica TODA la paridad web→bot. Idempotente. Devuelve el informe."""
    global _aplicada
    if _aplicada and not forzar:
        return {"estado": "ya aplicada"}
    informe = {}
    paridad_edificios(informe)
    paridad_investigaciones(informe)
    paridad_naves(informe)
    paridad_defensas(informe)
    paridad_oficiales(informe)
    pase_final_requisitos(informe)
    _cablear_almacenamiento(informe)
    _cablear_produccion_especiales(informe)
    _aplicada = True
    for k, v in informe.items():
        logger.info(f"🌐 paridad {k}: {v}")
    return informe


def verificar_paridad() -> dict:
    """Informe de cobertura para los tests: qué falta por paridad."""
    res = {"falta": [], "reqs_dangling": []}
    if datos_web is None:
        res["falta"].append("datos_web")
        return res
    pares = {
        "edificios": ("edificios", "CONSTRUCCIONES", datos_web.EDIFICIOS_WEB),
        "investigaciones": ("investigaciones", "INVESTIGACIONES", datos_web.INVESTIGACIONES_WEB),
        "naves": ("flota", "CONFIG_NAVES", datos_web.NAVES_WEB),
        "defensas": ("defensa", "CONFIG_DEFENSAS", datos_web.DEFENSAS_WEB),
        "oficiales": ("oficiales", "OFICIALES_CONFIG", datos_web.OFICIALES_WEB),
    }
    configs = {}
    for cat, (mod, attr, _web) in pares.items():
        m = _cargar(mod)
        if m is None:
            res["falta"].append(f"{cat} (módulo)")
            continue
        configs[cat] = getattr(m, attr)
        for eid, web in _web.items():
            clave = web["clave_bot"]
            if clave and clave not in configs[cat] and clave not in ("base_lunar", "sensor_phalanx", "salto_cuantico"):
                res["falta"].append(f"{cat}:{clave}")
    # requisitos colgantes: una clave que NO existe en NINGUNA categoría
    # (los requisitos cruzan categorías: naves piden edificios, etc.)
    claves_totales = set()
    for conf in configs.values():
        claves_totales.update(conf.keys())
    for cat, conf in configs.items():
        for clave, datos in conf.items():
            if not isinstance(datos, dict):
                continue
            for reqk in (datos.get("requisitos") or {}):
                if reqk not in claves_totales:
                    res["reqs_dangling"].append(f"{cat}:{clave}→{reqk}")
    return res


__all__ = ["aplicar_paridad", "verificar_paridad"]
