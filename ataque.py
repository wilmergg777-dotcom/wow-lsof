"""
⚔️ Lógica de ataques - Sistema de Misiones
🔒 FIX: firma correcta de obtener_luna_por_coordenadas (galaxia, sistema, orbita, universo_id)
🔒 FIX: firma correcta de intentar_crear_luna_por_escombros
🔒 FIX: cálculo de probabilidad de luna: (total/100000) * 0.01
🔒 FIX: eliminada calcular_bonificaciones_totales duplicada (importar de oficiales)
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: except: → except Exception
🔒 FIX: eliminados imports duplicados
🔒 FIX: mision.supervivientes_atacante con hasattr/fallback
🔒 FIX: protegido acceso a poder_defensor_base con .get("ataque", 0)
🔒 FIX: defensa contra supervivientes negativos
"""

import logging
import random
from typing import Dict, Optional
from datetime import datetime

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from .modelos import Mision
from .calculos import calcular_poder_flota, calcular_consumo_deuterio
from .config import PESOS_NAVES_GUERRA
from flota import CONFIG_NAVES, obtener_flota, guardar_flota as _guardar_flota_flota
from defensa import CONFIG_DEFENSAS, obtener_defensas, guardar_defensas

# ===== IMPORTAR BONIFICACIONES DE OFICIALES (ÚNICA FUENTE) =====
try:
    from oficiales import (
        obtener_oficiales_usuario,
        calcular_bonificaciones_totales as _calcular_bonificaciones_oficiales,
    )
    OFICIALES_DISPONIBLE = True
except ImportError:
    OFICIALES_DISPONIBLE = False

    def obtener_oficiales_usuario(*args, **kwargs):
        return {}

    def _calcular_bonificaciones_oficiales(*args, **kwargs):
        return {}


# ===== 📋 IMPORTAR MISIONES DIARIAS =====
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False

    def actualizar_progreso_por_accion(*args, **kwargs):
        pass


# ================= CONSTANTES =================
PROB_BASE_LUNA = 0.01   # 1% por cada 100k escombros (debe coincidir con luna.py)
MAX_PROB_LUNA = 0.20    # Tope 20%


# ============================================================
# 🔒 FUNCIÓN WRAPPER DE BONIFICACIONES (retrocompatibilidad)
# ============================================================
def calcular_bonificaciones_totales(jugador_id, universo_id=None):
    """
    🔒 FIX: wrapper que delega a oficiales.calcular_bonificaciones_totales.
    Se mantiene la firma para compatibilidad con código existente.

    Retorna un dict con las bonificaciones del jugador.
    """
    try:
        if OFICIALES_DISPONIBLE:
            resultado = _calcular_bonificaciones_oficiales(jugador_id, universo_id)
            # Normalizar nombres de claves (por si oficiales.py usa otros)
            if isinstance(resultado, dict):
                return {
                    "ataque_naves": resultado.get("ataque_naves", resultado.get("ataque", 0)),
                    "dano_armas": resultado.get("dano_armas", 0),
                    "defensa_planetaria": resultado.get("defensa_planetaria", resultado.get("defensa", 0)),
                    "botin_guerra": resultado.get("botin_guerra", resultado.get("botin", 0)),
                    "escudo": resultado.get("escudo", 0),
                    "velocidad": resultado.get("velocidad", 0),
                    "capacidad": resultado.get("capacidad", 0),
                }
    except Exception as e:
        logger.error(f"❌ Error calculando bonificaciones para {jugador_id}: {e}")

    # Fallback: intentar directamente con obtener_oficiales_usuario
    bonificaciones = {
        "ataque_naves": 0,
        "dano_armas": 0,
        "defensa_planetaria": 0,
        "botin_guerra": 0,
        "escudo": 0,
        "velocidad": 0,
        "capacidad": 0,
    }
    try:
        oficiales = obtener_oficiales_usuario(jugador_id, universo_id) or {}
        if oficiales.get("general_nivel3", False):
            bonificaciones["ataque_naves"] = 50
        elif oficiales.get("general_nivel2", False):
            bonificaciones["ataque_naves"] = 35
        elif oficiales.get("general", False):
            bonificaciones["ataque_naves"] = 20

        if oficiales.get("destructor_nivel3", False):
            bonificaciones["dano_armas"] = 40
        elif oficiales.get("destructor_nivel2", False):
            bonificaciones["dano_armas"] = 25
        elif oficiales.get("destructor", False):
            bonificaciones["dano_armas"] = 15

        if oficiales.get("defensor_nivel3", False):
            bonificaciones["defensa_planetaria"] = 50
        elif oficiales.get("defensor_nivel2", False):
            bonificaciones["defensa_planetaria"] = 35
        elif oficiales.get("defensor", False):
            bonificaciones["defensa_planetaria"] = 20

        if oficiales.get("conquistador_nivel3", False):
            bonificaciones["botin_guerra"] = 50
        elif oficiales.get("conquistador_nivel2", False):
            bonificaciones["botin_guerra"] = 35
        elif oficiales.get("conquistador", False):
            bonificaciones["botin_guerra"] = 20

        if oficiales.get("almirante_nivel2", False):
            bonificaciones["velocidad"] = 20
        elif oficiales.get("almirante", False):
            bonificaciones["velocidad"] = 10
    except Exception as e:
        logger.error(f"❌ Error calculando bonificaciones (fallback): {e}")

    return bonificaciones


