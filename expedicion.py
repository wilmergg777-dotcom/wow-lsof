# sistema_misiones/expedicion.py
"""
🛰️ Lógica de expediciones - Sistema de Misiones
🔒 FIX: PROBABILIDADES_EXPEDICION importada de .config con fallback (fuente única de verdad)
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: mision.supervivientes_atacante con try/except (evita AttributeError)
🔒 FIX: random.choices con try/except
🔒 FIX: validación de CONFIG_NAVES no vacío antes de random.choice
🔒 FIX: max(0, ...) en cálculos de supervivientes
🔒 FIX: validación de naves como dict numérico
🔒 FIX: flota del atacante actualizada tras bajas del ataque pirata
🔒 FIX: añadido __all__
"""

import logging
import random
from typing import Dict, Optional, Any
from datetime import datetime

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from .modelos import Mision

# 🔒 FIX: import con fallback
try:
    from flota import CONFIG_NAVES, obtener_flota, guardar_flota
    if not isinstance(CONFIG_NAVES, dict):
        CONFIG_NAVES = {}
except ImportError:
    CONFIG_NAVES = {}
    def obtener_flota(*args, **kwargs):
        return {}
    def guardar_flota(*args, **kwargs):
        return False

# ========== 📋 IMPORTAR MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ========== 📊 PROBABILIDADES (ÚNICA FUENTE: .config) ==========
# 🔒 FIX: importar de .config para evitar divergencia con los valores duplicados
try:
    from .config import PROBABILIDADES_EXPEDICION
except (ImportError, AttributeError):
    logger.warning("⚠️ [expedicion] PROBABILIDADES_EXPEDICION no encontrada en .config, usando fallback")
    PROBABILIDADES_EXPEDICION = {
        "explosion": 0.05,
        "ataque_pirata": 0.25,
        "perdidos": 0.30,
        "recursos": 0.25,
        "escombros": 0.10,
        "materia_oscura": 0.05,
    }


# ============================================================
# HELPERS INTERNOS
# ============================================================

def _validar_naves(naves) -> bool:
    """🔒 FIX: valida que naves sea dict con valores numéricos."""
    if not isinstance(naves, dict):
        return False
    for _, cantidad in naves.items():
        if not isinstance(cantidad, (int, float)):
            return False
    return True


def _set_atributo_mision(mision: Mision, nombre: str, valor: Any) -> bool:
    """🔒 FIX: asignación segura de atributos dinámicos en Mision."""
    try:
        setattr(mision, nombre, valor)
        return True
    except Exception as e:
        logger.debug(f"No se pudo asignar {nombre} a la misión: {e}")
        return False


def _elegir_evento() -> Optional[str]:
    """🔒 FIX: elige un evento con try/except y validación."""
    try:
        if not isinstance(PROBABILIDADES_EXPEDICION, dict) or not PROBABILIDADES_EXPEDICION:
            logger.warning("⚠️ [expedicion] PROBABILIDADES_EXPEDICION vacío, usando 'perdidos'")
            return "perdidos"
        eventos = list(PROBABILIDADES_EXPEDICION.keys())
        pesos = list(PROBABILIDADES_EXPEDICION.values())
        return random.choices(eventos, weights=pesos, k=1)[0]
    except Exception as e:
        logger.error(f"❌ [expedicion] Error eligiendo evento: {e}")
        return None


# ============================================================
# GENERAR RONDAS (COMBATE PIRATA)
# ============================================================

