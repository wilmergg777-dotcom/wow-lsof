# sistema_misiones/simulador.py
# -*- coding: utf-8 -*-
"""
🎮 SIMULADOR DE BATALLA - Sistema de Misiones
Permite al usuario espiar a un enemigo real y luego simular combates sin perder naves/recursos.
🔒 FIX: usar _safe_edit_sim para no romper con mensajes con foto.
🔒 FIX: corregido rebindeo de es_aliado en recibir_coordenadas_simulador.
🔒 FIX: Mision usa TipoMision/FaseMision/EstadoMision (enums) y Coordenadas/Flota.from_dict.
🔒 FIX: try/except en todos los query.answer().
🔒 FIX: simulador_callback_handler con try/except global y guard de query None.
🔒 FIX: proteger reply_markup.inline_keyboard antes de slicing.
🔒 FIX: calcular_poder_flota robusto ante dict o int.
"""

import logging
import random
from datetime import datetime
from typing import Dict, Optional, List, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from telegram.error import BadRequest

from login import requiere_login
from database import get_current_universo, set_current_universo, clear_current_universo
from auth_system import obtener_username
from utils import abreviar_numero
from flota import CONFIG_NAVES
from defensa import CONFIG_DEFENSAS

from .animaciones import formatear_tiempo_corto
from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
from .base_datos import guardar_mision, obtener_misiones_usuario
from .calculos import calcular_poder_flota, calcular_consumo_deuterio

# ========== CONSTANTES ==========
ESTADO_SIMULADOR_ESPERANDO_COORDENADAS = 50
ESTADO_SIMULADOR_SELECCION_NAVES = 51
ESTADO_SIMULADOR_CONFIRMAR = 52

logger = logging.getLogger(__name__)

# ============================================================
# HELPER: edición segura de mensajes con foto
# ============================================================

async def _safe_edit_sim(query, text=None, **kwargs):
    """Edita un mensaje que puede tener foto. Cae a edit_message_caption si falla."""
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        if "no text in the message to edit" in str(e).lower():
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            return await query.edit_message_caption(caption=text, **cap_kwargs)
        raise
    except Exception:
        raise

# ============================================================
# FUNCIONES AUXILIARES PARA SIMULACIÓN (NO MODIFICAN DATOS)
# ============================================================

