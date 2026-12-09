# login.py
import logging
from functools import wraps
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from config import ADMIN_USER_ID
from database import load_json, save_json, set_current_universo, get_current_universo

# Configurar logger
logger = logging.getLogger(__name__)

AUTHORIZED_USERS_FILE = "authorized_users.json"
DATA_FILE = "data.json"

# Recursos iniciales para nuevos jugadores
RECURSOS_INICIALES = {
    "metal": 800,
    "cristal": 500,
    "deuterio": 0,
    "nxt20": 0,
    "energia": 0
}


# ================= 🔒 HELPER: safe_answer =================

async def safe_answer(query, text=None, show_alert=False):
    """
    🔒 FIX: responde el callback_query de forma segura.
    Evita crashes por: Query is too old, query id invalid, already answered.
    """
    if not query:
        return False
    try:
        if text is not None:
            await query.answer(text=text, show_alert=show_alert)
        else:
            await query.answer()
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [login] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [login] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [login] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [login] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: edición segura (texto o caption) =================

async def _safe_edit_login(query, text=None, **kwargs):
    """
    🔒 FIX: edita un mensaje de forma segura.
    - Si el mensaje tiene TEXTO → usa edit_message_text.
    - Si el mensaje tiene FOTO/CAPTION → cae a edit_message_caption.
    - Ignora "Message is not modified".
    - Ignora si el query ya expiró.
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            # El mensaje tiene foto → editar el caption
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    logger.debug("ℹ️ [login] Mensaje sin cambios (caption).")
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    logger.warning("⚠️ [login] Query expirado al editar caption.")
                    return None
                else:
                    logger.error(f"❌ [login] Error editando caption: {e2}")
                    return None
        elif "message is not modified" in s:
            logger.debug("ℹ️ [login] Mensaje sin cambios, no se editó.")
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            logger.warning("⚠️ [login] Query expirado al editar, ignorando.")
            return None
        else:
            logger.error(f"❌ [login] Error editando mensaje: {e}")
            return None
    except Exception as e:
        logger.error(f"❌ [login] Error inesperado al editar: {e}")
        return None


class AuthSystem:
    """Sistema de autenticacion simple"""
    
    @staticmethod
    def es_admin(user_id: int) -> bool:
        """Verifica si el usuario es administrador"""
        return user_id == ADMIN_USER_ID
    
    @staticmethod
    def obtener_username(user_id: int) -> str:
        """Obtiene el username del usuario"""
        # 🔒 FIX: proteger contra data corrupto
        try:
            data = load_json(DATA_FILE, {})
            if not isinstance(data, dict):
                data = {}
            usuario = data.get(str(user_id), {})
            if not isinstance(usuario, dict):
                usuario = {}
            username = usuario.get("username", f"@{user_id}")
            if not username.startswith('@'):
                return f"@{username}"
            return username
        except Exception as e:
            logger.error(f"❌ [login] Error obteniendo username de {user_id}: {e}")
            return f"@{user_id}"
    
    @staticmethod
    def esta_autorizado(user_id: int) -> bool:
        """Verifica si el usuario esta autorizado (LEGACY - se mantiene por compatibilidad)"""
        try:
            autorizados = load_json(AUTHORIZED_USERS_FILE, [])
            if not isinstance(autorizados, list):
                autorizados = []
            return user_id in autorizados or user_id == ADMIN_USER_ID
        except Exception as e:
            logger.error(f"❌ [login] Error verificando autorización de {user_id}: {e}")
            return user_id == ADMIN_USER_ID
    
    @staticmethod
    def registrar_usuario(user_id: int, username: str = None) -> bool:
        """Registra un usuario"""
        try:
            data = load_json(DATA_FILE, {})
            if not isinstance(data, dict):
                data = {}
            
            if str(user_id) not in data:
                data[str(user_id)] = {
                    "user_id": user_id,
                    "username": username or f"Usuario{user_id}",
                    "fecha_registro": "ahora",
                    "autorizado": False
                }
                save_json(DATA_FILE, data)
                return True
            return False
        except Exception as e:
            logger.error(f"❌ [login] Error registrando usuario {user_id}: {e}")
            return False
    
    @staticmethod
    def autorizar_usuario(user_id: int) -> bool:
        """Autoriza a un usuario (LEGACY)"""
        try:
            autorizados = load_json(AUTHORIZED_USERS_FILE, [])
            if not isinstance(autorizados, list):
                autorizados = []
            if user_id not in autorizados:
                autorizados.append(user_id)
                save_json(AUTHORIZED_USERS_FILE, autorizados)
                return True
            return False
        except Exception as e:
            logger.error(f"❌ [login] Error autorizando usuario {user_id}: {e}")
            return False
    
    @staticmethod
    def obtener_usuarios_pendientes() -> list:
        """Obtiene usuarios pendientes de autorizacion (LEGACY)"""
        try:
            data = load_json(DATA_FILE, {})
            if not isinstance(data, dict):
                data = {}
            autorizados = load_json(AUTHORIZED_USERS_FILE, [])
            if not isinstance(autorizados, list):
                autorizados = []
            
            pendientes = []
            for uid, info in data.items():
                try:
                    uid_int = int(uid)
                    if uid_int != ADMIN_USER_ID and uid_int not in autorizados:
                        pendientes.append(uid_int)
                except (ValueError, TypeError):
                    continue
            return pendientes
        except Exception as e:
            logger.error(f"❌ [login] Error obteniendo usuarios pendientes: {e}")
            return []
    
    @staticmethod
    def obtener_todos_usuarios() -> dict:
        """Obtiene todos los usuarios"""
        try:
            data = load_json(DATA_FILE, {})
            if not isinstance(data, dict):
                return {}
            return data
        except Exception as e:
            logger.error(f"❌ [login] Error obteniendo todos los usuarios: {e}")
            return {}


# ================= 🔑 FUNCION PARA OBTENER SESION =================

def obtener_sesion_usuario(user_id: int) -> dict:
    """
    Obtiene la sesion activa de un usuario desde auth_system.
    Retorna la sesion si existe, None si no.
    """
    try:
        from auth_system import obtener_sesion
        return obtener_sesion(user_id)
    except ImportError:
        logger.warning("⚠️ auth_system.obtener_sesion no disponible")
        return None
    except Exception as e:
        logger.error(f"❌ Error obteniendo sesión de {user_id}: {e}")
        return None


# ================= 🔑 FUNCION FALTANTE: es_admin_global =================

def es_admin_global(user_id: int) -> bool:
    """
    Verifica si un usuario es administrador GLOBAL.
    Esta funcion actua como wrapper para mantener compatibilidad
    con los modulos que importan es_admin_global desde login.py.
    
    NOTA: La logica real esta en auth_system.py, esta funcion
    solo existe para evitar errores de importacion.
    """
    try:
        from auth_system import es_admin_global as _es_admin_global
        return _es_admin_global(user_id)
    except ImportError:
        # Fallback: usar el sistema antiguo
        return AuthSystem.es_admin(user_id)
    except Exception as e:
        logger.error(f"❌ Error verificando admin global {user_id}: {e}")
        # Fallback: usar el sistema antiguo
        return AuthSystem.es_admin(user_id)


# ================= 🔑 FUNCION AUXILIAR: obtener_nombre_universo =================

def obtener_nombre_universo(universo_id: int) -> str:
    """
    Obtiene el nombre de un universo por su ID
    """
    try:
        from auth_system import obtener_universo
        universo = obtener_universo(universo_id)
        if universo:
            return universo.get("nombre", f"Universo {universo_id}")
    except Exception:
        pass
    return f"Universo {universo_id}"


# ================= 🔑 DECORADOR REQUIERE LOGIN CON SESIONES =================

def requiere_login(func):
    """
    Decorador que requiere login para acceder a la funcion.
    ✅ USA EL SISTEMA DE SESIONES para verificar autenticación
    ✅ Si el usuario tiene sesion activa, PERMITE EL ACCESO
    ✅ Si no tiene sesion, muestra error (maneja mensajes y callbacks)
    ✅ Fallback a authorized_users.json para compatibilidad
    ✅ Agrega logs para depuración
    🔒 FIX: usa safe_answer y _safe_edit_login (evita crashes con foto/query expirado)
    """
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            logger.warning("⚠️ requiere_login: update.effective_user es None")
            return
        
        user_id = user.id
        username = user.username or user.first_name or f"Usuario_{user_id}"
        
        # ===== PASO 1: VERIFICAR SESION ACTIVA =====
        sesion = obtener_sesion_usuario(user_id)
        tiene_sesion = sesion is not None
        
        logger.info(f"🔍 Verificando acceso para {user_id} ({username}): tiene_sesion={tiene_sesion}")
        
        # ===== PASO 2: SI TIENE SESION, PERMITIR ACCESO DIRECTAMENTE =====
        if tiene_sesion:
            logger.info(f"✅ Usuario {user_id} ({username}) tiene sesion activa. Acceso permitido.")
            try:
                return await func(update, context)
            except Exception as e:
                logger.error(f"❌ Error en {func.__name__} para usuario {user_id}: {e}")
                import traceback
                traceback.print_exc()
                if update.callback_query:
                    await safe_answer(
                        update.callback_query,
                        "❌ Ocurrió un error. Intenta de nuevo.",
                        show_alert=True
                    )
                raise
        
        # ===== PASO 3: SI NO TIENE SESION, VERIFICAR AUTORIZACION LEGACY =====
        # (por si el usuario fue autorizado manualmente sin sesion)
        if AuthSystem.esta_autorizado(user_id):
            logger.info(f"✅ Usuario {user_id} ({username}) autorizado por lista legacy. Acceso permitido.")
            try:
                return await func(update, context)
            except Exception as e:
                logger.error(f"❌ Error en {func.__name__} para usuario {user_id}: {e}")
                import traceback
                traceback.print_exc()
                if update.callback_query:
                    await safe_answer(
                        update.callback_query,
                        "❌ Ocurrió un error. Intenta de nuevo.",
                        show_alert=True
                    )
                raise
        
        # ===== PASO 4: SIN SESION Y SIN AUTORIZACION =====
        mensaje_error = (
            "❌ <b>ACCESO DENEGADO</b>\n\n"
            "No tienes una sesión activa.\n"
            "Por favor, usa /start para iniciar sesión.\n\n"
            "Si ya iniciaste sesión y ves este mensaje,\n"
            "tu sesión puede haber expirado. Vuelve a iniciar sesión.\n\n"
            "Si el problema persiste, contacta al administrador."
        )
        
        # Manejar segun sea callback o mensaje
        if update.callback_query:
            # 🔒 FIX: safe_answer
            await safe_answer(
                update.callback_query,
                "❌ Sesión no activa. Usa /start para iniciar sesión.",
                show_alert=True
            )
            # 🔒 FIX: _safe_edit_login
            await _safe_edit_login(
                update.callback_query,
                text=mensaje_error,
                parse_mode="HTML",
                reply_markup=None
            )
        elif update.message:
            try:
                await update.message.reply_text(
                    mensaje_error,
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"❌ Error enviando mensaje de error: {e}")
        else:
            logger.warning(f"⚠️ No se pudo responder a {user_id}: ni callback ni message")
        
        logger.warning(f"⛔ Acceso denegado a {user_id} ({username}) - sin sesion activa")
        return
    
    return wrapper


def requiere_admin(func):
    """
    Decorador que requiere permisos de admin (global).
    🔒 FIX: usa safe_answer y _safe_edit_login.
    """
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return
        
        # Verificar si es admin global usando auth_system
        try:
            from auth_system import es_admin_global
            es_admin = es_admin_global(user.id)
        except Exception:
            es_admin = AuthSystem.es_admin(user.id)
        
        if not es_admin:
            mensaje_error = "❌ Acceso denegado. Se requieren permisos de administrador."
            
            if update.callback_query:
                # 🔒 FIX: safe_answer
                await safe_answer(
                    update.callback_query,
                    "❌ No tienes permisos de administrador",
                    show_alert=True
                )
                # 🔒 FIX: _safe_edit_login
                await _safe_edit_login(
                    update.callback_query,
                    text=mensaje_error,
                    parse_mode="HTML",
                    reply_markup=None
                )
            elif update.message:
                try:
                    await update.message.reply_text(
                        mensaje_error,
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"❌ Error enviando mensaje admin requerido: {e}")
            else:
                logger.warning("⚠️ requiere_admin: update sin callback ni message")
            return
        
        return await func(update, context)
    return wrapper


# ================= EXPORTAR =================

__all__ = [
    'AuthSystem',
    'requiere_login',
    'requiere_admin',
    'es_admin_global',
    'obtener_nombre_universo',
    'obtener_sesion_usuario',
    'RECURSOS_INICIALES',
    # Helpers
    'safe_answer',
    '_safe_edit_login',
]