def _obtener_bonificacion_ingeniero(user_id: int, universo_id: int) -> float:
    """Obtiene la bonificación del Ingeniero (reduce pérdidas)."""
    try:
        oficiales = obtener_oficiales_usuario(user_id, universo_id) or {}
        nivel = 0
        if oficiales.get("ingeniero", False):
            nivel = 1
        if oficiales.get("ingeniero_nivel2", False):
            nivel = 2
        if oficiales.get("ingeniero_nivel3", False):
            nivel = 3
        if oficiales.get("ingeniero_nivel4", False):
            nivel = 4
        # Nivel 0: 1.0, Nivel 1: 0.90, Nivel 2: 0.80, Nivel 3: 0.70, Nivel 4: 0.60
        # (Antes: max(0.50, 1.0 - nivel*0.10) — daba 0.90 para nivel 1, ok)
        factor = max(0.50, 1.0 - (nivel * 0.10))
        return factor
    except Exception as e:
        # 🔒 FIX: except: → except Exception
        logger.debug(f"_obtener_bonificacion_ingeniero falló para {user_id}: {e}")
        return 1.0


# ============================================================
# 🆕 CALCULAR CAPACIDAD DE CARGA
# ============================================================
def _calcular_capacidad_total(naves: dict, universo_id: int) -> int:
    """
    Calcula la capacidad de carga total de una flota.
    Solo considera naves que tienen capacidad > 0.
    """
    capacidad_total = 0
    for nave, cantidad in naves.items():
        if cantidad > 0 and nave in CONFIG_NAVES:
            capacidad = CONFIG_NAVES[nave].get("capacidad", 0)
            capacidad_total += capacidad * cantidad
    return capacidad_total