def _simular_combate(
    naves_atacante: Dict[str, int],
    naves_defensor: Dict[str, int],
    defensas_defensor: Dict[str, int],
    bonos_atacante: Dict,
    bonos_defensor: Dict,
    factor_ataque_atacante: float = 1.0,
    factor_defensa_defensor: float = 1.0
) -> Dict:
    """
    Ejecuta una simulación de combate completa sin modificar nada.
    Retorna el mismo formato que 'procesar_ataque' para poder reutilizar el informe.
    """
    from .ataque import (
        calcular_bonificaciones_totales,
        _obtener_bonificacion_ingeniero,
        _generar_rondas,
        _calcular_capacidad_total,
    )
    from flota import CONFIG_NAVES
    from defensa import CONFIG_DEFENSAS
    from recursos import obtener_recursos_usuario
    import random

    # 1. Calcular poder base (robusto ante dict o int)
    poder_atacante_base = calcular_poder_flota(naves_atacante)
    poder_defensor_base = calcular_poder_flota(naves_defensor)

    # Extraer poder de ataque según formato de retorno
    if isinstance(poder_atacante_base, dict):
        poder_atacante_ataque = poder_atacante_base.get("ataque", 0)
    else:
        poder_atacante_ataque = int(poder_atacante_base or 0)

    if isinstance(poder_defensor_base, dict):
        poder_defensor_ataque = poder_defensor_base.get("ataque", 0)
    else:
        poder_defensor_ataque = int(poder_defensor_base or 0)

    # Poder de defensas
    poder_defensas = 0
    for def_name, cantidad in defensas_defensor.items():
        if cantidad > 0 and def_name in CONFIG_DEFENSAS:
            poder_defensas += CONFIG_DEFENSAS[def_name].get("ataque", 0) * cantidad

    poder_total_defensor_base = poder_defensor_ataque + poder_defensas

    # 2. Bonificaciones
    bonus_ataque_naves = bonos_atacante.get("ataque_naves", 0)
    bonus_dano_armas = bonos_atacante.get("dano_armas", 0)
    bonus_defensa_planetaria = bonos_defensor.get("defensa_planetaria", 0)
    bonus_botin_guerra = bonos_atacante.get("botin_guerra", 0)

    factor_oficiales_ataque = 1 + (bonus_ataque_naves / 100) + (bonus_dano_armas / 100)
    factor_oficiales_defensa = 1 + (bonus_defensa_planetaria / 100)

    poder_atacante = int(poder_atacante_ataque * factor_ataque_atacante * factor_oficiales_ataque)
    poder_defensor = int(poder_total_defensor_base * factor_defensa_defensor * factor_oficiales_defensa)

    diferencia = poder_atacante - poder_defensor

    # 3. Determinar resultado y bajas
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

        # Variación aleatoria (±15%)
        variacion = random.uniform(0.85, 1.15)
        bajas_atacante = min(0.95, bajas_atacante * variacion)
        bajas_defensor = min(0.95, bajas_defensor * variacion)

    # 4. Calcular bajas específicas
    bajas_atacante_dict = {}
    supervivientes_atacante = {}
    for nave, cantidad in naves_atacante.items():
        if cantidad > 0:
            perdidas = int(cantidad * bajas_atacante)
            if perdidas < 1 and cantidad > 0 and random.random() < bajas_atacante:
                perdidas = 1
            perdidas = min(perdidas, cantidad)
            bajas_atacante_dict[nave] = perdidas
            supervivientes_atacante[nave] = cantidad - perdidas

    bajas_defensor_dict = {}
    supervivientes_defensor = {}
    for nave, cantidad in naves_defensor.items():
        if cantidad > 0:
            perdidas = int(cantidad * bajas_defensor)
            if perdidas < 1 and cantidad > 0 and random.random() < bajas_defensor:
                perdidas = 1
            perdidas = min(perdidas, cantidad)
            bajas_defensor_dict[nave] = perdidas
            supervivientes_defensor[nave] = cantidad - perdidas

    # 5. Generar rondas
    try:
        rondas_data = _generar_rondas(
            naves_atacante,
            naves_defensor,
            defensas_defensor,
            poder_atacante,
            poder_defensor,
            num_rondas=3
        )
        rondas = rondas_data.get("rondas", [])
        defensas_destruidas = rondas_data.get("defensas_destruidas", {})
    except TypeError:
        # Fallback: variantes de firma de _generar_rondas
        try:
            rondas_data = _generar_rondas(naves_atacante, naves_defensor, defensas_defensor, 3)
            rondas = rondas_data.get("rondas", [])
            defensas_destruidas = rondas_data.get("defensas_destruidas", {})
        except Exception as e:
            logger.warning(f"⚠️ No se pudo generar rondas simuladas: {e}")
            rondas = []
            defensas_destruidas = {}

    # 6. Botín (simulado)
    botin = {}
    botin_original = {}
    botin_limitado_por_capacidad = False

    if botin_factor > 0 and resultado.startswith("victoria"):
        recursos_defensor = {
            "metal": random.randint(100000, 500000),
            "cristal": random.randint(50000, 200000),
            "deuterio": random.randint(30000, 100000)
        }
        FACTOR_SAQUEO = 0.70
        botin_base = {
            "metal": int(recursos_defensor["metal"] * FACTOR_SAQUEO),
            "cristal": int(recursos_defensor["cristal"] * FACTOR_SAQUEO),
            "deuterio": int(recursos_defensor["deuterio"] * FACTOR_SAQUEO)
        }
        botin_calculado = {
            k: int(v * (1 + bonus_botin_guerra / 100)) for k, v in botin_base.items()
        }
        capacidad_total = _calcular_capacidad_total(naves_atacante, 1)
        if capacidad_total > 0:
            total_botin = sum(botin_calculado.values())
            if total_botin > capacidad_total:
                botin_limitado_por_capacidad = True
                factor = capacidad_total / total_botin
                botin = {
                    "metal": int(botin_calculado.get("metal", 0) * factor),
                    "cristal": int(botin_calculado.get("cristal", 0) * factor),
                    "deuterio": int(botin_calculado.get("deuterio", 0) * factor)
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

    # 7. Escombros generados (simulados)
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

    # 8. Probabilidad de luna (simulada)
    total_escombros = escombros_generados.get("metal", 0) + escombros_generados.get("cristal", 0)
    probabilidad_luna = min(0.20, total_escombros / 100000)
    luna_creada = False

    # 9. Puntos de batalla (simulados)
    puntos_batalla = _calcular_puntos_batalla_simulacion(
        sum(bajas_defensor_dict.values()) + sum(defensas_destruidas.values()),
        sum(botin.values()),
        bonus_victoria,
        resultado
    )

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
        "capacidad_carga_disponible": _calcular_capacidad_total(naves_atacante, 1),
        "escombros_generados": escombros_generados,
        "escombros_acumulados": {"metal": 0, "cristal": 0},
        "probabilidad_luna": probabilidad_luna,
        "luna_creada": luna_creada,
        "poder_atacante": poder_atacante,
        "poder_defensor": poder_defensor,
        "diferencia": diferencia,
        "bonus_victoria": bonus_victoria,
        "puntos_batalla": puntos_batalla,
        "es_simulacion": True
    }

    return resultado_completo

