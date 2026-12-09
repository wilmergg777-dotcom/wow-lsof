#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🪤 SIMULADOR DE BATALLAS - Prueba ataques sin gastar recursos
✅ Sin gasto de deuterio
✅ Sin pérdida de naves
✅ Sin modificar la base de datos
✅ Reutiliza el motor de combate de guerra.py
📸 TODOS LOS MENÚS CON IMAGEN (simulador.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: iniciar_simulador llama realmente a mision_coordenadas_inicio
🔒 FIX: resultado.get("resultado") or "empate" (antes devolvía None si clave existía con valor None)
🔒 FIX: simular_batalla añade destino_tipo al resultado (antes nunca se marcaba luna)
🔒 FIX: imports de misiones envueltos en try/except
"""

import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import BadRequest

logger = logging.getLogger(__name__)

from database import get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import requiere_login, obtener_username, enviar_menu_con_foto

# ========== IMPORTAR MOTOR DE COMBATE ==========
try:
    from guerra import calcular_batalla
    GUERRA_DISPONIBLE = True
except ImportError:
    GUERRA_DISPONIBLE = False
    logger.error("❌ guerra.py no encontrado. El simulador no funcionará.")

# ========== IMPORTAR CONFIGURACION DE NAVES ==========
try:
    from flota import CONFIG_NAVES
except ImportError:
    CONFIG_NAVES = {
        "cazador_ligero": {"nombre": "Cazador Ligero", "icono": "🚀", "ataque": 50, "escudo": 10, "consumo": 10, "capacidad": 5000},
        "cazador_pesado": {"nombre": "Cazador Pesado", "icono": "⚔️", "ataque": 150, "escudo": 25, "consumo": 15, "capacidad": 10000},
        "crucero": {"nombre": "Crucero", "icono": "⚓", "ataque": 250, "escudo": 50, "consumo": 20, "capacidad": 15000},
        "nave_batalla": {"nombre": "Nave de Batalla", "icono": "💥", "ataque": 1000, "escudo": 200, "consumo": 40, "capacidad": 75000}
    }


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest
    cuando el query ya expiró o ya fue respondido previamente."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [simulador] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [simulador] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [simulador] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [simulador] Error inesperado al responder query: {e}")
        return False


# ================= FUNCIONES DE SIMULACIÓN =================

def simular_batalla(user_id: int, naves: dict, destino_coords: dict, 
                    universo_id: int = None, destino_luna_id: str = None,
                    destino_id: int = None) -> dict:
    """
    🪤 Simula una batalla sin modificar el estado del juego.
    
    Args:
        user_id: ID del atacante
        naves: Diccionario de naves seleccionadas
        destino_coords: Coordenadas del destino
        universo_id: ID del universo
        destino_luna_id: ID de la luna destino (si aplica)
        destino_id: ID del defensor (si se conoce)
    
    Returns:
        dict: Resultado de la batalla simulado
    """
    if not GUERRA_DISPONIBLE:
        return {"error": "Motor de combate no disponible"}
    
    if universo_id is None:
        universo_id = get_current_universo()
    
    # Obtener información del defensor
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(
        destino_coords["galaxia"], 
        destino_coords["sistema"], 
        destino_coords["orbita"], 
        universo_id
    )
    
    if not info["ocupado"]:
        return {"error": "La coordenada no está ocupada"}
    
    defensor_id = info["propietario"]
    if destino_id is None:
        destino_id = defensor_id
    
    # Obtener flota y defensas del defensor (solo lectura)
    from misiones import obtener_flota_base, obtener_flota_luna
    from defensa import obtener_defensas_ubicacion
    
    if destino_luna_id:
        naves_defensor = obtener_flota_luna(defensor_id, destino_luna_id, universo_id)
        defensas_defensor = {}  # Las lunas no tienen defensas en el modelo actual
        destino_tipo = "luna"
    else:
        naves_defensor = obtener_flota_base(defensor_id, universo_id)
        defensas_defensor = obtener_defensas_ubicacion(defensor_id, universo_id)
        destino_tipo = "planeta"
    
    # Añadir flota desplegada (si es planeta)
    if destino_tipo == "planeta":
        from misiones import obtener_flota_desplegada, obtener_flota_estacionada
        flota_desplegada = obtener_flota_desplegada(destino_coords, universo_id)
        for origen, info_flota in flota_desplegada.items():
            for nave, cant in info_flota["naves"].items():
                naves_defensor[nave] = naves_defensor.get(nave, 0) + cant
        
        flota_estacionada = obtener_flota_estacionada(destino_coords, universo_id)
        for uid, info_flota in flota_estacionada.items():
            for nave, cant in info_flota.get("naves", {}).items():
                naves_defensor[nave] = naves_defensor.get(nave, 0) + cant
    
    # Obtener coordenadas de origen (planeta del atacante)
    from galaxia import obtener_planeta_principal
    origen = obtener_planeta_principal(user_id, universo_id)
    if not origen:
        return {"error": "No se encontró el planeta del atacante"}
    coords_origen = origen.get("coordenadas")
    
    # Obtener nombre del atacante
    atacante_username = obtener_username(user_id)
    defensor_username = obtener_username(defensor_id)
    
    # Construir "misión falsa" para el motor de combate
    mision_falsa = {
        "tipo": "ataque_simulacion",
        "atacante": user_id,
        "atacante_username": atacante_username,
        "defensor": defensor_id,
        "defensor_username": defensor_username,
        "origen_coords": coords_origen,
        "destino_coords": destino_coords,
        "naves": naves.copy(),
        "destino_tipo": destino_tipo,
        "es_retirada": False,
        "resultado": None
    }
    
    # Ejecutar batalla (solo lectura, no escribe en BD)
    try:
        resultado = calcular_batalla(mision_falsa, universo_id)
        resultado["defensor_id"] = defensor_id
        resultado["defensor_username"] = defensor_username
        resultado["atacante_username"] = atacante_username
        # 🔒 FIX: añadir destino_tipo al resultado para que mostrar_resultado_simulacion
        # pueda detectar si era luna o planeta (antes nunca se marcaba).
        resultado["destino_tipo"] = destino_tipo
        return resultado
    except Exception as e:
        logger.error(f"Error en simulación: {e}")
        return {"error": f"Error al simular: {str(e)}"}


def calcular_consumo_deuterio_simulado(distancia: int, naves: dict) -> int:
    """🧪 Calcula el consumo estimado de deuterio para la simulación"""
    consumo_total = 0
    for nave, cantidad in naves.items():
        if nave in CONFIG_NAVES:
            consumo_base = CONFIG_NAVES[nave].get("consumo", 10)
            factor_distancia = max(1, distancia / 1000)
            consumo_total += int(consumo_base * cantidad * factor_distancia)
    return max(1, consumo_total)


def formatear_resultado_simulacion(resultado: dict, naves: dict, 
                                   distancia: int, destino_str: str) -> str:
    """
    🪤 Formatea el resultado de la simulación en un mensaje legible.
    """
    if resultado.get("error"):
        return f"❌ <b>ERROR EN SIMULACIÓN</b>\n\n{resultado['error']}"
    
    # Determinar ganador
    # 🔒 FIX: usar `or` para que si el valor es None, caiga al default "empate"
    res = resultado.get("resultado") or "empate"
    if res == "victoria_atacante":
        ganador = f"🏆 <b>VICTORIA DEL ATACANTE</b>"
        ganador_emoji = "🥇"
    elif res == "victoria_defensor":
        ganador = f"🛡️ <b>VICTORIA DEL DEFENSOR</b>"
        ganador_emoji = "🥈"
    elif res == "empate":
        ganador = f"⚖️ <b>EMPATE</b>"
        ganador_emoji = "🤝"
    else:
        ganador = f"❓ <b>RESULTADO DESCONOCIDO</b>"
        ganador_emoji = "❓"
    
    # Naves enviadas
    naves_enviadas = []
    for nave, cant in naves.items():
        if cant > 0:
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            naves_enviadas.append(f"{icono} {nombre}: {cant}")
    naves_texto = "\n   ".join(naves_enviadas) if naves_enviadas else "Ninguna"
    
    # Bajas atacante
    bajas_atacante = resultado.get("bajas_atacante", {})
    bajas_atacante_texto = []
    for nave, cant in bajas_atacante.items():
        if cant > 0:
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            bajas_atacante_texto.append(f"{icono} {nombre}: {cant}")
    bajas_atacante_str = "\n   ".join(bajas_atacante_texto) if bajas_atacante_texto else "Ninguna"
    
    # Bajas defensor
    bajas_defensor = resultado.get("bajas_defensor", {})
    bajas_defensor_texto = []
    for nave, cant in bajas_defensor.items():
        if cant > 0:
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            bajas_defensor_texto.append(f"{icono} {nombre}: {cant}")
    bajas_defensor_str = "\n   ".join(bajas_defensor_texto) if bajas_defensor_texto else "Ninguna"
    
    # Supervivientes atacante
    supervivientes = resultado.get("supervivientes_atacante", {})
    supervivientes_texto = []
    for nave, cant in supervivientes.items():
        if cant > 0:
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            supervivientes_texto.append(f"{icono} {nombre}: {cant}")
    supervivientes_str = "\n   ".join(supervivientes_texto) if supervivientes_texto else "Ninguna"
    
    # Botín
    botin = resultado.get("botin", {})
    botin_texto = []
    if botin.get("metal", 0) > 0:
        botin_texto.append(f"🔩 Metal: {abreviar_numero(botin['metal'])}")
    if botin.get("cristal", 0) > 0:
        botin_texto.append(f"💎 Cristal: {abreviar_numero(botin['cristal'])}")
    if botin.get("deuterio", 0) > 0:
        botin_texto.append(f"🧪 Deuterio: {abreviar_numero(botin['deuterio'])}")
    botin_str = "\n   ".join(botin_texto) if botin_texto else "Nada"
    
    # Poderes
    poder_atacante = resultado.get("poder_atacante", 0)
    poder_defensor = resultado.get("poder_defensor", 0)
    
    # Deuterio estimado
    deuterio_estimado = calcular_consumo_deuterio_simulado(distancia, naves)
    
    # Escombros y luna
    escombros = resultado.get("escombros", {})
    escombros_texto = ""
    if escombros:
        acumulados = escombros.get("acumulados", {})
        prob = escombros.get("probabilidad", 0.0)
        creada = escombros.get("creada", False)
        escombros_texto = f"\n\n🌑 <b>CREACIÓN DE LUNA</b>"
        escombros_texto += f"\n   Escombros acumulados: {abreviar_numero(acumulados.get('metal', 0))} Metal, {abreviar_numero(acumulados.get('cristal', 0))} Cristal"
        escombros_texto += f"\n   Probabilidad: {prob*100:.2f}%"
        if creada:
            escombros_texto += f"\n   ✅ ¡Se crearía una luna!"
        else:
            escombros_texto += f"\n   ❌ No se formaría una luna."
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🪤 <b>SIMULACIÓN DE BATALLA</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"{ganador}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📍 <b>OBJETIVO:</b> {destino_str}\n"
        f"👤 <b>Defensor:</b> @{resultado.get('defensor_username', 'Desconocido')}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>NAVES ENVIADAS:</b>\n"
        f"   {naves_texto}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚔️ <b>PODER DE ATAQUE:</b> {abreviar_numero(poder_atacante)}\n"
        f"🛡️ <b>PODER DE DEFENSA:</b> {abreviar_numero(poder_defensor)}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💀 <b>BAJAS (ATACANTE):</b>\n"
        f"   {bajas_atacante_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💀 <b>BAJAS (DEFENSOR):</b>\n"
        f"   {bajas_defensor_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>NAVES QUE REGRESARÍAN:</b>\n"
        f"   {supervivientes_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>BOTÍN ESTIMADO:</b>\n"
        f"   {botin_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🧪 <b>DEUTERIO ESTIMADO:</b> {abreviar_numero(deuterio_estimado)}\n"
        f"{escombros_texto}\n"
        f"🌀 ──────────────── 🌀"
    )
    
    return mensaje


# ================= 🪤 INICIAR SIMULADOR =================

@requiere_login
async def iniciar_simulador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🪤 Inicia el simulador de batallas.
    Activa la bandera de simulación y redirige al flujo de misiones.
    """
    query = update.callback_query
    await safe_answer(query)
    
    # Activar modo simulación
    context.user_data['modo_simulacion'] = True
    context.user_data['simulador_coords'] = None
    context.user_data['simulador_naves'] = None
    
    # 🔒 FIX: llamar realmente a mision_coordenadas_inicio para arrancar el flujo de
    # selección de coordenadas. Antes solo se importaba pero nunca se llamaba,
    # dejando al usuario en un estado colgado.
    try:
        from misiones import mision_coordenadas_inicio
        return await mision_coordenadas_inicio(update, context)
    except ImportError:
        # Fallback: mostrar mensaje propio si misiones.py no está disponible
        mensaje = (
            f"🪤 ──────────────── 🪤\n"
            f"<b>SIMULADOR DE BATALLA</b>\n"
            f"🪤 ──────────────── 🪤\n\n"
            f"ℹ️ <b>MODO SIMULACIÓN ACTIVADO</b>\n\n"
            f"🔹 No gastarás deuterio\n"
            f"🔹 No perderás naves\n"
            f"🔹 No se modificará tu cuenta\n\n"
            f"Introduce las coordenadas del objetivo:\n"
            f"<code>galaxia:sistema:órbita</code>\n"
            f"Ejemplo: <code>1:150:8</code>\n\n"
            f"<i>Escribe /cancelar para volver</i>\n"
            f"🪤 ──────────────── 🪤"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR SIMULACIÓN", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        try:
            from misiones import ESTADO_ESPERANDO_COORDENADAS
            return ESTADO_ESPERANDO_COORDENADAS
        except ImportError:
            return None


def limpiar_modo_simulacion(context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia las variables de simulación del contexto"""
    context.user_data.pop('modo_simulacion', None)
    context.user_data.pop('simulador_coords', None)
    context.user_data.pop('simulador_naves', None)
    context.user_data.pop('simulador_resultado', None)
    context.user_data.pop('simulador_luna_id', None)


# ================= 📋 MOSTRAR RESULTADO =================

async def mostrar_resultado_simulacion(update: Update, context: ContextTypes.DEFAULT_TYPE,
                                        resultado: dict, naves: dict, 
                                        destino_coords: dict, distancia: int):
    """
    🪤 Muestra el resultado de la simulación con botones de acción.
    """
    query = update.callback_query
    if query:
        await safe_answer(query)
    
    destino_str = f"[{destino_coords['galaxia']}:{destino_coords['sistema']}:{destino_coords['orbita']}]"
    if resultado.get("destino_tipo") == "luna":
        destino_str += " 🌙"
    
    mensaje = formatear_resultado_simulacion(resultado, naves, distancia, destino_str)
    
    # Guardar datos para "Ataque Real"
    context.user_data['simulador_coords'] = destino_coords
    context.user_data['simulador_naves'] = naves
    context.user_data['simulador_resultado'] = resultado
    
    keyboard = [
        [InlineKeyboardButton("🚀 REALIZAR ATAQUE REAL", callback_data="simulador_ataque_real")],
        [InlineKeyboardButton("🔄 PROBAR OTRA VEZ", callback_data="simulador_repetir")],
        [InlineKeyboardButton("◀️ VOLVER AL MENÚ", callback_data="menu_misiones")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
    
    # Limpiar bandera de simulación (ya mostramos el resultado)
    # Nota: NO limpiamos simulador_coords/naves/resultado porque los necesitamos
    # para "REALIZAR ATAQUE REAL". Solo limpiamos modo_simulacion.
    context.user_data.pop('modo_simulacion', None)


# ================= 🚀 ATAQUE REAL DESDE SIMULACIÓN =================

@requiere_login
async def ataque_real_desde_simulador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🚀 Lanza un ataque real usando los datos de la simulación.
    """
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    
    coords = context.user_data.get('simulador_coords')
    naves = context.user_data.get('simulador_naves')
    resultado = context.user_data.get('simulador_resultado')
    
    if not coords or not naves:
        mensaje = (
            "❌ No hay datos de simulación guardados.\n"
            "Usa el simulador primero."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        return
    
    # Obtener info del defensor
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
    if not info["ocupado"]:
        mensaje = "❌ El objetivo ya no está ocupado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        return
    
    defensor_id = info["propietario"]
    # 🔒 NOTA: simulador_luna_id se asigna desde misiones.py cuando el flujo lo requiere.
    # Si no está presente, es None y el ataque será a planeta.
    destino_luna_id = context.user_data.get('simulador_luna_id')
    
    # Verificar si el usuario tiene suficientes naves
    # 🔒 FIX: envolver import en try/except
    try:
        from misiones import obtener_flota_ubicacion, enviar_mision
    except ImportError as e:
        logger.error(f"❌ No se pudo importar misiones: {e}")
        mensaje = "❌ Error interno: módulo misiones no disponible."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        return
    
    flota = obtener_flota_ubicacion(user_id, None, universo_id)
    for nave, cant in naves.items():
        if flota.get(nave, 0) < cant:
            mensaje = (
                f"❌ No tienes suficientes {nave}.\n"
                f"Disponibles: {flota.get(nave, 0)}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
            return
    
    # Lanzar ataque real
    exito, resultado_envio = enviar_mision(
        user_id, "ataque", defensor_id, naves, coords, universo_id,
        destino_luna_id=destino_luna_id
    )
    
    # Limpiar datos de simulación
    limpiar_modo_simulacion(context)
    
    if exito:
        mision_id, mision_data = resultado_envio
        try:
            from misiones import mostrar_confirmacion_mision
            await mostrar_confirmacion_mision(query, mision_data, "ataque", naves)
        except ImportError:
            mensaje = (
                f"✅ <b>ATAQUE ENVIADO</b>\n\n"
                f"🎯 Misión #{mision_id}\n"
                f"📍 Destino: {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}\n"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
    else:
        mensaje = f"❌ Error al enviar el ataque:\n{resultado_envio}"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")


# ================= 🔄 REPETIR SIMULACIÓN =================

@requiere_login
async def repetir_simulacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔄 Repite la simulación con las mismas coordenadas.
    """
    query = update.callback_query
    await safe_answer(query)
    
    coords = context.user_data.get('simulador_coords')
    if not coords:
        mensaje = "❌ No hay coordenadas guardadas."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        return
    
    # Activar modo simulación nuevamente
    context.user_data['modo_simulacion'] = True
    context.user_data['mision_coords_destino'] = coords
    
    # Limpiar selecciones anteriores
    context.user_data.pop('naves_seleccionadas', None)
    context.user_data.pop('simulador_naves', None)
    context.user_data.pop('simulador_resultado', None)
    
    # Restaurar destino en el contexto
    context.user_data['mision_tipo'] = "ataque"
    
    # Obtener info del defensor
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], get_current_universo())
    if info["ocupado"]:
        context.user_data['mision_destino_id'] = info["propietario"]
    
    # 🔒 FIX: envolver import en try/except
    try:
        from misiones import mostrar_seleccion_naves, ESTADO_SELECCION_NAVES
        await mostrar_seleccion_naves(update, context, edit_query=query)
        return ESTADO_SELECCION_NAVES
    except ImportError as e:
        logger.error(f"❌ No se pudo importar mostrar_seleccion_naves: {e}")
        mensaje = "❌ Error interno: no se pudo reiniciar la simulación."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/simulador.jpg")
        return


# ================= EXPORTAR =================

__all__ = [
    'iniciar_simulador',
    'simular_batalla',
    'mostrar_resultado_simulacion',
    'ataque_real_desde_simulador',
    'repetir_simulacion',
    'limpiar_modo_simulacion',
    'safe_answer',
]