# ============================================================
# GENERAR RONDAS
# ============================================================
def _generar_rondas(
    naves_atacante: Dict,
    naves_defensor: Dict,
    defensas_defensor: Dict,
    poder_atacante: int,
    poder_defensor: int,
    num_rondas: int = 3,
) -> Dict:
    """
    Genera rondas de combate distribuyendo las pérdidas de forma progresiva.
    Retorna un dict con 'rondas' (lista) y 'defensas_destruidas' (totales).
    """
    rondas = []
    defensas_destruidas_total = {}

    atacante_actual = naves_atacante.copy()
    defensor_actual = naves_defensor.copy()
    defensas_actual = defensas_defensor.copy()

    total_atacante = sum(atacante_actual.values())
    total_defensor = sum(defensor_actual.values()) + sum(defensas_actual.values())

    if total_atacante == 0 and total_defensor == 0:
        return {"rondas": [], "defensas_destruidas": {}}

    for ronda in range(1, num_rondas + 1):
        progreso = ronda / num_rondas

        if poder_atacante > poder_defensor:
            perdidas_atacante_acum = 0.10 * progreso
            perdidas_defensor_acum = 0.60 * progreso
        else:
            perdidas_atacante_acum = 0.60 * progreso
            perdidas_defensor_acum = 0.10 * progreso

        variacion = random.uniform(0.85, 1.15)
        perdidas_atacante_acum *= variacion
        perdidas_defensor_acum *= variacion

        perdidas_atacante_acum = min(0.95, perdidas_atacante_acum)
        perdidas_defensor_acum = min(0.95, perdidas_defensor_acum)

        if ronda == 1:
            bajas_atacante_ronda = {
                nave: int(cant * perdidas_atacante_acum)
                for nave, cant in atacante_actual.items() if cant > 0
            }
            bajas_defensor_ronda = {
                nave: int(cant * perdidas_defensor_acum)
                for nave, cant in defensor_actual.items() if cant > 0
            }
        else:
            bajas_atacante_ronda = {
                nave: int(cant * (perdidas_atacante_acum - (ronda - 1) / num_rondas * 0.5))
                for nave, cant in atacante_actual.items() if cant > 0
            }
            bajas_defensor_ronda = {
                nave: int(cant * (perdidas_defensor_acum - (ronda - 1) / num_rondas * 0.5))
                for nave, cant in defensor_actual.items() if cant > 0
            }

        # Clamp: no superar cantidad disponible
        for nave, cant in list(bajas_atacante_ronda.items()):
            if cant > atacante_actual.get(nave, 0):
                bajas_atacante_ronda[nave] = atacante_actual.get(nave, 0)
        for nave, cant in list(bajas_defensor_ronda.items()):
            if cant > defensor_actual.get(nave, 0):
                bajas_defensor_ronda[nave] = defensor_actual.get(nave, 0)

        # Defensas destruidas
        defensas_destruidas_ronda = {}
        if poder_atacante > poder_defensor * 0.6:
            for def_name, cantidad in list(defensas_actual.items()):
                if cantidad > 0:
                    destruidas = int(cantidad * (perdidas_defensor_acum * 0.5))
                    if destruidas > 0:
                        destruidas = min(destruidas, cantidad)
                        defensas_destruidas_ronda[def_name] = destruidas
                        defensas_actual[def_name] -= destruidas
                        if defensas_actual[def_name] <= 0:
                            del defensas_actual[def_name]

        for nave, cant in bajas_atacante_ronda.items():
            atacante_actual[nave] = max(0, atacante_actual.get(nave, 0) - cant)
        for nave, cant in bajas_defensor_ronda.items():
            defensor_actual[nave] = max(0, defensor_actual.get(nave, 0) - cant)

        dano_atacante = int(poder_atacante * (0.3 + 0.2 * (ronda / num_rondas)))
        dano_defensor = int(poder_defensor * (0.3 + 0.2 * (ronda / num_rondas)))

        rondas.append({
            "ronda": ronda,
            "bajas_atacante": bajas_atacante_ronda,
            "bajas_defensor": bajas_defensor_ronda,
            "defensas_destruidas": defensas_destruidas_ronda,
            "dano_atacante": dano_atacante,
            "dano_defensor": dano_defensor,
        })

        for def_name, cant in defensas_destruidas_ronda.items():
            defensas_destruidas_total[def_name] = defensas_destruidas_total.get(def_name, 0) + cant

    return {
        "rondas": rondas,
        "defensas_destruidas": defensas_destruidas_total,
    }