def _calcular_puntos_batalla_simulacion(naves_destruidas: int, botin_total: int, bonus_victoria: int, resultado: str) -> int:
    """Calcula puntos de batalla para la simulación (no se guardan)."""
    puntos = 0
    puntos += naves_destruidas * 1
    puntos += botin_total // 100
    puntos += bonus_victoria
    return puntos

# ============================================================
# HANDLER PRINCIPAL - INICIAR SIMULADOR
# ============================================================

@requiere_login
async def iniciar_simulador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Pide coordenadas para el simulador.
    Este es el punto de entrada desde el botón "Simulador de batalla".
    """
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass
        message = query.message
    else:
        message = update.message

    # Verificar que el módulo de espionaje esté activo
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    try:
        from modulos_config import esta_activo
        if not esta_activo("mision_espionaje", universo_id):
            mensaje_bloqueo = (
                "🔒 <b>ESPIONAJE DESACTIVADO</b>\n\n"
                "El módulo de espionaje no está disponible en este universo.\n"
                "No se puede usar el simulador de batalla.\n\n"
                "Por favor, consulta con la administración."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            if query:
                await _safe_edit_sim(query, text=mensaje_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
            else:
                await message.reply_text(mensaje_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
            return
    except Exception:
        pass

    mensaje = (
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"🎮 <b>SIMULADOR DE BATALLA</b>\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
        f"Introduce las coordenadas del enemigo para espiar y simular el combate.\n\n"
        f"Formato: <code>galaxia:sistema:órbita</code>\n"
        f"Ejemplo: <code>1:150:8</code>\n\n"
        f"⚠️ <b>Requisito:</b> Solo se puede simular contra <b>ENEMIGOS reales</b>.\n"
        f"Las coordenadas de aliados o propias no funcionarán.\n\n"
        f"<i>Al confirmar, se enviará una misión de ESPIONAJE real.\n"
        f"Luego podrás simular el combate sin perder nada.</i>\n\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
    )

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_misiones")]]

    if query:
        await _safe_edit_sim(query, text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    else:
        await message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    return ESTADO_SIMULADOR_ESPERANDO_COORDENADAS

async def recibir_coordenadas_simulador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe las coordenadas y valida que sea un enemigo real."""
    user_id = update.effective_user.id
    texto = update.message.text.strip()
    partes = texto.split(':')

    if len(partes) != 3:
        await update.message.reply_text("❌ Formato incorrecto. Usa galaxia:sistema:órbita")
        return ESTADO_SIMULADOR_ESPERANDO_COORDENADAS

    try:
        galaxia, sistema, orbita = map(int, partes)
    except ValueError:
        await update.message.reply_text("❌ Coordenadas deben ser números.")
        return ESTADO_SIMULADOR_ESPERANDO_COORDENADAS

    if not (1 <= sistema <= 500):
        await update.message.reply_text("❌ Sistema debe estar entre 1 y 500.")
        return ESTADO_SIMULADOR_ESPERANDO_COORDENADAS
    if not (1 <= orbita <= 16):
        await update.message.reply_text("❌ Órbita debe estar entre 1 y 16.")
        return ESTADO_SIMULADOR_ESPERANDO_COORDENADAS

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    # Verificar que la órbita existe y está ocupada
    try:
        from galaxia import obtener_info_orbita
        info = obtener_info_orbita(galaxia, sistema, orbita, universo_id)
        if not info.get("ocupado"):
            await update.message.reply_text(
                "❌ La coordenada está vacía. No hay enemigo allí.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")
                ]]),
                parse_mode="HTML"
            )
            return ConversationHandler.END

        propietario_id = info.get("propietario")
        propietario_nombre = obtener_username(propietario_id) if propietario_id else "Desconocido"

        # Verificar si es propio o aliado
        es_propio = (propietario_id == user_id)
        es_aliado_flag = False
        if propietario_id and not es_propio:
            try:
                # 🔒 FIX: no rebindear el nombre del módulo/función
                from alianza import es_aliado as _es_aliado
                es_aliado_flag = _es_aliado(user_id, propietario_id, universo_id)
            except Exception:
                pass

        if es_propio or es_aliado_flag:
            mensaje = (
                f"❌ <b>NO ES UN ENEMIGO</b>\n\n"
                f"La coordenada {galaxia}:{sistema}:{orbita} pertenece a:\n"
                f"👤 {propietario_nombre} ({'tú mismo' if es_propio else 'aliado'})\n\n"
                f"El simulador solo funciona contra <b>ENEMIGOS reales</b>.\n"
                f"Busca una coordenada enemiga para continuar."
            )
            await update.message.reply_text(
                mensaje,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")
                ]]),
                parse_mode="HTML"
            )
            return ConversationHandler.END

        # Guardar coordenadas en contexto
        coords = {"galaxia": galaxia, "sistema": sistema, "orbita": orbita}
        context.user_data['simulador_coords'] = coords
        context.user_data['simulador_defensor_id'] = propietario_id
        context.user_data['simulador_defensor_nombre'] = propietario_nombre

    except Exception as e:
        logger.error(f"Error verificando coordenadas en simulador: {e}")
        await update.message.reply_text("❌ Error al verificar la órbita. Intenta de nuevo.")
        return ConversationHandler.END

    # ✅ Coordenada enemiga confirmada -> Lanzar ESPIONAJE real
    await update.message.reply_text(
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"🕵️ <b>ESPIONANDO AL ENEMIGO</b>\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
        f"🎯 Objetivo: {galaxia}:{sistema}:{orbita}\n"
        f"👤 Defensor: @{propietario_nombre}\n\n"
        f"Selecciona las sondas para espiar al enemigo.\n"
        f"<i>Este espionaje es REAL y las sondas se consumirán.</i>\n\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
    )

    # Redirigir al flujo de espionaje existente
    try:
        from .handlers import _iniciar_espionaje
    except ImportError:
        logger.error("❌ No se pudo importar _iniciar_espionaje")
        await update.message.reply_text("❌ Módulo de espionaje no disponible.")
        return ConversationHandler.END

    class FakeQuery:
        def __init__(self, data, from_user, message):
            self.data = data
            self.from_user = from_user
            self.message = message
        async def answer(self, *args, **kwargs):
            pass
        async def edit_message_text(self, text, reply_markup=None, parse_mode=None):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)

    fake_query = FakeQuery(
        data=f"mision_espionaje_{galaxia}:{sistema}:{orbita}",
        from_user=update.effective_user,
        message=update.message
    )
    update.callback_query = fake_query
    await _iniciar_espionaje(update, context)

    # Guardar en contexto que venimos del simulador
    context.user_data['simulador_activo'] = True

    return ConversationHandler.END