def _generar_rondas_expedicion(
    naves_atacante: Dict,
    naves_piratas: Dict,
    poder_atacante: int,
    poder_piratas: int,
) -> Dict:
    """
    Genera rondas para combate contra piratas (versión simplificada).
    """
    rondas = []
    bajas_atacante_total: Dict[str, int] = {}
    bajas_piratas_total: Dict[str, int] = {}

    atacante_actual = dict(naves_atacante)
    piratas_actual = dict(naves_piratas)

    num_rondas = 3
    for ronda in range(1, num_rondas + 1):
        progreso = ronda / num_rondas

        if poder_atacante > poder_piratas:
            perdidas_atacante_acum = 0.10 * progreso
            perdidas_piratas_acum = 0.60 * progreso
        else:
            perdidas_atacante_acum = 0.60 * progreso
            perdidas_piratas_acum = 0.10 * progreso

        variacion = random.uniform(0.85, 1.15)
        perdidas_atacante_acum = min(0.95, perdidas_atacante_acum * variacion)
        perdidas_piratas_acum = min(0.95, perdidas_piratas_acum * variacion)

        if ronda == 1:
            bajas_atacante_ronda = {
                nave: int(cant * perdidas_atacante_acum)
                for nave, cant in atacante_actual.items() if cant > 0
            }
            bajas_piratas_ronda = {
                nave: int(cant * perdidas_piratas_acum)
                for nave, cant in piratas_actual.items() if cant > 0
            }
        else:
            bajas_atacante_ronda = {
                nave: int(cant * max(0.0, perdidas_atacante_acum - (ronda - 1) / num_rondas * 0.5))
                for nave, cant in atacante_actual.items() if cant > 0
            }
            bajas_piratas_ronda = {
                nave: int(cant * max(0.0, perdidas_piratas_acum - (ronda - 1) / num_rondas * 0.5))
                for nave, cant in piratas_actual.items() if cant > 0
            }

        # Clamp: no superar disponible
        for nave, cant in list(bajas_atacante_ronda.items()):
            if cant > atacante_actual.get(nave, 0):
                bajas_atacante_ronda[nave] = atacante_actual.get(nave, 0)
        for nave, cant in list(bajas_piratas_ronda.items()):
            if cant > piratas_actual.get(nave, 0):
                bajas_piratas_ronda[nave] = piratas_actual.get(nave, 0)

        for nave, cant in bajas_atacante_ronda.items():
            bajas_atacante_total[nave] = bajas_atacante_total.get(nave, 0) + cant
        for nave, cant in bajas_piratas_ronda.items():
            bajas_piratas_total[nave] = bajas_piratas_total.get(nave, 0) + cant

        for nave, cant in bajas_atacante_ronda.items():
            atacante_actual[nave] = max(0, atacante_actual.get(nave, 0) - cant)
        for nave, cant in bajas_piratas_ronda.items():
            piratas_actual[nave] = max(0, piratas_actual.get(nave, 0) - cant)

        dano_atacante = int(poder_atacante * (0.3 + 0.2 * (ronda / num_rondas)))
        dano_piratas = int(poder_piratas * (0.3 + 0.2 * (ronda / num_rondas)))

        rondas.append({
            "ronda": ronda,
            "bajas_atacante": bajas_atacante_ronda,
            "bajas_defensor": bajas_piratas_ronda,
            "defensas_destruidas": {},
            "dano_atacante": dano_atacante,
            "dano_defensor": dano_piratas,
        })

    return {
        "rondas": rondas,
        "bajas_atacante": bajas_atacante_total,
        "bajas_defensor": bajas_piratas_total,
    }


# ============================================================
# RESULTADO BASE (ESTRUCTURA COMÚN)
# ============================================================

def _resultado_base(naves: Dict) -> Dict:
    """🔒 FIX: construye el dict base de resultado para cualquier evento."""
    return {
        "evento": "",
        "bajas_atacante": {},
        "bajas_defensor": {},
        "supervivientes_atacante": dict(naves) if isinstance(naves, dict) else {},
        "supervivientes_defensor": {},
        "defensas_destruidas": {},
        "botin": {},
        "botin_original": {},
        "botin_limitado_por_capacidad": False,
        "capacidad_carga_disponible": 0,
        "escombros_generados": {"metal": 0, "cristal": 0},
        "escombros_acumulados": {"metal": 0, "cristal": 0},
        "probabilidad_luna": 0,
        "luna_creada": False,
        "poder_atacante": 0,
        "poder_defensor": 0,
        "diferencia": 0,
        "bonus_victoria": 0,
        "puntos_batalla": 0,
        "rondas": [],
        "mensaje": "",
    }


# ============================================================
# PROCESAR EXPEDICIÓN
# ============================================================