# ============================================================
# PROCESAR ATAQUE
# ============================================================
def procesar_ataque(mision: Mision, universo_id: int, es_misil: bool = False) -> Optional[Dict]:
    """
    Procesa el resultado de un ataque con todas las bonificaciones.
    🔒 FIX: firmas correctas de funciones de luna + probabilidad correcta.
    """
    logger.info(f"⚔️ Procesando ataque: {mision.id} (misil={es_misil})")

    try:
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        from .base_datos import registrar_baja
        from .config import (
            FLOTA_DESPLEGADA_FILE,
            FLOTA_ESTACIONADA_FILE,
            ESCOMBROS_FILE,
        )
        from database import load_json, save_json

        atacante_id = mision.atacante
        defensor_id = mision.defensor

        # ============================================================
        # 1. RECOPILACIÓN DE FUERZAS
        # ============================================================
        flota_defensor = obtener_flota(defensor_id, universo_id)
        defensas_defensor = obtener_defensas(defensor_id, universo_id)

        flota_desplegada_data = load_json(FLOTA_DESPLEGADA_FILE, {}, universo_id=universo_id)
        key = f"{mision.destino_coords.galaxia}:{mision.destino_coords.sistema}:{mision.destino_coords.orbita}"
        flota_desplegada = flota_desplegada_data.get(key, {})

        flota_estacionada_data = load_json(FLOTA_ESTACIONADA_FILE, {}, universo_id=universo_id)
        flota_estacionada = flota_estacionada_data.get(key, {})

        naves_defensor = flota_defensor.copy()
        for usuario_id, info in flota_desplegada.items():
            for nave, cantidad in info.get("naves", {}).items():
                naves_defensor[nave] = naves_defensor.get(nave, 0) + cantidad
        for usuario_id, info in flota_estacionada.items():
            for nave, cantidad in info.get("naves", {}).items():
                naves_defensor[nave] = naves_defensor.get(nave, 0) + cantidad

        # ============================================================
        # 2. CÁLCULO DE PODER BASE
        # ============================================================
        naves_atacante = mision.naves.to_dict()
        poder_atacante_base = calcular_poder_flota(naves_atacante)

        poder_defensas = 0
        for def_name, cantidad in defensas_defensor.items():
            if cantidad > 0 and def_name in CONFIG_DEFENSAS:
                poder_defensas += CONFIG_DEFENSAS[def_name].get("ataque", 0) * cantidad

        poder_defensor_base = calcular_poder_flota(naves_defensor)
        # 🔒 FIX: defensa contra estructura de retorno
        poder_defensor_ataque = (
            poder_defensor_base.get("ataque", 0)
            if isinstance(poder_defensor_base, dict)
            else 0
        )
        poder_total_defensor_base = poder_defensor_ataque + poder_defensas

        # ============================================================
        # 3. BONIFICACIONES DE OFICIALES
        # ============================================================
        bonos_atacante = calcular_bonificaciones_totales(atacante_id, universo_id)
        bonos_defensor = calcular_bonificaciones_totales(defensor_id, universo_id)

        bonus_ataque_naves = bonos_atacante.get("ataque_naves", 0)
        bonus_dano_armas = bonos_atacante.get("dano_armas", 0)
        bonus_defensa_planetaria = bonos_defensor.get("defensa_planetaria", 0)
        bonus_botin_guerra = bonos_atacante.get("botin_guerra", 0)

        bonus_ingeniero_atacante = _obtener_bonificacion_ingeniero(atacante_id, universo_id)
        bonus_ingeniero_defensor = _obtener_bonificacion_ingeniero(defensor_id, universo_id)

        # ============================================================
        # 4. FACTORES DE RAZA
        # ============================================================
        factor_ataque_atacante = 1.0
        factor_defensa_defensor = 1.0

        try:
            from razas_facciones import obtener_factor_ataque, obtener_factor_defensa
            factor_ataque_atacante = obtener_factor_ataque(atacante_id, universo_id)
            factor_defensa_defensor = obtener_factor_defensa(defensor_id, universo_id)
        except Exception as e:
            # 🔒 FIX: except: → except Exception
            logger.debug(f"factores de raza no disponibles: {e}")

        # ============================================================
        # 5. CÁLCULO DE PODER FINAL
        # ============================================================
        factor_oficiales_ataque = 1 + (bonus_ataque_naves / 100) + (bonus_dano_armas / 100)
        poder_atacante_ataque = (
            poder_atacante_base.get("ataque", 0)
            if isinstance(poder_atacante_base, dict)
            else 0
        )
        poder_atacante = int(poder_atacante_ataque * factor_ataque_atacante * factor_oficiales_ataque)

        factor_oficiales_defensa = 1 + (bonus_defensa_planetaria / 100)
        poder_defensor = int(poder_total_defensor_base * factor_defensa_defensor * factor_oficiales_defensa)

        diferencia = poder_atacante - poder_defensor

        # ============================================================
        # 6. DETERMINAR RESULTADO Y BAJAS
        # ============================================================
        if poder_defensor == 0:
            bajas_atacante = 0.0
            bajas_defensor = 0.0
            botin_factor = 0.50
            resultado = "victoria_aplastante"
            bonus_victoria = 1000
        else:
            if diferencia > 500:
                bajas_atacante = 0.20
                bajas_defensor = 0.80
                botin_factor = 0.50
                resultado = "victoria_aplastante"
                bonus_victoria = 1000
            elif diferencia > 0:
                bajas_atacante = 0.30
                bajas_defensor = 0.60
                botin_factor = 0.30
                resultado = "victoria"
                bonus_victoria = 500
            elif diferencia < -500:
                bajas_atacante = 0.80
                bajas_defensor = 0.20
                botin_factor = 0
                resultado = "derrota_aplastante"
                bonus_victoria = 0
            elif diferencia < 0:
                bajas_atacante = 0.60
                bajas_defensor = 0.30
                botin_factor = 0
                resultado = "derrota"
                bonus_victoria = 0
            else:
                bajas_atacante = 0.50
                bajas_defensor = 0.50
                botin_factor = 0
                resultado = "empate"
                bonus_victoria = 0

            variacion = random.uniform(0.85, 1.15)
            bajas_atacante = min(0.95, bajas_atacante * variacion)
            bajas_defensor = min(0.95, bajas_defensor * variacion)

            bajas_atacante = max(0.10, bajas_atacante * bonus_ingeniero_atacante)
            bajas_defensor = max(0.10, bajas_defensor * bonus_ingeniero_defensor)

        # ============================================================
        # 7. CALCULAR BAJAS ESPECÍFICAS
        # ============================================================
        bajas_atacante_dict = {}
        supervivientes_atacante = {}
        for nave, cantidad in naves_atacante.items():
            if cantidad > 0:
                perdidas = int(cantidad * bajas_atacante)
                if perdidas < 1 and cantidad > 0 and random.random() < bajas_atacante:
                    perdidas = 1
                perdidas = min(perdidas, cantidad)
                bajas_atacante_dict[nave] = perdidas
                supervivientes_atacante[nave] = max(0, cantidad - perdidas)

        bajas_defensor_dict = {}
        supervivientes_defensor = {}
        for nave, cantidad in naves_defensor.items():
            if cantidad > 0:
                perdidas = int(cantidad * bajas_defensor)
                if perdidas < 1 and cantidad > 0 and random.random() < bajas_defensor:
                    perdidas = 1
                perdidas = min(perdidas, cantidad)
                bajas_defensor_dict[nave] = perdidas
                supervivientes_defensor[nave] = max(0, cantidad - perdidas)

        # ============================================================
        # 8. GENERAR RONDAS
        # ============================================================
        rondas_data = _generar_rondas(
            naves_atacante,
            naves_defensor,
            defensas_defensor,
            poder_atacante,
            poder_defensor,
            num_rondas=3,
        )
        rondas = rondas_data["rondas"]
        defensas_destruidas = rondas_data["defensas_destruidas"]

        # ============================================================
        # 9. BOTÍN DE GUERRA
        # ============================================================
        botin = {}
        botin_original = {}
        botin_limitado_por_capacidad = False

        if botin_factor > 0 and resultado.startswith("victoria"):
            recursos_defensor = obtener_recursos_usuario(defensor_id, universo_id)
            FACTOR_SAQUEO = 0.70

            botin_base = {
                "metal": int(recursos_defensor.get("metal", 0) * FACTOR_SAQUEO),
                "cristal": int(recursos_defensor.get("cristal", 0) * FACTOR_SAQUEO),
                "deuterio": int(recursos_defensor.get("deuterio", 0) * FACTOR_SAQUEO),
            }

            botin_calculado = {
                k: int(v * (1 + bonus_botin_guerra / 100)) for k, v in botin_base.items()
            }

            capacidad_total = _calcular_capacidad_total(naves_atacante, universo_id)

            if capacidad_total > 0:
                total_botin = sum(botin_calculado.values())
                if total_botin > capacidad_total:
                    botin_limitado_por_capacidad = True
                    factor = capacidad_total / total_botin
                    botin = {
                        "metal": int(botin_calculado.get("metal", 0) * factor),
                        "cristal": int(botin_calculado.get("cristal", 0) * factor),
                        "deuterio": int(botin_calculado.get("deuterio", 0) * factor),
                    }
                    diff = capacidad_total - sum(botin.values())
                    if diff > 0:
                        botin["metal"] += diff
                    botin_original = botin_calculado.copy()
                else:
                    botin = botin_calculado
                    botin_original = botin_calculado.copy()
            else:
                botin = {"metal": 0, "cristal": 0, "deuterio": 0}
                botin_limitado_por_capacidad = True
                botin_original = botin_calculado.copy()

        # ============================================================
        # 10. ESCOMBROS GENERADOS
        # ============================================================
        escombros_generados = {"metal": 0, "cristal": 0}
        for nave, cantidad in bajas_atacante_dict.items():
            if nave in CONFIG_NAVES:
                costo_metal = CONFIG_NAVES[nave].get("costo", {}).get("metal", 0)
                costo_cristal = CONFIG_NAVES[nave].get("costo", {}).get("cristal", 0)
                escombros_generados["metal"] += int(cantidad * costo_metal * 0.3)
                escombros_generados["cristal"] += int(cantidad * costo_cristal * 0.3)

        for nave, cantidad in bajas_defensor_dict.items():
            if nave in CONFIG_NAVES:
                costo_metal = CONFIG_NAVES[nave].get("costo", {}).get("metal", 0)
                costo_cristal = CONFIG_NAVES[nave].get("costo", {}).get("cristal", 0)
                escombros_generados["metal"] += int(cantidad * costo_metal * 0.3)
                escombros_generados["cristal"] += int(cantidad * costo_cristal * 0.3)

        # ============================================================
        # 11. ACUMULAR ESCOMBROS Y LUNA
        # ============================================================
        escombros_data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
        escombros_acumulados = escombros_data.get(key, {"metal": 0, "cristal": 0})
        escombros_acumulados["metal"] += escombros_generados["metal"]
        escombros_acumulados["cristal"] += escombros_generados["cristal"]

        total_escombros = escombros_acumulados.get("metal", 0) + escombros_acumulados.get("cristal", 0)

        # 🔒 FIX: cálculo correcto de probabilidad de luna
        # 1% por cada 100.000 de escombros, con tope del 20%
        probabilidad_luna = min(MAX_PROB_LUNA, (total_escombros / 100000) * PROB_BASE_LUNA)

        luna_creada = False

        try:
            from luna import obtener_luna_por_coordenadas, intentar_crear_luna_por_escombros

            if total_escombros > 0:
                coords_dict = mision.destino_coords.to_dict()
                galaxia = coords_dict.get("galaxia", 1)
                sistema = coords_dict.get("sistema", 1)
                orbita = coords_dict.get("orbita", 1)

                # 🔒 FIX: firma correcta — (galaxia, sistema, orbita, universo_id)
                luna_existente = obtener_luna_por_coordenadas(
                    galaxia, sistema, orbita, universo_id
                )

                if not luna_existente:
                    # 🔒 FIX: firma correcta
                    # intentar_crear_luna_por_escombros(user_id, galaxia, sistema, orbita, escombros_dict, universo_id)
                    escombros_dict = {
                        "metal": escombros_acumulados.get("metal", 0),
                        "cristal": escombros_acumulados.get("cristal", 0),
                    }
                    # La función interna ya hace su propio random, así que no lo llamamos
                    # solo si la probabilidad calculada es suficiente... pero mejor dejar
                    # que ella decida con su propia probabilidad interna.
                    resultado_luna = intentar_crear_luna_por_escombros(
                        defensor_id,
                        galaxia,
                        sistema,
                        orbita,
                        escombros_dict,
                        universo_id,
                    )
                    # 🔒 FIX: resultado es la luna (dict) o None
                    if resultado_luna:
                        luna_creada = True
                        escombros_acumulados = {"metal": 0, "cristal": 0}
        except Exception as e:
            # 🔒 FIX: except: → except Exception
            logger.debug(f"Módulo luna no disponible o error: {e}")

        guardar_escombros_orbita(mision.destino_coords.to_dict(), escombros_acumulados, universo_id)

        # ============================================================
        # 12. APLICAR BAJAS Y RECURSOS
        # ============================================================
        if bajas_atacante_dict:
            flota_atacante = obtener_flota(atacante_id, universo_id)
            for nave, cantidad in bajas_atacante_dict.items():
                flota_atacante[nave] = max(0, flota_atacante.get(nave, 0) - cantidad)
            _guardar_flota_flota(atacante_id, flota_atacante, universo_id)

            registrar_baja(atacante_id, mision.id, bajas_atacante_dict, universo_id)
            logger.info(f"💀 Bajas atacante: {sum(bajas_atacante_dict.values())} naves")

        if bajas_defensor_dict:
            flota_defensor_actual = obtener_flota(defensor_id, universo_id)
            for nave, cantidad in bajas_defensor_dict.items():
                flota_defensor_actual[nave] = max(0, flota_defensor_actual.get(nave, 0) - cantidad)
            _guardar_flota_flota(defensor_id, flota_defensor_actual, universo_id)

            registrar_baja(defensor_id, mision.id, bajas_defensor_dict, universo_id)
            logger.info(f"💀 Bajas defensor: {sum(bajas_defensor_dict.values())} naves")

        if defensas_destruidas:
            defensas_actual = obtener_defensas(defensor_id, universo_id)
            for def_name, cantidad in defensas_destruidas.items():
                defensas_actual[def_name] = max(0, defensas_actual.get(def_name, 0) - cantidad)
            guardar_defensas(defensor_id, defensas_actual, universo_id)
            logger.info(f"🛡️ Defensas destruidas: {sum(defensas_destruidas.values())}")

        if botin and resultado.startswith("victoria"):
            recursos_atacante = obtener_recursos_usuario(atacante_id, universo_id)
            recursos_defensor = obtener_recursos_usuario(defensor_id, universo_id)

            for recurso, cantidad in botin.items():
                if cantidad > 0:
                    recursos_defensor[recurso] = max(0, recursos_defensor.get(recurso, 0) - cantidad)
                    recursos_atacante[recurso] = recursos_atacante.get(recurso, 0) + cantidad

            guardar_recursos_usuario(atacante_id, recursos_atacante, universo_id)
            guardar_recursos_usuario(defensor_id, recursos_defensor, universo_id)
            logger.info(f"💰 Botín aplicado: {sum(botin.values())} recursos")

        # ============================================================
        # 13. RESULTADO FINAL
        # ============================================================
        resultado_completo = {
            "resultado": resultado,
            "rondas": rondas,
            "bajas_atacante": bajas_atacante_dict,
            "bajas_defensor": bajas_defensor_dict,
            "defensas_destruidas": defensas_destruidas,
            "supervivientes_atacante": supervivientes_atacante,
            "supervivientes_defensor": supervivientes_defensor,
            "botin": botin,
            "botin_original": botin_original,
            "botin_limitado_por_capacidad": botin_limitado_por_capacidad,
            "capacidad_carga_disponible": _calcular_capacidad_total(naves_atacante, universo_id),
            "escombros_generados": escombros_generados,
            "escombros_acumulados": escombros_acumulados,
            "probabilidad_luna": probabilidad_luna,
            "luna_creada": luna_creada,
            "poder_atacante": poder_atacante,
            "poder_defensor": poder_defensor,
            "diferencia": diferencia,
            "bonus_victoria": bonus_victoria,
            "puntos_batalla": _calcular_puntos_batalla(
                sum(bajas_defensor_dict.values()) + sum(defensas_destruidas.values()),
                sum(botin.values()),
                bonus_victoria,
            ),
        }

        # 🔒 FIX: asignar supervivientes con hasattr/fallback (evita AttributeError si Mision no lo define)
        try:
            mision.supervivientes_atacante = supervivientes_atacante
        except Exception as e:
            logger.debug(f"No se pudo asignar mision.supervivientes_atacante: {e}")

        # ============================================================
        # ACTUALIZAR PROGRESO DE MISIONES DIARIAS
        # ============================================================
        if MISIONES_DIARIAS_DISPONIBLE:
            try:
                clave = "misiles_ataques_realizados" if es_misil else "ataques_naves_realizados"
                actualizar_progreso_por_accion(atacante_id, clave, 1, universo_id)
                logger.info(f"📋 Mision diaria: +1 {clave} para usuario {atacante_id}")
            except Exception as e:
                logger.error(f"❌ Error actualizando progreso de misiones: {e}")

        logger.info(f"✅ Batalla completada: {resultado}")
        return resultado_completo

    except Exception as e:
        logger.error(f"❌ Error procesando ataque {mision.id}: {e}", exc_info=True)
        return {
            "resultado": "error",
            "mensaje": f"Error procesando batalla: {str(e)}",
        }


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================
def _calcular_puntos_batalla(naves_destruidas: int, botin_total: int, bonus_victoria: int) -> int:
    """Calcula los puntos de batalla para el ranking."""
    puntos = 0
    puntos += naves_destruidas * 1
    puntos += botin_total // 100
    puntos += bonus_victoria
    return puntos


def guardar_flota(user_id: int, flota: dict, universo_id: int) -> bool:
    """
    Guarda la flota de un usuario usando la función de flota.py.
    🔒 NOTA: se mantiene por retrocompatibilidad. Preferir usar `_guardar_flota_flota` directamente.
    """
    return _guardar_flota_flota(user_id, flota, universo_id)


def guardar_escombros_orbita(coords: dict, escombros: dict, universo_id: int) -> bool:
    """Guarda los escombros en una órbita."""
    from .config import ESCOMBROS_FILE
    from database import load_json, save_json

    try:
        data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
        if escombros.get("metal", 0) == 0 and escombros.get("cristal", 0) == 0:
            if key in data:
                del data[key]
        else:
            data[key] = dict(escombros)  # copia para no mutar
            data[key]["ultima_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return save_json(ESCOMBROS_FILE, data, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ Error guardando escombros en órbita: {e}", exc_info=True)
        return False


# ================= EXPORTAR =================
__all__ = [
    'procesar_ataque',
    'calcular_bonificaciones_totales',
    'guardar_flota',
    'guardar_escombros_orbita',
]