# ============================================================
# HANDLER PARA SIMULAR COMBATE (DESDE RESULTADO DE ESPIONAJE)
# ============================================================

async def simular_combate_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, mision_id: str):
    """
    Callback que se activa desde el botón "🎮 SIMULAR COMBATE" en el resultado del espionaje.
    """
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    # Obtener la misión de espionaje
    try:
        from .base_datos import MisionRepository
        repo = MisionRepository(universo_id)
        mision = repo.get(mision_id)
    except Exception as e:
        logger.error(f"❌ Error obteniendo misión de espionaje {mision_id}: {e}")
        mision = None

    if not mision:
        await _safe_edit_sim(query, text="❌ Misión de espionaje no encontrada.")
        return

    if not mision.resultado or not mision.resultado.get("info_defensor"):
        await _safe_edit_sim(query, text="❌ No hay información del defensor disponible.")
        return

    info_defensor = mision.resultado.get("info_defensor", {})
    flota_defensor = info_defensor.get("flota", {})
    defensas_defensor = info_defensor.get("defensas", {})

    context.user_data['simulador_defensor_flota'] = flota_defensor
    context.user_data['simulador_defensor_defensas'] = defensas_defensor
    context.user_data['simulador_defensor_id'] = mision.defensor
    context.user_data['simulador_defensor_nombre'] = obtener_username(mision.defensor)
    context.user_data['simulador_coords'] = {
        "galaxia": mision.destino_coords.galaxia,
        "sistema": mision.destino_coords.sistema,
        "orbita": mision.destino_coords.orbita
    }
    context.user_data['simulador_mision_espionaje'] = mision_id

    await mostrar_menu_simulacion(update, context, query.message)

