#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔐 SISTEMA DE AUTENTICACIÓN
- Registro de usuarios
- Inicio de sesión
- Gestión de sesiones
- Administradores globales
- Integración con sistema de mantenimiento por universo
- VERSIÓN DINÁMICA (desde config.py)
- Si ya tienes cuenta, no puedes crear otra
- 🔥 NUEVO: Eliminar usuario global (para borrar cuenta)
- 🔥 NUEVO: guardar_universo (para actualizar datos de universo)
- 🔥 NUEVO: universo_activo (para verificar si un universo está activo)
- 🔥 NUEVO: Botón "VER BANEADOS" (globales + por universo) y "UNIRSE AL GRUPO"
- 🔥 ACTUALIZADO: Detección de guerra combinada (clásica + avanzada)
- ✏️ NUEVO: Sistema de cambio de nombre de usuario (existe_username, actualizar_username)
- 📸 MODIFICADO: Todos los menús ahora muestran la imagen themas/loging.jpg
- 🔧 CORREGIDO: Separadores ajustados a 20 caracteres (emoji y línea larga)
- 🔥 MODIFICADO: Función enviar_menu_con_foto ahora acepta parámetro "imagen" personalizado
- ⚡ NUEVO: Sistema automático de file_id (aprendizaje + caché + detección de cambios)
"""

import os
import json
import hashlib
import secrets
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from config import ADMIN_USER_ID, DURACION_SESION_HORAS, RECURSOS_INICIALES, UNIVERSOS_DIR, VERSION
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo

# ================= CONSTANTES =================
DATA_DIR = "data"
SESIONES_FILE = os.path.join(DATA_DIR, "sesiones.json")
USUARIOS_GLOBAL_FILE = os.path.join(DATA_DIR, "usuarios_global.json")
AUTHORIZED_USERS_FILE = os.path.join(DATA_DIR, "authorized_users.json")
ADMINS_GLOBAL_FILE = os.path.join(DATA_DIR, "admins_globales.json")
CONFIG_GLOBAL_FILE = os.path.join(DATA_DIR, "config_global.json")

# Enlace al grupo oficial de la comunidad
GRUPO_LINK = "https://t.me/+FwdrSAJU5rA5Yzcx"

# Ruta de la imagen para todos los menús
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_MENU = os.path.join(BASE_DIR, "themas", "loging.jpg")

# Logger
logger = logging.getLogger(__name__)

# Estados
(
    SELECCION_ACCION,
    REGISTRO_USUARIO,
    REGISTRO_PASSWORD,
    REGISTRO_CONFIRMAR,
    REGISTRO_CODIGO_REFERIDO,
    LOGIN_USUARIO,
    LOGIN_PASSWORD,
    LISTAR_UNIVERSOS
) = range(8)


# ================= SISTEMA AUTOMÁTICO DE FILE_ID =================
#
# ¿Cómo funciona?
#   1. La primera vez que se muestra una imagen, se sube el archivo a Telegram.
#   2. Telegram devuelve un "file_id" único para esa imagen.
#   3. Guardamos el file_id en themas_file_ids.json junto con mtime y size del archivo.
#   4. Las siguientes veces, en vez de subir la imagen, enviamos solo el file_id.
#      → Telegram la tiene cacheada y la envía INSTANTÁNEAMENTE.
#   5. Si modificas una imagen en themas/, el bot detecta el cambio (mtime/size distinto)
#      y regenera el file_id automáticamente.
#
# Estructura de themas_file_ids.json:
# {
#   "defensa.jpg": {
#       "file_id": "AgACAgEAAxkBAAIC...",
#       "mtime": 1726153200.0,
#       "size": 51234
#   },
#   ...
# }
# ================================================================

FILE_IDS_PATH = BASE_DIR / "data" / "themas_file_ids.json"


def _asegurar_carpeta_data():
    """📁 Asegura que la carpeta data/ exista"""
    try:
        os.makedirs(BASE_DIR / "data", exist_ok=True)
    except Exception as e:
        logger.error(f"❌ Error creando carpeta data/: {e}")


def cargar_file_ids() -> dict:
    """📂 Carga el catálogo de file_id desde data/themas_file_ids.json"""
    try:
        if FILE_IDS_PATH.exists():
            with open(FILE_IDS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"❌ Error cargando file_ids: {e}")
    return {}


def guardar_file_ids():
    """💾 Guarda el catálogo de file_id en data/themas_file_ids.json"""
    try:
        _asegurar_carpeta_data()
        with open(FILE_IDS_PATH, "w", encoding="utf-8") as f:
            json.dump(FILE_IDS, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"❌ Error guardando file_ids: {e}")


def _obtener_info_archivo(ruta: str) -> dict:
    """📊 Obtiene mtime y size de un archivo (para detectar cambios)"""
    try:
        stat = os.stat(ruta)
        return {"mtime": stat.st_mtime, "size": stat.st_size}
    except Exception:
        return {"mtime": 0, "size": 0}


def _file_id_es_valido(nombre: str, ruta: str) -> bool:
    """
    🔍 Verifica si el file_id guardado sigue siendo válido.
    Es válido si:
      - Existe un file_id guardado con la estructura nueva
      - La fecha de modificación del archivo NO cambió
      - El tamaño del archivo NO cambió
    """
    if nombre not in FILE_IDS:
        return False

    info = FILE_IDS[nombre]

    # Compatibilidad con formato antiguo (string directo)
    if not isinstance(info, dict):
        return True

    file_id = info.get("file_id")
    if not file_id:
        return False

    # Comparar con el archivo actual (si existe)
    if os.path.exists(ruta):
        actual = _obtener_info_archivo(ruta)
        if info.get("mtime") != actual["mtime"] or info.get("size") != actual["size"]:
            logger.info(f"🔄 Imagen modificada detectada: {nombre} — Regenerando file_id")
            return False

    return True


# Cargar catálogo al iniciar el módulo
FILE_IDS = cargar_file_ids()
if FILE_IDS:
    logger.info(f"📸 Catálogo de file_id cargado: {len(FILE_IDS)} imágenes")
else:
    logger.info("📸 Catálogo de file_id vacío — Se aprenderán automáticamente al usarlos")


async def _enviar_solo_texto(update: Update, texto: str, keyboard: list, parse_mode: str = "HTML"):
    """📝 Fallback: envía solo texto (cuando no hay imagen disponible)"""
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    try:
        if update.callback_query:
            try:
                await update.callback_query.message.delete()
            except Exception:
                pass
            await update.callback_query.message.reply_text(
                text=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )
        else:
            await update.message.reply_text(
                text=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )
    except Exception as e:
        logger.error(f"❌ Error enviando solo texto: {e}")


# ================= FUNCIÓN AUXILIAR PARA ENVIAR MENÚS CON FOTO =================

async def enviar_menu_con_foto(update: Update, texto: str, keyboard: list, parse_mode: str = "HTML", imagen: str = None):
    """
    📸 Envía un mensaje con foto, caption y botones.

    ✅ SISTEMA AUTOMÁTICO DE FILE_ID:
      - Primera vez: sube la imagen, guarda el file_id
      - Siguientes veces: usa el file_id (INSTANTÁNEO ~0.2s)
      - Si modificas la imagen: detecta cambio y regenera el file_id
      - Todo funciona SIN intervención manual

    Args:
        update: El objeto Update de Telegram
        texto: El texto a mostrar como caption
        keyboard: Lista de botones (lista de listas de InlineKeyboardButton)
        parse_mode: Modo de parseo (HTML o Markdown)
        imagen: Ruta de la imagen a usar (opcional, si no se especifica usa IMAGEN_MENU)
    """
    ruta_imagen = imagen or IMAGEN_MENU
    nombre_archivo = os.path.basename(ruta_imagen)

    # ¿Tenemos un file_id válido en caché?
    if _file_id_es_valido(nombre_archivo, ruta_imagen):
        info = FILE_IDS[nombre_archivo]
        file_id = info.get("file_id") if isinstance(info, dict) else info
        photo_param = file_id
        archivo_abierto = None
        usando_file_id = True
    else:
        # No hay file_id válido → usar archivo físico
        if not os.path.exists(ruta_imagen):
            logger.error(f"❌ Imagen no encontrada: {ruta_imagen}")
            await _enviar_solo_texto(update, texto, keyboard, parse_mode)
            return

        try:
            archivo_abierto = open(ruta_imagen, 'rb')
            photo_param = archivo_abierto
            usando_file_id = False
        except Exception as e:
            logger.error(f"❌ Error abriendo archivo {ruta_imagen}: {e}")
            await _enviar_solo_texto(update, texto, keyboard, parse_mode)
            return

    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None

    try:
        # Enviar el mensaje
        if update.callback_query:
            try:
                await update.callback_query.message.delete()
            except Exception:
                pass
            msg = await update.callback_query.message.reply_photo(
                photo=photo_param,
                caption=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )
        else:
            msg = await update.message.reply_photo(
                photo=photo_param,
                caption=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )

        # 🧠 AUTO-APRENDIZAJE: Si subimos el archivo físico, guardar el file_id
        if not usando_file_id and msg.photo and len(msg.photo) > 0:
            nuevo_file_id = msg.photo[-1].file_id
            info_archivo = _obtener_info_archivo(ruta_imagen)

            FILE_IDS[nombre_archivo] = {
                "file_id": nuevo_file_id,
                "mtime": info_archivo["mtime"],
                "size": info_archivo["size"]
            }
            guardar_file_ids()
            logger.info(f"📸 File_id aprendido: {nombre_archivo}")

    except Exception as e:
        error_str = str(e).lower()

        # Si el file_id es inválido/expirado, eliminarlo y reintentar con archivo
        if "wrong file identifier" in error_str or "wrong remote file" in error_str:
            logger.warning(f"⚠️ file_id inválido para {nombre_archivo} — Regenerando...")
            FILE_IDS.pop(nombre_archivo, None)
            guardar_file_ids()

            if os.path.exists(ruta_imagen):
                try:
                    with open(ruta_imagen, 'rb') as f:
                        if update.callback_query:
                            msg = await update.callback_query.message.reply_photo(
                                photo=f, caption=texto,
                                reply_markup=reply_markup, parse_mode=parse_mode
                            )
                        else:
                            msg = await update.message.reply_photo(
                                photo=f, caption=texto,
                                reply_markup=reply_markup, parse_mode=parse_mode
                            )

                    if msg.photo:
                        info_archivo = _obtener_info_archivo(ruta_imagen)
                        FILE_IDS[nombre_archivo] = {
                            "file_id": msg.photo[-1].file_id,
                            "mtime": info_archivo["mtime"],
                            "size": info_archivo["size"]
                        }
                        guardar_file_ids()
                    return
                except Exception as e2:
                    logger.error(f"❌ Error en reintento: {e2}")

            await _enviar_solo_texto(update, texto, keyboard, parse_mode)
        else:
            logger.error(f"❌ Error enviando menú con foto: {e}")
            await _enviar_solo_texto(update, texto, keyboard, parse_mode)

    finally:
        if archivo_abierto:
            try:
                archivo_abierto.close()
            except Exception:
                pass


# ================= FUNCIONES DE MANTENIMIENTO =================

def esta_en_mantenimiento() -> bool:
    try:
        from mantenimiento import cargar_mantenimiento_universos
        datos = cargar_mantenimiento_universos()
        return datos.get("global", False)
    except ImportError:
        return False
    except Exception:
        return False


def obtener_mensaje_mantenimiento() -> str:
    try:
        from mantenimiento import cargar_mantenimiento_universos
        datos = cargar_mantenimiento_universos()
        return datos.get("global_mensaje", "🔧 El servidor está en mantenimiento general.")
    except ImportError:
        return "🔧 El servidor está en mantenimiento. Por favor, espera unos minutos."
    except Exception:
        return "🔧 El servidor está en mantenimiento. Por favor, espera unos minutos."


def universo_en_mantenimiento(universo_id: int) -> tuple:
    if universo_id is None:
        return False, ""
    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ universo_en_mantenimiento: ID no válido '{universo_id}'")
        return False, ""
    try:
        from mantenimiento import universo_en_mantenimiento as check_universo
        return check_universo(uid)
    except ImportError:
        return False, ""
    except Exception:
        return False, ""


def obtener_estado_universos_login(universos: list) -> str:
    try:
        from mantenimiento import obtener_estado_universos_para_login
        return obtener_estado_universos_para_login(universos)
    except ImportError:
        return ""
    except Exception:
        return ""


# ================= FUNCIONES DE BANEO =================

def esta_baneado(user_id: int, universo_id: int = None) -> Tuple[bool, Optional[dict], str]:
    try:
        from baneo import esta_baneado as baneo_check
        return baneo_check(user_id, universo_id)
    except ImportError:
        return False, None, None


async def mostrar_pantalla_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE, baneado: bool, datos: dict, tipo: str, universo_id: int = None):
    if not baneado:
        return False

    motivo = datos.get("motivo", "Sin motivo")
    expira = datos.get("expira")

    if expira == -1:
        texto_duracion = "PERMANENTE"
    else:
        try:
            expira_date = datetime.fromisoformat(expira)
            dias = (expira_date - datetime.now()).days
            if dias > 0:
                texto_duracion = f"{dias} días"
            else:
                horas = (expira_date - datetime.now()).seconds // 3600
                texto_duracion = f"{horas} horas"
        except:
            texto_duracion = "desconocida"

    tipo_texto = "GLOBAL" if tipo == "global" else "EN ESTE UNIVERSO"

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🚫 <b>ACCESO DENEGADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Has sido baneado {tipo_texto}.\n\n"
        f"📝 Motivo: {motivo}\n"
        f"⏱️ Duración: {texto_duracion}\n\n"
        f"<i>No puedes acceder al bot durante este período.</i>\n"
        f"<i>Contacta con un administrador si crees que es un error.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("🔄 INTENTAR DE NUEVO", callback_data="start")]]

    await enviar_menu_con_foto(update, texto, keyboard, "HTML")

    return True


# ================= FUNCIONES DE ADMINISTRADORES GLOBALES =================

def cargar_admins_globales() -> list:
    admins = load_json(ADMINS_GLOBAL_FILE, {"admins": []})
    return admins.get("admins", [])


def guardar_admins_globales(admins: list) -> bool:
    return save_json(ADMINS_GLOBAL_FILE, {"admins": admins})


def es_admin_global(telegram_id: int) -> bool:
    if telegram_id == ADMIN_USER_ID:
        return True
    admins = cargar_admins_globales()
    for admin in admins:
        if admin.get("telegram_id") == telegram_id:
            return True
    return False


def agregar_admin_global(telegram_id: int, nombre: str, rol: str = "admin") -> bool:
    admins = cargar_admins_globales()
    for admin in admins:
        if admin.get("telegram_id") == telegram_id:
            return False
    admins.append({
        "telegram_id": telegram_id,
        "nombre": nombre,
        "rol": rol,
        "fecha_asignacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    return guardar_admins_globales(admins)


def remover_admin_global(telegram_id: int) -> bool:
    admins = cargar_admins_globales()
    nuevos_admins = [a for a in admins if a.get("telegram_id") != telegram_id]
    if len(nuevos_admins) == len(admins):
        return False
    return guardar_admins_globales(nuevos_admins)


# ================= FUNCIONES DE USUARIO =================

# v7.33: PBKDF2 (210k iteraciones) vía seguridad.py; verify soporta
# el formato antiguo sha256$salt para las cuentas existentes.
try:
    from seguridad import (
        hash_password as _hash_seguro,
        verify_password as _verify_seguro,
        necesita_rehash, permitir, auditoria, limpiar_entrada,
        validar_nick,
    )
except Exception:                                    # arranque mínimo
    _hash_seguro = None
    _verify_seguro = None
    necesita_rehash = lambda h: False                # noqa: E731
    permitir = lambda *a, **k: True                  # noqa: E731
    auditoria = lambda *a, **k: None                 # noqa: E731
    limpiar_entrada = lambda s, m=200: str(s or "")[:m]   # noqa: E731
    validar_nick = lambda s: (True, limpiar_entrada(s, 20), "")    # noqa: E731


def hash_password(password: str) -> str:
    if _hash_seguro is not None:
        return _hash_seguro(password)
    salt = secrets.token_hex(16)
    hash_obj = hashlib.sha256((salt + password).encode())
    return f"{salt}${hash_obj.hexdigest()}"


def verify_password(password: str, hashed: str) -> bool:
    if _verify_seguro is not None:
        return _verify_seguro(password, hashed)
    try:
        salt, hash_value = hashed.split("$")
        hash_obj = hashlib.sha256((salt + password).encode())
        return hash_obj.hexdigest() == hash_value
    except Exception:
        return False


def obtener_usuario_global(telegram_id: int) -> dict:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    return data.get(str(telegram_id), {})


def guardar_usuario_global(telegram_id: int, datos: dict) -> bool:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    data[str(telegram_id)] = datos
    return save_json(USUARIOS_GLOBAL_FILE, data)


def registrar_usuario_global(telegram_id: int, username: str, password: str) -> Tuple[bool, str]:
    # v7.33 — seguridad: nick saneado/validado + anti-flood + auditoría
    if not permitir(telegram_id, "registro", 3, 300):
        auditoria(telegram_id, "registro_rate_limited", str(username)[:60])
        return False, "⏳ Demasiados intentos de registro. Espera unos minutos."
    ok_nick, username, motivo = validar_nick(username) if False else (True, username, "")
    try:
        ok_nick, username, motivo = validar_nick(username)
    except Exception:
        ok_nick, username, motivo = True, limpiar_entrada(username, 20), ""
    if not ok_nick:
        return False, f"❌ {motivo}"
    if not isinstance(password, str) or len(password) < 4:
        return False, "❌ La contraseña debe tener al menos 4 caracteres."

    data = load_json(USUARIOS_GLOBAL_FILE, {})

    if str(telegram_id) in data:
        return False, "❌ Ya estás registrado."

    for uid, info in data.items():
        if info.get("username", "").lower() == username.lower():
            return False, "❌ El nombre de usuario ya existe."

    data[str(telegram_id)] = {
        "telegram_id": telegram_id,
        "username": username,
        "password_hash": hash_password(password),
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "universos": []
    }

    if save_json(USUARIOS_GLOBAL_FILE, data):
        auditoria(telegram_id, "registro", f"nick={username}")
        return True, f"✅ Usuario '{username}' registrado correctamente."
    return False, "❌ Error al guardar."


def login_usuario_global(telegram_id: int, username: str, password: str) -> Tuple[bool, str, Optional[dict]]:
    data = load_json(USUARIOS_GLOBAL_FILE, {})

    usuario = None
    for uid, info in data.items():
        if info.get("username", "").lower() == username.lower():
            usuario = info.copy()
            usuario["telegram_id_int"] = int(uid)
            break

    if not usuario:
        return False, "❌ Usuario o contraseña incorrectos.", None

    # v7.33 — seguridad: máximo 5 intentos de sesión por minuto por cuenta
    if not permitir(telegram_id, "login", 5, 60):
        auditoria(telegram_id, "login_rate_limited", str(username)[:60])
        return False, "⏳ Demasiados intentos de inicio de sesión. Espera un minuto.", None

    if not verify_password(password, usuario.get("password_hash", "")):
        auditoria(telegram_id, "login_fallido", str(username)[:60])
        return False, "❌ Usuario o contraseña incorrectos.", None

    # v7.33 — re-hash transparente: los hashes sha256 antiguos se suben a
    # PBKDF2 la primera vez que la cuenta inicia sesión correctamente.
    try:
        if necesita_rehash(usuario.get("password_hash", "")):
            nuevo_hash = hash_password(password)
            data_completa = load_json(USUARIOS_GLOBAL_FILE, {})
            if str(usuario.get("telegram_id_int")) in data_completa:
                data_completa[str(usuario.get("telegram_id_int"))]["password_hash"] = nuevo_hash
                save_json(USUARIOS_GLOBAL_FILE, data_completa)
                auditoria(telegram_id, "password_rehash", "sha256 → pbkdf2")
    except Exception:
        pass

    auditoria(telegram_id, "login_ok", str(username)[:60])
    return True, f"✅ Bienvenido {usuario['username']}!", usuario


def usuario_tiene_cuenta_en_universo(telegram_id: int, universo_id: int) -> bool:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    usuario = data.get(str(telegram_id), {})
    return universo_id in usuario.get("universos", [])


def agregar_universo_a_usuario(telegram_id: int, universo_id: int) -> bool:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    usuario = data.get(str(telegram_id), {})

    if universo_id not in usuario.get("universos", []):
        universos = usuario.get("universos", [])
        universos.append(universo_id)
        usuario["universos"] = universos
        data[str(telegram_id)] = usuario
        return save_json(USUARIOS_GLOBAL_FILE, data)

    return False


# ================= FUNCIONES DE SESIÓN =================

def guardar_sesion(telegram_id: int, universo_id: int, username: str) -> bool:
    sesiones = load_json(SESIONES_FILE, {})

    ahora = datetime.now()
    expira = ahora + timedelta(hours=DURACION_SESION_HORAS)

    sesiones[str(telegram_id)] = {
        "universo_id": universo_id,
        "username": username,
        "inicio": ahora.isoformat(),
        "expira": expira.isoformat(),
        "activa": True
    }

    return save_json(SESIONES_FILE, sesiones)


def obtener_sesion(telegram_id: int) -> Optional[dict]:
    sesiones = load_json(SESIONES_FILE, {})

    sesion = sesiones.get(str(telegram_id))
    if not sesion or not sesion.get("activa", False):
        return None

    expira_str = sesion.get("expira")
    if expira_str:
        try:
            expira = datetime.fromisoformat(expira_str)
            if datetime.now() > expira:
                sesion["activa"] = False
                save_json(SESIONES_FILE, sesiones)
                return None
        except Exception:
            pass

    return sesion


def cerrar_sesion(telegram_id: int) -> bool:
    sesiones = load_json(SESIONES_FILE, {})
    if str(telegram_id) in sesiones:
        sesiones[str(telegram_id)]["activa"] = False
        return save_json(SESIONES_FILE, sesiones)
    return False


# ================= 🔥 FUNCIONES DE DETECCIÓN DE GUERRA COMBINADA =================

def hay_guerra_activa_universo(universo_id: int) -> Optional[bool]:
    """
    Verifica si hay guerra activa en un universo, combinando:
    - Sistema clásico (sistema_misiones)
    - Sistema avanzado (guerra.py)
    Retorna True si hay guerra en cualquiera de los dos.
    Retorna False si no hay guerra en ninguno.
    Retorna None si no se puede determinar (ningún sistema disponible).
    """
    try:
        from guerra import hay_guerra_activa
        if hay_guerra_activa(universo_id):
            logger.info(f"⚔️ Guerra avanzada detectada en universo {universo_id}")
            return True
    except (ImportError, AttributeError) as e:
        logger.debug(f"No se pudo importar guerra.hay_guerra_activa: {e}")
    except Exception as e:
        logger.error(f"Error en guerra.hay_guerra_activa: {e}")

    try:
        from sistema_misiones import hay_guerra_activa as clasica_hay_guerra
        resultado = clasica_hay_guerra(universo_id)
        if resultado:
            logger.info(f"⚔️ Guerra clásica detectada en universo {universo_id}")
        return resultado
    except (ImportError, AttributeError) as e:
        logger.debug(f"No se pudo importar sistema_misiones.hay_guerra_activa: {e}")
    except Exception as e:
        logger.error(f"Error en sistema_misiones.hay_guerra_activa: {e}")

    logger.warning(f"⚠️ No se pudo determinar estado de guerra en universo {universo_id}")
    return None


# ================= FUNCIONES DE UNIVERSOS =================

def calcular_dias_universo(fecha_creacion_str: str) -> int:
    try:
        fecha_creacion = datetime.strptime(fecha_creacion_str, "%Y-%m-%d %H:%M:%S")
        delta = datetime.now() - fecha_creacion
        return delta.days
    except Exception:
        return 0


def obtener_universos() -> list:
    universos = []

    if not os.path.exists(UNIVERSOS_DIR):
        logger.warning(f"⚠️ El directorio {UNIVERSOS_DIR} no existe, creando...")
        try:
            os.makedirs(UNIVERSOS_DIR, exist_ok=True)
        except Exception as e:
            logger.error(f"❌ Error creando {UNIVERSOS_DIR}: {e}")
            return universos

    for folder in os.listdir(UNIVERSOS_DIR):
        if folder.startswith("universo_"):
            try:
                universo_id = int(folder.split("_")[1])
            except ValueError:
                logger.warning(f"⚠️ Carpeta con nombre no numérico en UNIVERSOS_DIR: {folder}, ignorando.")
                continue

            config_file = os.path.join(UNIVERSOS_DIR, folder, "config_universo.json")

            if os.path.exists(config_file):
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                except Exception as e:
                    logger.error(f"❌ Error leyendo {config_file}: {e}")
                    continue

                usuarios_file = os.path.join(UNIVERSOS_DIR, folder, "data", "usuarios.json")
                poblacion = 0
                if os.path.exists(usuarios_file):
                    try:
                        with open(usuarios_file, 'r', encoding='utf-8') as f:
                            usuarios_data = json.load(f)
                            poblacion = len(usuarios_data)
                    except Exception:
                        pass

                en_mantenimiento, _ = universo_en_mantenimiento(universo_id)

                fecha_creacion = config.get("fecha_creacion")
                if not config.get("activo", True):
                    dias_universo = 0
                else:
                    dias_universo = calcular_dias_universo(fecha_creacion) if fecha_creacion else 0

                guerra_activa = hay_guerra_activa_universo(universo_id)

                universos.append({
                    "id": universo_id,
                    "nombre": config.get("nombre", f"Universo {universo_id}"),
                    "poblacion": poblacion,
                    "activo": config.get("activo", True),
                    "estado": "mantenimiento" if en_mantenimiento else ("activo" if config.get("activo", True) else "inactivo"),
                    "dias_universo": dias_universo,
                    "guerra_activa": guerra_activa
                })
            else:
                logger.warning(f"⚠️ No se encontró config_universo.json en {folder}")

    return sorted(universos, key=lambda x: x["id"])


def obtener_universos_destacados(limite: int = 2) -> list:
    universos = obtener_universos()
    universos_ordenados = sorted(universos, key=lambda x: x.get("poblacion", 0), reverse=True)
    return universos_ordenados[:limite]


def obtener_universo(universo_id: int) -> Optional[dict]:
    if universo_id is None:
        return None
    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ obtener_universo: ID no válido '{universo_id}'")
        return None
    universos = obtener_universos()
    for u in universos:
        if u.get("id") == uid:
            return u
    return None


def universo_activo(universo_id: int) -> bool:
    if universo_id is None:
        return False
    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ universo_activo: ID no válido '{universo_id}'")
        return False

    universos = obtener_universos()
    for u in universos:
        if u.get("id") == uid:
            return u.get("activo", True) and u.get("estado") != "mantenimiento"
    return False


def guardar_universo(universo_id: int, datos: dict) -> bool:
    if universo_id is None:
        logger.error("❌ guardar_universo: universo_id es None")
        return False

    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ guardar_universo: ID no válido '{universo_id}'")
        return False

    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{uid}")
    config_file = os.path.join(universo_path, "config_universo.json")

    if not os.path.exists(config_file):
        logger.error(f"❌ Archivo de configuración del universo {uid} no encontrado.")
        return False

    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)

        for key, value in datos.items():
            if key in ["nombre", "activo", "estado"]:
                config[key] = value

        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

        logger.info(f"✅ Universo {uid} actualizado: {datos}")
        return True
    except Exception as e:
        logger.error(f"❌ Error guardando universo {uid}: {e}")
        return False


# ================= FUNCIONES DE INICIALIZACIÓN =================

def inicializar_universo_si_no_existe(universo_id: int, nombre: str = None) -> bool:
    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ inicializar_universo_si_no_existe: ID no válido '{universo_id}'")
        return False

    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{uid}")
    data_path = os.path.join(universo_path, "data")

    if os.path.exists(universo_path):
        config_file = os.path.join(universo_path, "config_universo.json")
        if not os.path.exists(config_file):
            logger.info(f"ℹ️ Universo {uid} existe pero falta config_universo.json, creándolo...")
            config = {
                "id": uid,
                "nombre": nombre or f"Universo {uid}",
                "activo": True,
                "estado": "activo",
                "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "galaxias": 9,
                "sistemas_por_galaxia": 499,
                "posiciones_por_sistema": 15
            }
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.info(f"📝 Creado config_universo.json para universo {uid}")
        return True

    try:
        os.makedirs(data_path, exist_ok=True)
        logger.info(f"📁 Creada carpeta: {data_path}")

        config = {
            "id": uid,
            "nombre": nombre or f"Universo {uid}",
            "activo": True,
            "estado": "activo",
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "galaxias": 9,
            "sistemas_por_galaxia": 499,
            "posiciones_por_sistema": 15
        }

        with open(os.path.join(universo_path, "config_universo.json"), 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        logger.info(f"📝 Creado config_universo.json para universo {uid}")

        archivos_base = ["usuarios.json", "recursos.json", "minas.json", "edificios_usuario.json"]
        for archivo in archivos_base:
            ruta = os.path.join(data_path, archivo)
            if not os.path.exists(ruta):
                with open(ruta, 'w', encoding='utf-8') as f:
                    json.dump({}, f, indent=2)

        return True
    except Exception as e:
        logger.error(f"❌ Error inicializando universo {uid}: {e}")
        return False


def inicializar_usuario_en_universo(telegram_id: int, universo_id: int, username: str) -> bool:
    try:
        uid = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ inicializar_usuario_en_universo: ID no válido '{universo_id}'")
        return False

    baneado, datos_baneo, tipo_baneo = esta_baneado(telegram_id, uid)
    if baneado:
        logger.warning(f"Usuario {telegram_id} bloqueado (baneo {tipo_baneo}) para universo {uid}")
        return False

    en_mantenimiento, mensaje = universo_en_mantenimiento(uid)
    if en_mantenimiento:
        logger.warning(f"Usuario {telegram_id} no puede entrar al universo {uid} porque está en mantenimiento: {mensaje}")
        return False

    try:
        usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{uid}", "data", "usuarios.json")
        usuarios = load_json(usuarios_file, {})

        if str(telegram_id) not in usuarios:
            usuarios[str(telegram_id)] = {
                "user_id": telegram_id,
                "fecha_ingreso": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            save_json(usuarios_file, usuarios)

        recursos_file = os.path.join(UNIVERSOS_DIR, f"universo_{uid}", "data", "recursos.json")
        recursos = load_json(recursos_file, {})

        if str(telegram_id) not in recursos:
            recursos[str(telegram_id)] = RECURSOS_INICIALES.copy()
            save_json(recursos_file, recursos)

        minas_file = os.path.join(UNIVERSOS_DIR, f"universo_{uid}", "data", "minas.json")
        minas = load_json(minas_file, {})

        if str(telegram_id) not in minas:
            minas[str(telegram_id)] = {"metal": 0, "cristal": 0, "deuterio": 0}
            save_json(minas_file, minas)

        agregar_universo_a_usuario(telegram_id, uid)

        try:
            from galaxia import inicializar_planeta_principal
            inicializar_planeta_principal(telegram_id, username, uid)
            logger.info(f"🌍 Planeta principal asignado a {telegram_id} en universo {uid}")
        except ImportError:
            logger.warning("⚠️ galaxia.py no encontrado, no se asignó planeta principal.")
        except Exception as e:
            logger.error(f"❌ Error asignando planeta principal: {e}")

        return True
    except Exception as e:
        logger.error(f"Error inicializando usuario {telegram_id} en universo {uid}: {e}")
        return False


def eliminar_usuario_global(telegram_id: int) -> bool:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    if str(telegram_id) in data:
        del data[str(telegram_id)]
        return save_json(USUARIOS_GLOBAL_FILE, data)
    return False


def existe_username(username: str, excluir_user_id: int = None) -> bool:
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    username_lower = username.lower()
    for uid, info in data.items():
        if excluir_user_id is not None and int(uid) == excluir_user_id:
            continue
        if info.get("username", "").lower() == username_lower:
            return True
    return False


def actualizar_username(telegram_id: int, nuevo_username: str) -> bool:
    usuario = obtener_usuario_global(telegram_id)
    if not usuario:
        return False
    usuario["username"] = nuevo_username
    if not guardar_usuario_global(telegram_id, usuario):
        return False

    sesion = obtener_sesion(telegram_id)
    if sesion:
        sesion["username"] = nuevo_username
        sesiones = load_json(SESIONES_FILE, {})
        sesiones[str(telegram_id)] = sesion
        save_json(SESIONES_FILE, sesiones)

    return True


# ================= 🚫 FUNCIONES PARA VER BANEADOS (PÚBLICO) =================

async def ver_baneados_publicos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from baneo import obtener_lista_baneados_globales, obtener_lista_baneados_universo

    query = update.callback_query
    await query.answer()

    telegram_id = query.from_user.id

    baneados_global = obtener_lista_baneados_globales()

    sesion = obtener_sesion(telegram_id)
    universo_id = None
    if sesion:
        universo_id = sesion.get("universo_id")
        if universo_id is not None:
            try:
                universo_id = int(universo_id)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ ver_baneados_publicos: sesión con universo_id inválido '{universo_id}', ignorando.")
                universo_id = None

    baneados_universo = []
    if universo_id:
        baneados_universo = obtener_lista_baneados_universo(universo_id)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚫 <b>USUARIOS BANEADOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    if baneados_global:
        mensaje += f"🌍 <b>BANEOS GLOBALES:</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
        for b in baneados_global:
            expira = b.get("expira")
            if expira == -1:
                expira_txt = "🔴 PERMANENTE"
            else:
                try:
                    expira_date = datetime.fromisoformat(expira)
                    dias = (expira_date - datetime.now()).days
                    if dias > 0:
                        expira_txt = f"⏳ {dias} día{'s' if dias>1 else ''}"
                    else:
                        horas = (expira_date - datetime.now()).seconds // 3600
                        expira_txt = f"⏳ {horas} hora{'s' if horas>1 else ''}"
                except:
                    expira_txt = "⏳ ?"
            mensaje += f"👤 <b>{b['username']}</b>\n"
            mensaje += f"   📝 Motivo: {b['motivo']}\n"
            mensaje += f"   ⏱️ {expira_txt}\n"
            mensaje += f"   👑 Admin: {b['admin']}\n\n"
    else:
        mensaje += "🌍 <b>BANEOS GLOBALES:</b> 📭 Ninguno\n\n"

    if universo_id:
        if baneados_universo:
            universo = obtener_universo(universo_id)
            nombre_universo = universo.get("nombre", f"Universo {universo_id}") if universo else f"Universo {universo_id}"

            mensaje += f"🌌 <b>BANEOS EN {nombre_universo.upper()}:</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            for b in baneados_universo:
                expira = b.get("expira")
                if expira == -1:
                    expira_txt = "🔴 PERMANENTE"
                else:
                    try:
                        expira_date = datetime.fromisoformat(expira)
                        dias = (expira_date - datetime.now()).days
                        if dias > 0:
                            expira_txt = f"⏳ {dias} día{'s' if dias>1 else ''}"
                        else:
                            horas = (expira_date - datetime.now()).seconds // 3600
                            expira_txt = f"⏳ {horas} hora{'s' if horas>1 else ''}"
                    except:
                        expira_txt = "⏳ ?"
                mensaje += f"👤 <b>{b['username']}</b>\n"
                mensaje += f"   📝 Motivo: {b['motivo']}\n"
                mensaje += f"   ⏱️ {expira_txt}\n"
                mensaje += f"   👑 Admin: {b['admin']}\n\n"
        else:
            universo = obtener_universo(universo_id)
            nombre_universo = universo.get("nombre", f"Universo {universo_id}") if universo else f"Universo {universo_id}"
            mensaje += f"🌌 <b>BANEOS EN {nombre_universo.upper()}:</b> 📭 Ninguno\n\n"
    else:
        mensaje += "💡 <i>Inicia sesión para ver los baneos de tu universo.</i>\n\n"

    mensaje += f"🌀 ──────────────── 🌀"

    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="start")]]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")


async def unirse_grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💬 <b>UNIRSE AL GRUPO OFICIAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"¡Únete a nuestra comunidad de Ultimate Xnova!\n\n"
        f"🔗 <a href='{GRUPO_LINK}'>Haz clic aquí para unirte al grupo</a>\n\n"
        f"En el grupo encontrarás:\n"
        f"• Novedades y anuncios\n"
        f"• Soporte y ayuda\n"
        f"• Estrategias y alianzas\n"
        f"• ¡Eventos y concursos!\n\n"
        f"¡Te esperamos! 🚀\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="start")]]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")


# ================= HANDLERS DE TELEGRAM =================

async def mostrar_pantalla_mantenimiento(update: Update, context: ContextTypes.DEFAULT_TYPE, mensaje_extra: str = "", universo_id: int = None):
    if universo_id is not None:
        try:
            uid = int(universo_id)
            en_mantenimiento, mensaje_mantenimiento = universo_en_mantenimiento(uid)
            if not en_mantenimiento:
                mensaje_mantenimiento = obtener_mensaje_mantenimiento()
        except (ValueError, TypeError):
            mensaje_mantenimiento = obtener_mensaje_mantenimiento()
    else:
        mensaje_mantenimiento = obtener_mensaje_mantenimiento()

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔧 <b>MANTENIMIENTO ACTIVO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"{mensaje_mantenimiento}\n\n"
        f"{mensaje_extra}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏱️ <b>ESTIMADO:</b> Unos minutos\n"
        f"👑 <b>SOLO ADMINS:</b> Pueden acceder\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>Espera hasta que se restablezca el servicio.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("🔄 INTENTAR DE NUEVO", callback_data="start")]]

    await enviar_menu_con_foto(update, texto, keyboard, "HTML")


async def start_auth_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    telegram_id = user.id
    first_name = user.first_name or "Comandante"

    logger.info(f"🚀 START - Usuario: {first_name} (ID: {telegram_id})")

    if esta_en_mantenimiento() and not es_admin_global(telegram_id):
        await mostrar_pantalla_mantenimiento(update, context)
        return

    if es_admin_global(telegram_id):
        sesion = obtener_sesion(telegram_id)
        if sesion:
            universo_id = sesion.get("universo_id")
            if universo_id is None or str(universo_id).lower() == "none":
                universo_id = 1
            else:
                try:
                    universo_id = int(universo_id)
                except (ValueError, TypeError):
                    logger.warning(f"⚠️ Admin {telegram_id} tiene universo_id inválido en sesión: {universo_id}. Usando 1.")
                    universo_id = 1
            username = sesion.get("username", first_name)
            en_mantenimiento, _ = universo_en_mantenimiento(universo_id)
            if en_mantenimiento:
                logger.info(f"👑 Admin {telegram_id} accediendo a universo {universo_id} en mantenimiento")

            set_current_universo(universo_id)
            context.user_data['universo_id'] = universo_id

            from menus import menu_principal
            await menu_principal(update, context, universo_id, telegram_id, username)
            return

        universo_id = 1
        inicializar_usuario_en_universo(telegram_id, universo_id, first_name)
        guardar_sesion(telegram_id, universo_id, first_name)

        set_current_universo(universo_id)
        context.user_data['universo_id'] = universo_id

        from menus import menu_principal
        await menu_principal(update, context, universo_id, telegram_id, first_name)
        return

    sesion = obtener_sesion(telegram_id)
    if sesion:
        universo_id = sesion.get("universo_id")
        if universo_id is None or str(universo_id).lower() == "none":
            universo_id = 1
        else:
            try:
                universo_id = int(universo_id)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ Usuario {telegram_id} tiene universo_id inválido en sesión: {universo_id}. Usando 1.")
                universo_id = 1
        username = sesion.get("username", first_name)

        baneado, datos_baneo, tipo_baneo = esta_baneado(telegram_id, universo_id)
        if baneado:
            cerrar_sesion(telegram_id)
            context.user_data.clear()
            await mostrar_pantalla_baneo(update, context, baneado, datos_baneo, tipo_baneo, universo_id)
            return

        en_mantenimiento, mensaje = universo_en_mantenimiento(universo_id)
        if en_mantenimiento:
            cerrar_sesion(telegram_id)
            context.user_data.clear()
            await mostrar_pantalla_mantenimiento(update, context, universo_id=universo_id)
            return

        set_current_universo(universo_id)
        context.user_data['universo_id'] = universo_id

        from menus import menu_principal
        await menu_principal(update, context, universo_id, telegram_id, username)
        return

    # ========== PANTALLA DE BIENVENIDA CON FOTO ==========
    from mantenimiento import obtener_universos_en_mantenimiento, obtener_mensaje_mantenimiento_universo
    from noticia import obtener_noticia_activa, formatear_noticia_para_menu

    universos_mantenimiento = obtener_universos_en_mantenimiento()

    noticia_texto = ""
    if not universos_mantenimiento:
        noticia_global = obtener_noticia_activa(None)
        if noticia_global and noticia_global.get("activa"):
            noticia_texto = formatear_noticia_para_menu(noticia_global, None)

    universos_destacados = obtener_universos_destacados(2)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 <b>ULTIMATE XNOVA {VERSION}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    if noticia_texto:
        mensaje += f"{noticia_texto}\n"

    mensaje += (
        f"✨ ¡Bienvenido, {first_name}!\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌍 <b>UNIVERSOS DESTACADOS:</b>\n\n"
    )

    for u in universos_destacados:
        if u.get("estado") == "mantenimiento":
            estado_icono = "🔧"
            estado_texto = "MANTENIMIENTO"
        elif u.get("activo", True):
            estado_icono = "🟢"
            estado_texto = "ACTIVO"
        else:
            estado_icono = "🔒"
            estado_texto = "CERRADO"

        dias = u.get("dias_universo", 0)
        dias_texto = f"{dias} día{'s' if dias != 1 else ''}"

        guerra = u.get("guerra_activa")
        if guerra is True:
            guerra_icono = "⚔️"
            guerra_texto = "War Activa"
        elif guerra is False:
            guerra_icono = "🕊️"
            guerra_texto = "War Inactiva"
        else:
            guerra_icono = "❓"
            guerra_texto = "War Desconocida"

        mensaje += (
            f"┌ {estado_icono} <b>{u['nombre']}</b>\n"
            f"├ 👥 {u.get('poblacion', 0)} usuarios\n"
            f"├ 🗓️ {dias_texto}  {guerra_icono}\n"
            f"├ 🗓️ {guerra_texto} {guerra_icono}\n"
        )

        if u.get("id") in universos_mantenimiento:
            mensaje_admin = obtener_mensaje_mantenimiento_universo(u["id"])
            mensaje += f"└ ⚠️ UNIVERSO EN MANTENIMIENTO:\n"
            mensaje += f"   {mensaje_admin}\n\n"
        else:
            mensaje += f"└ {estado_texto}\n\n"

    estado_mantenimiento = obtener_estado_universos_login(universos_destacados)
    if estado_mantenimiento:
        mensaje += f"\n{estado_mantenimiento}\n"

    mensaje += (
        f"\n🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("🔐 INICIAR SESIÓN", callback_data="accion_login")],
        [InlineKeyboardButton("📝 CREAR CUENTA", callback_data="accion_registro")],
        [InlineKeyboardButton("🌍 LISTAR UNIVERSOS", callback_data="accion_listar")],
        [InlineKeyboardButton("🚫 VER BANEADOS", callback_data="ver_baneados")],
        [InlineKeyboardButton("💬 UNIRSE AL GRUPO", callback_data="unirse_grupo")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")

    return SELECCION_ACCION


async def seleccionar_accion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    accion = query.data.replace("accion_", "")

    if accion == "login":
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔐 <b>INICIAR SESIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📝 Escribe tu <b>NOMBRE DE USUARIO</b>:\n\n"
            f"<i>Escribe /cancelar para volver</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="start")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")
        return LOGIN_USUARIO

    elif accion == "registro":
        user_id = query.from_user.id
        usuario_existente = obtener_usuario_global(user_id)
        if usuario_existente:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📝 <b>CUENTA YA REGISTRADA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"✅ Ya tienes una cuenta en Ultimate Xnova.\n\n"
                f"Si deseas jugar, por favor inicia sesión.\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("🔐 INICIAR SESIÓN", callback_data="accion_login")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")
            return ConversationHandler.END
        else:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📝 <b>CREAR CUENTA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📝 Escribe tu <b>NOMBRE DE USUARIO</b>:\n"
                f"• Mínimo 3 caracteres\n"
                f"• Máximo 20 caracteres\n"
                f"• Solo letras, números y _\n\n"
                f"<i>Escribe /cancelar para volver</i>\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="start")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")
            return REGISTRO_USUARIO

    elif accion == "listar":
        return await listar_universos_handler(update, context)

    return SELECCION_ACCION


async def registro_recibir_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.message.text.strip()

    if len(username) < 3 or len(username) > 20:
        await update.message.reply_text("❌ El nombre debe tener entre 3 y 20 caracteres.\n\nEscribe otro nombre:")
        return REGISTRO_USUARIO

    if not username.replace("_", "").isalnum():
        await update.message.reply_text("❌ Solo letras, números y guión bajo.\n\nEscribe otro nombre:")
        return REGISTRO_USUARIO

    context.user_data['registro_username'] = username

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR CUENTA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: <b>{username}</b>\n\n"
        f"🔑 Escribe tu <b>CONTRASEÑA</b> (mínimo 4 caracteres):\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return REGISTRO_PASSWORD


async def registro_recibir_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text.strip()

    if len(password) < 4:
        await update.message.reply_text("❌ La contraseña debe tener al menos 4 caracteres.\n\nEscribe otra contraseña:")
        return REGISTRO_PASSWORD

    context.user_data['registro_password'] = password

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR CUENTA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: <b>{context.user_data['registro_username']}</b>\n"
        f"🔒 Contraseña: {'•' * len(password)}\n\n"
        f"📝 Escribe la <b>MISMA CONTRASEÑA</b> para confirmar:\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return REGISTRO_CONFIRMAR


async def registro_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    confirmacion = update.message.text.strip()
    password = context.user_data.get('registro_password')

    if confirmacion != password:
        await update.message.reply_text("❌ Las contraseñas no coinciden.\n\nEscribe nuevamente la contraseña:")
        return REGISTRO_CONFIRMAR

    telegram_id = update.effective_user.id
    username = context.user_data.get('registro_username')

    exito, mensaje = registrar_usuario_global(telegram_id, username, password)

    if not exito:
        keyboard = [[InlineKeyboardButton("🌍 VOLVER", callback_data="start")]]
        await enviar_menu_con_foto(update, f"❌ {mensaje}\n\nUsa /start para intentar de nuevo.", keyboard, "HTML")
        return ConversationHandler.END

    context.user_data['temp_username'] = username

    mensaje_codigo = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>¡CUENTA CREADA!</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: {username}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 <b>CÓDIGO DE REFERIDO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"¿Alguien te invitó?\n"
        f"Escribe su código de referido (o 0 si no tienes):\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="start")]]
    await enviar_menu_con_foto(update, mensaje_codigo, keyboard, "HTML")

    return REGISTRO_CODIGO_REFERIDO


async def registro_recibir_codigo_referido(update: Update, context: ContextTypes.DEFAULT_TYPE):
    codigo_override = context.user_data.pop('codigo_referido_override', None)
    if codigo_override is not None:
        codigo = codigo_override
    else:
        if not update.message:
            await update.effective_chat.send_message("❌ No se pudo obtener el código.")
            return ConversationHandler.END
        codigo = update.message.text.strip().upper()

    telegram_id = update.effective_user.id
    username = context.user_data.get('temp_username', f"Usuario_{telegram_id}")

    context.user_data['codigo_referido'] = codigo
    context.user_data['temp_username'] = username

    from referidos import registrar_referido
    exito, msg_ref, recompensa = registrar_referido(telegram_id, codigo, username)

    if not exito:
        keyboard = [
            [InlineKeyboardButton("🔄 REINTENTAR", callback_data="accion_registro")],
            [InlineKeyboardButton("⏩ SALTAR (sin referido)", callback_data="continuar_sin_referido")]
        ]
        if update.message:
            await update.message.reply_text(
                f"❌ {msg_ref}\n\n¿Qué deseas hacer?",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        else:
            await update.effective_chat.send_message(
                f"❌ {msg_ref}\n\n¿Qué deseas hacer?",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        return REGISTRO_CODIGO_REFERIDO

    if exito and codigo != "0":
        if update.message:
            await update.message.reply_text(
                f"✅ {msg_ref}\n💰 Has recibido 0.45 MO por registrarte!",
                parse_mode="HTML"
            )
        else:
            await update.effective_chat.send_message(
                f"✅ {msg_ref}\n💰 Has recibido 0.45 MO por registrarte!",
                parse_mode="HTML"
            )
    elif exito:
        if update.message:
            await update.message.reply_text(
                f"✅ {msg_ref}",
                parse_mode="HTML"
            )
        else:
            await update.effective_chat.send_message(
                f"✅ {msg_ref}",
                parse_mode="HTML"
            )

    universos = obtener_universos()

    mensaje_universos = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>¡CUENTA CREADA!</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: {username}\n\n"
        f"🌍 <b>SELECCIONA TU UNIVERSO:</b>\n\n"
    )

    keyboard = []
    for u in universos[:10]:
        if u.get("estado") == "mantenimiento":
            estado_icono = "🔧"
            estado_texto = "MANTENIMIENTO"
        elif u.get("activo", True):
            estado_icono = "🟢"
            estado_texto = "ACTIVO"
        else:
            estado_icono = "🔒"
            estado_texto = "CERRADO"

        dias = u.get("dias_universo", 0)
        dias_texto = f"{dias} día{'s' if dias != 1 else ''}"

        guerra = u.get("guerra_activa")
        if guerra is True:
            guerra_icono = "⚔️"
        elif guerra is False:
            guerra_icono = "🕊️"
        else:
            guerra_icono = "❓"

        mensaje_universos += f"{estado_icono} <b>{u['nombre']}</b> - 👥 {u.get('poblacion', 0)} usuarios - {estado_texto}\n"
        mensaje_universos += f"   🗓️ {dias_texto} · {guerra_icono}\n"

        if u.get("activo", True) and u.get("estado") != "mantenimiento":
            keyboard.append([InlineKeyboardButton(
                f"{estado_icono} {u['nombre']}",
                callback_data=f"seleccionar_universo_{u['id']}"
            )])
        else:
            keyboard.append([InlineKeyboardButton(
                f"🔒 {u['nombre']} ({estado_texto})",
                callback_data="noop"
            )])

    mensaje_universos += f"\n🌀 ──────────────── 🌀"

    await enviar_menu_con_foto(update, mensaje_universos, keyboard, "HTML")

    context.user_data.pop('registro_username', None)
    context.user_data.pop('registro_password', None)

    return ConversationHandler.END


async def login_recibir_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.message.text.strip()
    context.user_data['login_username'] = username

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔐 <b>INICIAR SESIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: <b>{username}</b>\n\n"
        f"🔑 Escribe tu <b>CONTRASEÑA</b>:\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return LOGIN_PASSWORD


async def login_recibir_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text.strip()
    telegram_id = update.effective_user.id
    username = context.user_data.get('login_username')

    exito, mensaje, usuario = login_usuario_global(telegram_id, username, password)

    if not exito:
        keyboard = [
            [InlineKeyboardButton("🔄 REINTENTAR", callback_data="accion_login")],
            [InlineKeyboardButton("📝 REGISTRARSE", callback_data="accion_registro")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="start")]
        ]
        await enviar_menu_con_foto(update, f"❌ {mensaje}\n\n¿Qué deseas hacer?", keyboard, "HTML")
        return ConversationHandler.END

    baneado, datos_baneo, tipo_baneo = esta_baneado(telegram_id)
    if baneado:
        await mostrar_pantalla_baneo(update, context, baneado, datos_baneo, tipo_baneo)
        return ConversationHandler.END

    universos = obtener_universos()
    universos_usuario = usuario.get("universos", [])

    if universos_usuario:
        mensaje_universos = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>¡BIENVENIDO {usuario['username']}!</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌍 <b>TUS UNIVERSOS:</b>\n\n"
        )

        keyboard = []
        for uid in universos_usuario:
            u = obtener_universo(uid)
            if u:
                if u.get("estado") == "mantenimiento":
                    estado_icono = "🔧"
                    estado_texto = "MANTENIMIENTO"
                elif u.get("activo", True):
                    estado_icono = "🟢"
                    estado_texto = "ACTIVO"
                else:
                    estado_icono = "🔒"
                    estado_texto = "CERRADO"

                dias = u.get("dias_universo", 0)
                dias_texto = f"{dias} día{'s' if dias != 1 else ''}"

                guerra = u.get("guerra_activa")
                if guerra is True:
                    guerra_icono = "⚔️"
                elif guerra is False:
                    guerra_icono = "🕊️"
                else:
                    guerra_icono = "❓"

                mensaje_universos += f"{estado_icono} <b>{u['nombre']}</b> - 👥 {u.get('poblacion', 0)} usuarios - {estado_texto}\n"
                mensaje_universos += f"   🗓️ {dias_texto} · {guerra_icono}\n"

                if u.get("activo", True) and u.get("estado") != "mantenimiento":
                    keyboard.append([InlineKeyboardButton(
                        f"🎮 JUGAR EN {u['nombre']}",
                        callback_data=f"seleccionar_universo_{uid}"
                    )])
                else:
                    keyboard.append([InlineKeyboardButton(
                        f"🔒 {u['nombre']} ({estado_texto})",
                        callback_data="noop"
                    )])

        universos_nuevos = [u for u in universos if u["id"] not in universos_usuario]
        if universos_nuevos:
            mensaje_universos += f"\n🌍 <b>UNIVERSOS DISPONIBLES:</b>\n\n"
            for u in universos_nuevos[:5]:
                if u.get("estado") == "mantenimiento":
                    estado_icono = "🔧"
                    estado_texto = "MANTENIMIENTO"
                elif u.get("activo", True):
                    estado_icono = "🟢"
                    estado_texto = "ACTIVO"
                else:
                    estado_icono = "🔒"
                    estado_texto = "CERRADO"

                dias = u.get("dias_universo", 0)
                dias_texto = f"{dias} día{'s' if dias != 1 else ''}"

                guerra = u.get("guerra_activa")
                if guerra is True:
                    guerra_icono = "⚔️"
                elif guerra is False:
                    guerra_icono = "🕊️"
                else:
                    guerra_icono = "❓"

                mensaje_universos += f"{estado_icono} <b>{u['nombre']}</b> - 👥 {u.get('poblacion', 0)} usuarios - {estado_texto}\n"
                mensaje_universos += f"   🗓️ {dias_texto} · {guerra_icono}\n"

                if u.get("activo", True) and u.get("estado") != "mantenimiento":
                    keyboard.append([InlineKeyboardButton(
                        f"➕ CREAR EN {u['nombre']}",
                        callback_data=f"crear_en_universo_{u['id']}"
                    )])
                else:
                    keyboard.append([InlineKeyboardButton(
                        f"🔒 {u['nombre']} ({estado_texto})",
                        callback_data="noop"
                    )])

        mensaje_universos += f"\n🌀 ──────────────── 🌀"

        await enviar_menu_con_foto(update, mensaje_universos, keyboard, "HTML")
        return ConversationHandler.END

    mensaje_universos = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>¡BIENVENIDO {usuario['username']}!</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌍 <b>SELECCIONA TU UNIVERSO:</b>\n\n"
    )

    keyboard = []
    for u in universos[:10]:
        if u.get("estado") == "mantenimiento":
            estado_icono = "🔧"
            estado_texto = "MANTENIMIENTO"
        elif u.get("activo", True):
            estado_icono = "🟢"
            estado_texto = "ACTIVO"
        else:
            estado_icono = "🔒"
            estado_texto = "CERRADO"

        dias = u.get("dias_universo", 0)
        dias_texto = f"{dias} día{'s' if dias != 1 else ''}"

        guerra = u.get("guerra_activa")
        if guerra is True:
            guerra_icono = "⚔️"
        elif guerra is False:
            guerra_icono = "🕊️"
        else:
            guerra_icono = "❓"

        mensaje_universos += f"{estado_icono} <b>{u['nombre']}</b> - 👥 {u.get('poblacion', 0)} usuarios - {estado_texto}\n"
        mensaje_universos += f"   🗓️ {dias_texto} · {guerra_icono}\n"

        if u.get("activo", True) and u.get("estado") != "mantenimiento":
            keyboard.append([InlineKeyboardButton(
                f"{estado_icono} {u['nombre']}",
                callback_data=f"seleccionar_universo_{u['id']}"
            )])
        else:
            keyboard.append([InlineKeyboardButton(
                f"🔒 {u['nombre']} ({estado_texto})",
                callback_data="noop"
            )])

    mensaje_universos += f"\n🌀 ──────────────── 🌀"

    await enviar_menu_con_foto(update, mensaje_universos, keyboard, "HTML")

    context.user_data.pop('login_username', None)

    return ConversationHandler.END


async def seleccionar_universo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    telegram_id = query.from_user.id
    username = query.from_user.first_name

    if data.startswith("seleccionar_universo_"):
        try:
            universo_id = int(data.split("_")[2])
        except (ValueError, IndexError):
            await enviar_menu_con_foto(update, "❌ ID de universo inválido.", [], "HTML")
            return
        crear_nueva = False
    elif data.startswith("crear_en_universo_"):
        try:
            universo_id = int(data.split("_")[3])
        except (ValueError, IndexError):
            await enviar_menu_con_foto(update, "❌ ID de universo inválido.", [], "HTML")
            return
        crear_nueva = True
    else:
        await enviar_menu_con_foto(update, "❌ Opción inválida.", [], "HTML")
        return

    universo = obtener_universo(universo_id)
    if not universo:
        await enviar_menu_con_foto(update, "❌ Universo no encontrado.", [], "HTML")
        return

    baneado, datos_baneo, tipo_baneo = esta_baneado(telegram_id, universo_id)
    if baneado:
        await mostrar_pantalla_baneo(update, context, baneado, datos_baneo, tipo_baneo, universo_id)
        return

    en_mantenimiento, mensaje_mantenimiento = universo_en_mantenimiento(universo_id)

    if en_mantenimiento:
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🔧 <b>UNIVERSO EN MANTENIMIENTO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{universo['nombre']}</b>\n\n"
            f"{mensaje_mantenimiento}\n\n"
            f"⚠️ No se puede acceder a este universo en este momento.\n\n"
            f"Por favor, selecciona otro universo.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="start")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML")
        return

    if not universo.get("activo", True):
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🔒 <b>UNIVERSO CERRADO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{universo['nombre']}</b>\n\n"
            f"⚠️ Este universo está actualmente <b>CERRADO</b>.\n"
            f"No se puede acceder a él en este momento.\n\n"
            f"Por favor, selecciona otro universo.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="start")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML")
        return

    usuario = obtener_usuario_global(telegram_id)

    if crear_nueva or not usuario_tiene_cuenta_en_universo(telegram_id, universo_id):
        inicializar_usuario_en_universo(telegram_id, universo_id, usuario.get("username", username))

    context.user_data.pop('codigo_referido', None)
    context.user_data.pop('temp_username', None)

    guardar_sesion(telegram_id, universo_id, usuario.get("username", username))

    set_current_universo(universo_id)
    context.user_data['universo_id'] = universo_id

    from menus import menu_principal
    await menu_principal(update, context, universo_id, telegram_id, usuario.get("username", username))


async def listar_universos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    universos = obtener_universos()

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 <b>TODOS LOS UNIVERSOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    for u in universos:
        if u.get("estado") == "mantenimiento":
            estado_icono = "🔧"
            estado_texto = "MANTENIMIENTO"
        elif u.get("activo", True):
            estado_icono = "🟢"
            estado_texto = "ACTIVO"
        else:
            estado_icono = "🔒"
            estado_texto = "CERRADO"

        dias = u.get("dias_universo", 0)
        dias_texto = f"🗓️ {dias} día{'s' if dias != 1 else ''}"

        guerra = u.get("guerra_activa")
        if guerra is True:
            guerra_texto = "⚔️ GUERRA ACTIVA"
            guerra_icono = "🔥"
        elif guerra is False:
            guerra_texto = "✅ EN PAZ"
            guerra_icono = "☮️"
        else:
            guerra_texto = "❓ GUERRA DESCONOCIDA"
            guerra_icono = "❓"

        mensaje += (
            f"{estado_icono} <b>{u['nombre']}</b>\n"
            f"   ├ 👥 {u.get('poblacion', 0)} usuarios\n"
            f"   ├ 🆔 ID: {u['id']}\n"
            f"   ├ {estado_texto}\n"
            f"   ├ {dias_texto}\n"
            f"   └ {guerra_icono} {guerra_texto}\n\n"
        )

    mensaje += f"🌀 ──────────────── 🌀"

    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="start")]]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML")

    return LISTAR_UNIVERSOS


async def cancelar_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
        keyboard = [[InlineKeyboardButton("🌍 INICIO", callback_data="start")]]
        await enviar_menu_con_foto(update, "❌ Operación cancelada.\n\nUsa /start para volver a comenzar.", keyboard, "HTML")
    else:
        keyboard = [[InlineKeyboardButton("🌍 INICIO", callback_data="start")]]
        await enviar_menu_con_foto(update, "❌ Operación cancelada.\n\nUsa /start para volver a comenzar.", keyboard, "HTML")
    return ConversationHandler.END


# ================= DECORADORES Y FUNCIONES ADICIONALES =================

def requiere_login(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        sesion = obtener_sesion(user_id)

        if not sesion:
            if update.callback_query:
                await update.callback_query.answer("❌ Sesión expirada. Usa /start para iniciar sesión.", show_alert=True)
            else:
                await update.message.reply_text("❌ Sesión expirada. Usa /start para iniciar sesión.")
            return

        universo_id = sesion.get('universo_id')
        if universo_id is None or str(universo_id).lower() == "none":
            universo_id = 1
        else:
            try:
                universo_id = int(universo_id)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ requiere_login: universo_id inválido '{universo_id}', usando 1")
                universo_id = 1
        set_current_universo(universo_id)
        context.user_data['universo_id'] = universo_id

        try:
            return await func(update, context, *args, **kwargs)
        finally:
            clear_current_universo()

    return wrapper


def requiere_admin(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        if not es_admin_global(user_id):
            if update.callback_query:
                await update.callback_query.answer("❌ No tienes permisos de administrador.", show_alert=True)
            else:
                await update.message.reply_text("❌ No tienes permisos de administrador.")
            return

        sesion = obtener_sesion(user_id)
        if sesion:
            universo_id = sesion.get('universo_id')
            if universo_id is None or str(universo_id).lower() == "none":
                universo_id = 1
            else:
                try:
                    universo_id = int(universo_id)
                except (ValueError, TypeError):
                    logger.warning(f"⚠️ requiere_admin: universo_id inválido '{universo_id}', usando 1")
                    universo_id = 1
            set_current_universo(universo_id)
            context.user_data['universo_id'] = universo_id

        try:
            return await func(update, context, *args, **kwargs)
        finally:
            clear_current_universo()

    return wrapper


def obtener_username(telegram_id: int) -> str:
    sesion = obtener_sesion(telegram_id)
    if sesion:
        return sesion.get("username", f"Usuario_{telegram_id}")

    usuario = obtener_usuario_global(telegram_id)
    if usuario:
        return usuario.get("username", f"Usuario_{telegram_id}")

    return f"Usuario_{telegram_id}"


# ================= CALLBACK HANDLER PRINCIPAL =================

async def auth_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data

    if data == "start":
        await start_auth_handler(update, context)
        return ConversationHandler.END

    elif data.startswith("accion_"):
        return await seleccionar_accion(update, context)

    elif data.startswith("seleccionar_universo_") or data.startswith("crear_en_universo_"):
        await seleccionar_universo_handler(update, context)
        return ConversationHandler.END

    elif data == "accion_listar":
        return await listar_universos_handler(update, context)

    elif data == "ver_baneados":
        await ver_baneados_publicos(update, context)
        return ConversationHandler.END

    elif data == "unirse_grupo":
        await unirse_grupo(update, context)
        return ConversationHandler.END

    elif data == "continuar_sin_referido":
        context.user_data['codigo_referido_override'] = "0"
        return await registro_recibir_codigo_referido(update, context)

    return ConversationHandler.END


# ================= CONVERSATION HANDLERS =================

def obtener_conversation_handlers_auth():
    auth_conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start_auth_handler),
            CallbackQueryHandler(auth_callback_handler, pattern="^start$"),
            CallbackQueryHandler(auth_callback_handler, pattern="^accion_"),
        ],
        states={
            SELECCION_ACCION: [
                CallbackQueryHandler(seleccionar_accion, pattern="^accion_")
            ],
            REGISTRO_USUARIO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registro_recibir_usuario),
                CommandHandler("cancelar", cancelar_handler)
            ],
            REGISTRO_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registro_recibir_password),
                CommandHandler("cancelar", cancelar_handler)
            ],
            REGISTRO_CONFIRMAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registro_confirmar),
                CommandHandler("cancelar", cancelar_handler)
            ],
            REGISTRO_CODIGO_REFERIDO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registro_recibir_codigo_referido),
                CommandHandler("cancelar", cancelar_handler),
                CallbackQueryHandler(auth_callback_handler, pattern="^continuar_sin_referido$")
            ],
            LOGIN_USUARIO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, login_recibir_usuario),
                CommandHandler("cancelar", cancelar_handler)
            ],
            LOGIN_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, login_recibir_password),
                CommandHandler("cancelar", cancelar_handler)
            ],
            LISTAR_UNIVERSOS: [
                CallbackQueryHandler(listar_universos_handler, pattern="^start$")
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_handler),
            CallbackQueryHandler(cancelar_handler, pattern="^cancelar$")
        ],
        name="auth_conversation",
        persistent=False
    )

    return [auth_conv]


# ================= EXPORTAR =================

__all__ = [
    'start_auth_handler',
    'auth_callback_handler',
    'obtener_conversation_handlers_auth',
    'es_admin_global',
    'agregar_admin_global',
    'remover_admin_global',
    'obtener_universos',
    'obtener_universo',
    'universo_activo',
    'guardar_universo',
    'inicializar_universo_si_no_existe',
    'inicializar_usuario_en_universo',
    'esta_en_mantenimiento',
    'obtener_mensaje_mantenimiento',
    'universo_en_mantenimiento',
    'guardar_sesion',
    'cerrar_sesion',
    'obtener_sesion',
    'requiere_login',
    'requiere_admin',
    'obtener_username',
    'eliminar_usuario_global',
    'guardar_usuario_global',
    'obtener_usuario_global',
    'hash_password',
    'existe_username',
    'actualizar_username',
    'enviar_menu_con_foto',  # 🔥 EXPORTADA PARA QUE OTROS MÓDULOS LA USEN
    # 🔥 Nuevas funciones del sistema file_id
    'cargar_file_ids',
    'guardar_file_ids',
]