def procesar_expedicion(mision: Mision, universo_id: int) -> Optional[Dict]:
    """
    Procesa el resultado de una expedición.
    Genera rondas para el ataque pirata si aplica.
    """
    logger.info(f"🛰️ Procesando expedición: {mision.id}")

    try:
        # 🔒 FIX: validar naves
        try:
            naves = mision.naves.to_dict()
        except Exception as e:
            logger.error(f"❌ [expedicion] No se pudo obtener naves: {e}")
            return {"evento": "error", "mensaje": "Error leyendo naves de la misión."}

        if not _validar_naves(naves):
            logger.error(f"❌ [expedicion] naves inválidas: {type(naves).__name__}")
            return {"evento": "error", "mensaje": "Datos de naves inválidos."}

        # 🔒 FIX: elegir evento con try/except
        evento = _elegir_evento()
        if evento is None:
            return {"evento": "error", "mensaje": "Error eligiendo evento aleatorio."}

        resultado = _resultado_base(naves)
        resultado["evento"] = evento

        # ============================================================
        # EVENTO: EXPLOSIÓN
        # ============================================================
        if evento == "explosion":
            resultado["bajas_atacante"] = dict(naves)
            resultado["supervivientes_atacante"] = {}
            resultado["mensaje"] = "💥 ¡EXPLOSIÓN DE MOTORES! Todas las naves fueron destruidas."
            resultado["poder_atacante"] = sum(naves.values())

        # ============================================================
        # EVENTO: ATAQUE PIRATA (con rondas)
        # ============================================================
        elif evento == "ataque_pirata":
            total_atacante = sum(naves.values())

            # Crear flota pirata proporcional
            naves_piratas: Dict[str, int] = {}
            for nave, cantidad in naves.items():
                if cantidad > 0:
                    factor_piratas = random.uniform(0.3, 0.7)
                    cantidad_piratas = max(1, int(cantidad * factor_piratas))
                    naves_piratas[nave] = cantidad_piratas

            total_piratas = sum(naves_piratas.values())

            # Poder simplificado
            poder_atacante = total_atacante * 10
            poder_piratas = total_piratas * 10

            # Generar rondas
            rondas_data = _generar_rondas_expedicion(
                naves, naves_piratas, poder_atacante, poder_piratas
            )
            rondas = rondas_data["rondas"]
            bajas_atacante = rondas_data["bajas_atacante"]
            bajas_piratas = rondas_data["bajas_defensor"]

            # 🔒 FIX: supervivientes con max(0, ...)
            supervivientes_atacante = {}
            for nave, cantidad in naves.items():
                perdidas = bajas_atacante.get(nave, 0)
                supervivientes_atacante[nave] = max(0, cantidad - perdidas)

            # Determinar resultado
            if total_atacante > total_piratas * 1.2:
                resultado_str = "victoria_aplastante"
                bonus_victoria = 1000
                mensaje_resultado = "🏆 ¡VICTORIA APLASTANTE CONTRA PIRATAS!"
            elif total_atacante > total_piratas * 0.8:
                resultado_str = "victoria"
                bonus_victoria = 500
                mensaje_resultado = "✅ ¡VICTORIA CONTRA PIRATAS!"
            elif total_atacante > total_piratas * 0.5:
                resultado_str = "empate"
                bonus_victoria = 0
                mensaje_resultado = "⚖️ EMPATE CON PIRATAS"
            else:
                resultado_str = "derrota"
                bonus_victoria = 0
                mensaje_resultado = "💀 DERROTA CONTRA PIRATAS"

            # Botín (solo si victoria)
            botin = {}
            if resultado_str.startswith("victoria"):
                botin = {
                    "metal": random.randint(1000, 10000),
                    "cristal": random.randint(1000, 10000),
                    "deuterio": random.randint(500, 5000),
                }
                factor = 0.5 if resultado_str == "victoria" else 0.7
                botin = {k: int(v * factor) for k, v in botin.items()}

            # Escombros generados
            escombros_generados = {"metal": 0, "cristal": 0}
            for nave, cantidad in bajas_atacante.items():
                if nave in CONFIG_NAVES and isinstance(CONFIG_NAVES[nave], dict):
                    costo_metal = CONFIG_NAVES[nave].get("costo", {}).get("metal", 0)
                    costo_cristal = CONFIG_NAVES[nave].get("costo", {}).get("cristal", 0)
                    escombros_generados["metal"] += int(cantidad * costo_metal * 0.3)
                    escombros_generados["cristal"] += int(cantidad * costo_cristal * 0.3)
            for nave, cantidad in bajas_piratas.items():
                if nave in CONFIG_NAVES and isinstance(CONFIG_NAVES[nave], dict):
                    costo_metal = CONFIG_NAVES[nave].get("costo", {}).get("metal", 0)
                    costo_cristal = CONFIG_NAVES[nave].get("costo", {}).get("cristal", 0)
                    escombros_generados["metal"] += int(cantidad * costo_metal * 0.3)
                    escombros_generados["cristal"] += int(cantidad * costo_cristal * 0.3)

            # Acumular escombros en la órbita
            escombros_acumulados = {"metal": 0, "cristal": 0}
            try:
                from .config import ESCOMBROS_FILE
                from database import load_json, save_json

                coords = mision.destino_coords.to_dict()
                key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
                escombros_data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
                if not isinstance(escombros_data, dict):
                    escombros_data = {}
                escombros_acumulados = escombros_data.get(key, {"metal": 0, "cristal": 0})
                if not isinstance(escombros_acumulados, dict):
                    escombros_acumulados = {"metal": 0, "cristal": 0}
                escombros_acumulados["metal"] += escombros_generados["metal"]
                escombros_acumulados["cristal"] += escombros_generados["cristal"]
                escombros_data[key] = escombros_acumulados
                save_json(ESCOMBROS_FILE, escombros_data, universo_id=universo_id)
            except Exception as e:
                logger.error(f"❌ [expedicion] Error guardando escombros: {e}", exc_info=True)

            # 🔒 FIX: actualizar flota atacante tras bajas (evita naves fantasma)
            if bajas_atacante:
                try:
                    flota_actual = obtener_flota(mision.atacante, universo_id)
                    if not isinstance(flota_actual, dict):
                        flota_actual = {}
                    for nave, cant in bajas_atacante.items():
                        flota_actual[nave] = max(0, flota_actual.get(nave, 0) - cant)
                    guardar_flota(mision.atacante, flota_actual, universo_id)
                except Exception as e:
                    logger.error(f"❌ [expedicion] Error actualizando flota: {e}", exc_info=True)

            # Guardar resultado (sin la key confusa "resultado")
            resultado.update({
                "resultado_combate": resultado_str,
                "rondas": rondas,
                "bajas_atacante": bajas_atacante,
                "bajas_defensor": bajas_piratas,
                "supervivientes_atacante": supervivientes_atacante,
                "supervivientes_defensor": {},
                "botin": botin,
                "botin_original": dict(botin),
                "escombros_generados": escombros_generados,
                "escombros_acumulados": escombros_acumulados,
                "poder_atacante": poder_atacante,
                "poder_defensor": poder_piratas,
                "diferencia": poder_atacante - poder_piratas,
                "bonus_victoria": bonus_victoria,
                "puntos_batalla": bonus_victoria + (sum(bajas_piratas.values()) * 2),
                "mensaje": mensaje_resultado,
            })

            # Guardar supervivientes para el regreso
            _set_atributo_mision(mision, "supervivientes_atacante", supervivientes_atacante)

            # Registrar bajas
            if bajas_atacante:
                try:
                    from .base_datos import registrar_baja
                    registrar_baja(mision.atacante, mision.id, bajas_atacante, universo_id)
                except Exception as e:
                    logger.error(f"❌ [expedicion] Error registrando bajas: {e}", exc_info=True)

            # Aplicar botín
            if botin:
                try:
                    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
                    recursos = obtener_recursos_usuario(mision.atacante, universo_id)
                    if not isinstance(recursos, dict):
                        recursos = {}
                    for recurso, cantidad in botin.items():
                        recursos[recurso] = recursos.get(recurso, 0) + cantidad
                    guardar_recursos_usuario(mision.atacante, recursos, universo_id)
                except Exception as e:
                    logger.error(f"❌ [expedicion] Error aplicando botín: {e}", exc_info=True)

            logger.info(f"🛸 Ataque pirata: {resultado_str}")
            return resultado

        # ============================================================
        # EVENTO: PERDIDOS (sin incidentes)
        # ============================================================
        elif evento == "perdidos":
            resultado["supervivientes_atacante"] = dict(naves)
            resultado["mensaje"] = "🧭 Misión completada sin incidentes."

        # ============================================================
        # EVENTO: RECURSOS
        # ============================================================
        elif evento == "recursos":
            metal = random.randint(1000, 5000)
            cristal = random.randint(1000, 5000)
            deuterio = random.randint(500, 2500)
            resultado["botin"] = {
                "metal": metal,
                "cristal": cristal,
                "deuterio": deuterio,
            }
            resultado["mensaje"] = (
                f"💎 ¡RECURSOS ENCONTRADOS! +{metal} Metal, "
                f"+{cristal} Cristal, +{deuterio} Deuterio."
            )

        # ============================================================
        # EVENTO: ESCOMBROS (naves abandonadas)
        # ============================================================
        elif evento == "escombros":
            naves_recuperadas: Dict[str, int] = {}
            num_naves = random.randint(10, 30)

            # 🔒 FIX: validar CONFIG_NAVES no vacío
            if not CONFIG_NAVES or not isinstance(CONFIG_NAVES, dict):
                logger.warning("⚠️ [expedicion] CONFIG_NAVES vacío, saltando evento escombros")
                resultado["mensaje"] = "⚙️ No se encontraron naves abandonadas (config no disponible)."
            else:
                lista_naves = list(CONFIG_NAVES.keys())
                if not lista_naves:
                    resultado["mensaje"] = "⚙️ No se encontraron naves abandonadas."
                else:
                    for _ in range(num_naves):
                        nave = random.choice(lista_naves)
                        naves_recuperadas[nave] = naves_recuperadas.get(nave, 0) + 1

                    # Agregar naves recuperadas a la flota del jugador
                    try:
                        flota = obtener_flota(mision.atacante, universo_id)
                        if not isinstance(flota, dict):
                            flota = {}
                        for nave, cantidad in naves_recuperadas.items():
                            flota[nave] = flota.get(nave, 0) + cantidad
                        guardar_flota(mision.atacante, flota, universo_id)
                    except Exception as e:
                        logger.error(f"❌ [expedicion] Error guardando naves recuperadas: {e}", exc_info=True)

                    resultado["naves_recuperadas"] = naves_recuperadas
                    resultado["supervivientes_atacante"] = dict(naves)
                    resultado["mensaje"] = f"⚙️ ¡NAVES ABANDONADAS! Recuperaste {num_naves} naves."

        # ============================================================
        # EVENTO: MATERIA OSCURA
        # ============================================================
        elif evento == "materia_oscura":
            mo = random.randint(50, 250)
            resultado["botin"] = {"materia_oscura": mo}
            resultado["mensaje"] = f"🌑 ¡MATERIA OSCURA! Encontraste {mo} unidades."

        # ============================================================
        # EVENTO DESCONOCIDO
        # ============================================================
        else:
            logger.warning(f"⚠️ [expedicion] Evento no manejado: {evento}")
            resultado["mensaje"] = f"❓ Evento desconocido: {evento}"

        # ============================================================
        # APLICAR RESULTADOS GENERALES
        # ============================================================
        _aplicar_resultado_expedicion(mision, resultado, universo_id)

        # ============================================================
        # ACTUALIZAR PROGRESO DE MISIONES DIARIAS
        # ============================================================
        if MISIONES_DIARIAS_DISPONIBLE:
            try:
                actualizar_progreso_por_accion(
                    mision.atacante, "expediciones_enviadas", 1, universo_id
                )
                logger.info(f"📋 Mision diaria: +1 expedición enviada para usuario {mision.atacante}")
            except Exception as e:
                logger.error(f"❌ Error actualizando progreso de misiones: {e}")

        logger.info(f"✅ Expedición completada: {evento}")
        return resultado

    except Exception as e:
        logger.error(f"❌ Error procesando expedición {mision.id}: {e}", exc_info=True)
        return {
            "evento": "error",
            "mensaje": f"Error procesando expedición: {str(e)}",
        }