async def mostrar_menu_simulacion(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    """
    Muestra el selector de naves para la simulación (todas las naves excepto sondas, más misiles).
    """
    if update.callback_query:
        user_id = update.callback_query.from_user.id
    elif update.effective_user:
        user_id = update.effective_user.id
    else:
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    # Todas las naves (excepto sondas de espionaje)
    naves_disponibles = {}
    for nave_id, config in CONFIG_NAVES.items():
        if nave_id in ['sonda_espionaje', 'sonda_espionaje_avanzada']:
            continue
        naves_disponibles[nave_id] = 1000

    misiles_disponibles = 100

    if not naves_disponibles:
        await message.reply_text("❌ No hay naves disponibles para simular.")
        return

    if 'simulador_naves_seleccion' not in context.user_data:
        context.user_data['simulador_naves_seleccion'] = {}

    for nave in naves_disponibles:
        if nave not in context.user_data['simulador_naves_seleccion']:
            context.user_data['simulador_naves_seleccion'][nave] = 0

    if 'simulador_misiles_seleccion' not in context.user_data:
        context.user_data['simulador_misiles_seleccion'] = 0

    coords = context.user_data.get('simulador_coords', {})
    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
    defensor_nombre = context.user_data.get('simulador_defensor_nombre', 'Desconocido')

    seleccion = context.user_data.get('simulador_naves_seleccion', {})
    misil_sel = context.user_data.get('simulador_misiles_seleccion', 0)

    mensaje = (
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"🎮 <b>SIMULACIÓN DE COMBATE</b>\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n"
        f"👤 Defensor: @{defensor_nombre}\n\n"
        f"Selecciona las naves para la <b>SIMULACIÓN</b>:\n"
        f"<i>No se descontarán naves reales.</i>\n\n"
        f"📦 <b>NAVES DISPONIBLES (todas):</b>\n"
    )

    keyboard = []

    def _redondear_a_5(valor):
        return round(valor / 5) * 5

    for nave, max_cant in naves_disponibles.items():
        config = CONFIG_NAVES.get(nave, {})
        icono = config.get("icono", "🚀")
        nombre = config.get("nombre", nave)
        cant_sel = seleccion.get(nave, 0)
        restante = max_cant - cant_sel

        mensaje += f"{icono} <b>{nombre}</b> | Seleccionadas: <b>{cant_sel}</b> / {max_cant}\n"

        fila = [InlineKeyboardButton(icono, callback_data="sim_noop")]

        if cant_sel == 0:
            p50 = _redondear_a_5(max_cant * 0.5)
            p80 = _redondear_a_5(max_cant * 0.8)
            if p50 > 0:
                fila.append(InlineKeyboardButton(f"+{p50}", callback_data=f"sim_sel2:{nave}:+{p50}"))
            if p80 > 0 and p80 != p50:
                fila.append(InlineKeyboardButton(f"+{p80}", callback_data=f"sim_sel2:{nave}:+{p80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"sim_sel2:{nave}:+{restante}"))
        else:
            p10 = _redondear_a_5(max_cant * 0.1)
            p50 = _redondear_a_5(max_cant * 0.5)
            p80 = _redondear_a_5(max_cant * 0.8)

            resta10 = min(cant_sel, p10)
            resta50 = min(cant_sel, p50)
            if resta10 > 0:
                fila.append(InlineKeyboardButton(f"-{resta10}", callback_data=f"sim_sel2:{nave}:-{resta10}"))
            if resta50 > 0 and resta50 != resta10:
                fila.append(InlineKeyboardButton(f"-{resta50}", callback_data=f"sim_sel2:{nave}:-{resta50}"))

            suma50 = min(restante, p50)
            suma80 = min(restante, p80)
            if suma50 > 0:
                fila.append(InlineKeyboardButton(f"+{suma50}", callback_data=f"sim_sel2:{nave}:+{suma50}"))
            if suma80 > 0 and suma80 != suma50:
                fila.append(InlineKeyboardButton(f"+{suma80}", callback_data=f"sim_sel2:{nave}:+{suma80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"sim_sel2:{nave}:+{restante}"))

        keyboard.append(fila)

    # Misiles
    mensaje += f"\n💥 <b>MISILES INTERPLANETARIOS</b> | Seleccionados: <b>{misil_sel}</b> / {misiles_disponibles}\n"
    fila_misil = [InlineKeyboardButton("💥", callback_data="sim_noop")]
    if misil_sel == 0:
        fila_misil.append(InlineKeyboardButton("+10", callback_data="sim_misil:+10"))
        fila_misil.append(InlineKeyboardButton("+50", callback_data="sim_misil:+50"))
        fila_misil.append(InlineKeyboardButton("MAX", callback_data=f"sim_misil:+{misiles_disponibles}"))
    else:
        fila_misil.append(InlineKeyboardButton("-5", callback_data="sim_misil:-5"))
        fila_misil.append(InlineKeyboardButton("-10", callback_data="sim_misil:-10"))
        if misil_sel < misiles_disponibles:
            fila_misil.append(InlineKeyboardButton("+10", callback_data="sim_misil:+10"))
            fila_misil.append(InlineKeyboardButton("+50", callback_data="sim_misil:+50"))
            fila_misil.append(InlineKeyboardButton("MAX", callback_data=f"sim_misil:+{misiles_disponibles - misil_sel}"))
    keyboard.append(fila_misil)

    total_naves_sel = sum(seleccion.values())
    mensaje += f"\n📊 <b>Total naves seleccionadas:</b> {total_naves_sel}"
    mensaje += f"\n💥 <b>Misiles seleccionados:</b> {misil_sel}"
    mensaje += f"\n\n🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"

    keyboard.append([
        InlineKeyboardButton("⚔️ SIMULAR BATALLA", callback_data="sim_ejecutar"),
        InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones")
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await _safe_edit_sim(update.callback_query, text=mensaje, reply_markup=reply_markup, parse_mode="HTML")
    else:
        await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

    return ESTADO_SIMULADOR_SELECCION_NAVES

# ============================================================
# AJUSTES DE NAVES EN SIMULADOR
# ============================================================

async def sim_ajustar_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja los ajustes de naves en el simulador."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    partes = data.split(':')
    if len(partes) != 3:
        await _safe_edit_sim(query, text="❌ Datos inválidos.")
        return

    nave = partes[1]
    try:
        cambio = int(partes[2])
    except ValueError:
        await _safe_edit_sim(query, text="❌ Cantidad inválida.")
        return

    seleccion = context.user_data.get('simulador_naves_seleccion', {})
    max_cant = 1000
    actual = seleccion.get(nave, 0)

    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    if nuevo > max_cant:
        nuevo = max_cant

    seleccion[nave] = nuevo
    context.user_data['simulador_naves_seleccion'] = seleccion

    await mostrar_menu_simulacion(update, context, query.message)

async def sim_ajustar_misiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja los ajustes de misiles en el simulador."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    partes = data.split(':')
    if len(partes) != 2:
        await _safe_edit_sim(query, text="❌ Datos inválidos.")
        return

    try:
        cambio = int(partes[1])
    except ValueError:
        await _safe_edit_sim(query, text="❌ Cantidad inválida.")
        return

    actual = context.user_data.get('simulador_misiles_seleccion', 0)
    max_misiles = 100

    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    if nuevo > max_misiles:
        nuevo = max_misiles

    context.user_data['simulador_misiles_seleccion'] = nuevo

    await mostrar_menu_simulacion(update, context, query.message)

# ============================================================
# EJECUTAR SIMULACIÓN
# ============================================================

async def sim_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Ejecuta la simulación del combate usando los datos del espionaje.
    NO modifica ningún dato real.
    """
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    naves_atacante = {}
    seleccion = context.user_data.get('simulador_naves_seleccion', {})
    for nave, cantidad in seleccion.items():
        if cantidad > 0:
            naves_atacante[nave] = cantidad

    misiles = context.user_data.get('simulador_misiles_seleccion', 0)
    if misiles > 0:
        naves_atacante['misil_interplanetario'] = misiles

    if not naves_atacante:
        await _safe_edit_sim(
            query,
            text="❌ No has seleccionado ninguna nave o misil para la simulación.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")
            ]]),
            parse_mode="HTML"
        )
        return

    flota_defensor = context.user_data.get('simulador_defensor_flota', {})
    defensas_defensor = context.user_data.get('simulador_defensor_defensas', {})
    defensor_id = context.user_data.get('simulador_defensor_id')
    defensor_nombre = context.user_data.get('simulador_defensor_nombre', 'Desconocido')

    # Bonificaciones del atacante
    try:
        from .ataque import calcular_bonificaciones_totales, _obtener_bonificacion_ingeniero
        bonos_atacante = calcular_bonificaciones_totales(user_id, universo_id)
        bonos_defensor = calcular_bonificaciones_totales(defensor_id, universo_id) if defensor_id else {}
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo bonificaciones: {e}")
        bonos_atacante = {}
        bonos_defensor = {}

    # Factores de raza
    try:
        from razas_facciones import obtener_factor_ataque, obtener_factor_defensa
        factor_ataque_atacante = obtener_factor_ataque(user_id, universo_id)
        factor_defensa_defensor = obtener_factor_defensa(defensor_id, universo_id) if defensor_id else 1.0
    except Exception:
        factor_ataque_atacante = 1.0
        factor_defensa_defensor = 1.0

    # Ejecutar simulación
    resultado = _simular_combate(
        naves_atacante,
        flota_defensor,
        defensas_defensor,
        bonos_atacante,
        bonos_defensor,
        factor_ataque_atacante,
        factor_defensa_defensor
    )

    # Importar el generador de informe
    try:
        from .procesador import _mostrar_informe_detallado
    except ImportError:
        logger.error("❌ No se pudo importar _mostrar_informe_detallado")
        await _safe_edit_sim(query, text="❌ Módulo de informes no disponible.")
        return

    # Crear misión ficticia para reutilizar el informe
    coords = context.user_data.get('simulador_coords', {'galaxia': 1, 'sistema': 1, 'orbita': 1})
    try:
        origen_coords = Coordenadas.from_dict({"galaxia": 1, "sistema": 1, "orbita": 1})
        destino_coords = Coordenadas.from_dict(coords)
        naves_flota = Flota.from_dict(naves_atacante)
    except Exception as e:
        logger.error(f"❌ Error construyendo dataclasses para simulación: {e}")
        await _safe_edit_sim(query, text="❌ Error interno construyendo la simulación.")
        return

    try:
        mision_ficticia = Mision(
            id="simulacion",
            tipo=TipoMision.ATAQUE,
            atacante=user_id,
            defensor=defensor_id or 0,
            origen_coords=origen_coords,
            destino_coords=destino_coords,
            naves=naves_flota,
            distancia=0,
            tiempo_ida=0,
            tiempo_vuelta=0,
            inicio=datetime.now(),
            fin_ida=datetime.now(),
            fin_vuelta=datetime.now(),
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
        )
    except Exception as e:
        logger.error(f"❌ Error creando Mision ficticia: {e}")
        await _safe_edit_sim(query, text="❌ Error interno construyendo la simulación.")
        return

    resultado['es_simulacion'] = True

    # Generar informe detallado
    try:
        mensaje, reply_markup = await _mostrar_informe_detallado(mision_ficticia, resultado, universo_id)
    except TypeError:
        # Fallback si _mostrar_informe_detallado tiene firma de 2 args
        mensaje, reply_markup = await _mostrar_informe_detallado(mision_ficticia, resultado)

    mensaje = mensaje.replace("📋 <b>INFORME DE ENFRENTAMIENTO</b>", "🎮 <b>INFORME DE SIMULACIÓN</b>")
    mensaje += "\n\n<i>⚠️ Esta es una simulación. No se han perdido naves ni recursos reales.</i>"

    # Botones
    botones_sim = [
        [InlineKeyboardButton("🔄 NUEVA SIMULACIÓN", callback_data="sim_nueva")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]
    ]

    # 🔒 FIX: proteger reply_markup antes de manipular
    try:
        if reply_markup and hasattr(reply_markup, "inline_keyboard") and reply_markup.inline_keyboard:
            old_rows = list(reply_markup.inline_keyboard)
            # Quitar la última fila (probablemente "VOLVER") y añadir las nuevas
            new_rows = old_rows[:-1] + botones_sim if len(old_rows) > 0 else botones_sim
            reply_markup = InlineKeyboardMarkup(new_rows)
        else:
            reply_markup = InlineKeyboardMarkup(botones_sim)
    except Exception:
        reply_markup = InlineKeyboardMarkup(botones_sim)

    await _safe_edit_sim(query, text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

    # Limpiar selecciones para futuras simulaciones
    context.user_data.pop('simulador_naves_seleccion', None)
    context.user_data.pop('simulador_misiles_seleccion', None)

# ============================================================
# CALLBACK HANDLER DEL SIMULADOR
# ============================================================

async def simulador_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks para el simulador."""
    query = update.callback_query
    if not query:
        return

    data = query.data

    try:
        if data == "sim_nueva":
            await iniciar_simulador(update, context)
        elif data.startswith("sim_sel2:"):
            await sim_ajustar_naves(update, context)
        elif data.startswith("sim_misil:"):
            await sim_ajustar_misiles(update, context)
        elif data == "sim_ejecutar":
            await sim_ejecutar(update, context)
        elif data == "sim_noop":
            try:
                await query.answer()
            except Exception:
                pass
        else:
            try:
                await query.answer("Opción no válida", show_alert=True)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"❌ Error en simulador_callback_handler para '{data}': {e}", exc_info=True)
        try:
            await query.answer("❌ Error procesando la solicitud.", show_alert=True)
        except Exception:
            pass

# ============================================================
# CONVERSATION HANDLER
# ============================================================

def obtener_conversation_handler_simulador():
    """Retorna el ConversationHandler para el simulador."""
    from telegram.ext import ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(iniciar_simulador, pattern="^simulador_batalla$")
        ],
        states={
            ESTADO_SIMULADOR_ESPERANDO_COORDENADAS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_coordenadas_simulador),
                CallbackQueryHandler(simulador_callback_handler, pattern="^menu_misiones$"),
            ],
            ESTADO_SIMULADOR_SELECCION_NAVES: [
                CallbackQueryHandler(sim_ajustar_naves, pattern="^sim_sel2:"),
                CallbackQueryHandler(sim_ajustar_misiles, pattern="^sim_misil:"),
                CallbackQueryHandler(sim_ejecutar, pattern="^sim_ejecutar$"),
                CallbackQueryHandler(simulador_callback_handler, pattern="^menu_misiones$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", lambda u,c: ConversationHandler.END),
            CallbackQueryHandler(lambda u,c: ConversationHandler.END, pattern="^menu_misiones$"),
        ],
        name="simulador",
        persistent=False,
        allow_reentry=True
    )
    return conv_handler

# ============================================================
# EXPORTAR
# ============================================================

__all__ = [
    'iniciar_simulador',
    'recibir_coordenadas_simulador',
    'simular_combate_handler',
    'mostrar_menu_simulacion',
    'sim_ajustar_naves',
    'sim_ajustar_misiles',
    'sim_ejecutar',
    'simulador_callback_handler',
    'obtener_conversation_handler_simulador',
    'ESTADO_SIMULADOR_ESPERANDO_COORDENADAS',
    'ESTADO_SIMULADOR_SELECCION_NAVES',
    'ESTADO_SIMULADOR_CONFIRMAR',
]