# ============================================================
# APLICAR RESULTADO (RECURSOS + FLOTAS)
# ============================================================

def _aplicar_resultado_expedicion(mision: Mision, resultado: Dict, universo_id: int):
    """
    Aplica el resultado de la expedición a recursos y flotas.
    🔒 FIX: maneja el caso de "resultado" siendo cualquier tipo de dict.
    """
    try:
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario

        # Aplicar recursos (botín) si existe
        botin = resultado.get("botin", {})
        if isinstance(botin, dict) and botin:
            try:
                recursos = obtener_recursos_usuario(mision.atacante, universo_id)
                if not isinstance(recursos, dict):
                    recursos = {}
                for recurso, cantidad in botin.items():
                    if recurso != "materia_oscura":  # MO se maneja aparte
                        try:
                            cantidad_int = int(cantidad)
                        except (ValueError, TypeError):
                            continue
                        recursos[recurso] = recursos.get(recurso, 0) + cantidad_int
                guardar_recursos_usuario(mision.atacante, recursos, universo_id)
            except Exception as e:
                logger.error(f"❌ [expedicion] Error aplicando botín general: {e}", exc_info=True)

        # Si hay bajas del atacante (por si acaso no se aplicaron antes)
        if resultado.get("bajas_atacante") and not resultado.get("bajas_atacante_aplicadas", False):
            try:
                from .base_datos import registrar_baja
                registrar_baja(mision.atacante, mision.id, resultado["bajas_atacante"], universo_id)
                resultado["bajas_atacante_aplicadas"] = True
            except Exception as e:
                logger.error(f"❌ [expedicion] Error registrando bajas generales: {e}", exc_info=True)

        # Guardar supervivientes para el regreso
        if resultado.get("supervivientes_atacante"):
            _set_atributo_mision(mision, "supervivientes_atacante", resultado["supervivientes_atacante"])

    except Exception as e:
        logger.error(f"❌ Error aplicando resultado de expedición: {e}", exc_info=True)


# ================= EXPORTAR =================

__all__ = [
    'procesar_expedicion',
    'PROBABILIDADES_EXPEDICION',
]
