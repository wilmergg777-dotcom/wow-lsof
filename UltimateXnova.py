#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

# ======================================================
# ✅ ULTIMATE XNOVA - VERSIÓN CORREGIDA Y VERIFICADA
#   - Mantenimiento: ConversationHandler registrado
#   - Callbacks de activación de mantenimiento movidos
#     al ConversationHandler (no en callback_handler)
#   - Tarea de misiones corregida (evita 'NoneType')
#   - Comando de prueba de producción /testprod agregado
#   - Handlers de alianza registrados correctamente
#   - Sincronización con GitHub integrada (subir/bajar código, respaldo BD)
#   - Pase de Batalla integrado (30 niveles, monedas 🎟️, reinicio 31 días)
#   - ✏️ Editar nombre de universo (handler registrado)
#   - 🔧 Eliminada dependencia de admin_universos (obsoleto)
#   - 🔧 Eliminada importación de crear_universo (no existe en auth_system)
#   - 🌍 Crea universo por defecto si no hay ninguno
#   - 🛠️ Tarea de misiones usa variable global con fallback dummy
#   - 🔧 Pull de GitHub: filtro personalizado para no interferir con el banco
#   - 🔒 Asegurada variable procesar_misiones_completadas nunca None
#   - 🎫 REGISTRADOS HANDLERS DE TICKETS Y REPORTES DE BUGS
#   - 🏦 BANCO DIVIDIDO EN 3 ARCHIVOS: principal, inversión y retiro
#   - 🧹 LIMPIEZA DE IMPORTACIONES INNECESARIAS
#   - 🔥 CORREGIDAS IMPORTACIONES DE banco_principal (eliminadas funciones inexistentes)
#   - ➕ AÑADIDOS HANDLERS DE INVERSIÓN Y RETIRO (ConversationHandlers)
#   - 🔥 SEPARADAS IMPORTACIONES: banco_principal SIEMPRE, inversión/retiro OPCIONALES
#   - 🔥 LOGS DE DEPURACIÓN PARA VERIFICAR REGISTRO DE HANDLERS
#   - 🔥 MIGRACIÓN DE DATOS DEL BANCO EJECUTADA UNA SOLA VEZ AL INICIO
#   - 🐛 FIX: Tarea de misiones no llama a función None
#   - 🐛 FIX: Extracción MO verifica que la función sea callable (try-except)
#   - 📸 AÑADIDO MANEJADOR PARA FOTOS DE INVERSIÓN (flujo de captura de transferencia)
#   - 🐛 FIX DEFINITIVO: Extracción MO usa asyncio.to_thread para función síncrona
#   - 🆕 REGISTRADO HANDLER DE MISIONES DIARIAS (reclamar recompensa)
#   - 🔥 CORREGIDO REGISTRO DE RIFAS: usa registrar_handlers_rifas_completos()
#   - 🆕 NUEVO SISTEMA DE GUERRA AVANZADA (war_) integrado (CONVIVE CON EL CLÁSICO)
#   - 🆕 ADMINISTRACIÓN DE GUERRA (admin_guerra) integrada
#   - 🔥 NUEVO: REGISTRO DE CONVERSATIONHANDLERS DE NOTICIAS (CORREGIDO)
#   - 🔄 PROCESAMIENTO AUTOMÁTICO DE GUERRAS AVANZADAS EN BACKGROUND (scheduler)
#   - 🔄 AMBOS SISTEMAS DE GUERRA (CLÁSICO Y AVANZADO) FUNCIONAN EN PARALELO
#   - 🆕 REGISTRADO HANDLER DE CONTINUAR PENDIENTES (REENVÍO DE FOTO)
#   - 🆕 INVENTARIO DE COFRES: botón en MI CUENTA (registrado correctamente)
#   - ✏️ CAMBIO DE NOMBRE DE USUARIO: handler registrado (corregido)
#   - 🔧 COMANDO /cancelar: limpieza total de conversaciones (corregido)
#   - 🔥 LIMPIEZA DE MANTENIMIENTO TEMPORAL AL INICIO (sync_manager)
#   - 🔥 NUEVO: Handler de callbacks del pull de GitHub (pull_notificar_si/no/cancelar)
#   - 🔥 CORREGIDO ORDEN: pull_callback, war_callback e inventario ANTES del general
#   - 🆕 REGISTRADO HANDLER DE CANTIDAD PERSONALIZADA DE FLOTA (ConversationHandler)
#   - 🔬 NUEVO: Handlers explícitos de INVESTIGACIONES (confirmar/iniciar) ANTES del general
#   - 🛡️ NUEVO: Import ampliado de defensa.py (submenu/confirmar/comprar/cola/cancelar)
#   - 🛡️ NUEVO: Handlers específicos de DEFENSA registrados ANTES del general
#   - 🛒 NUEVO: ConversationHandler del COMERCIANTE registrado ANTES del general
#            (se eliminó comerciante_callback_handler para evitar conflictos)
#   - 🔒 FIX DEFINITIVO: 'NoneType' object can't be awaited en JobQueue
#          Se añadió make_safe_job() y se envolvieron TODAS las tareas programadas.
# ======================================================

import sys
import logging
import os
import warnings
import asyncio
import traceback
import subprocess
from datetime import datetime

# ========== CONFIGURACIÓN DE COLORES ANSI ==========
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

# ========== VERIFICACIÓN DE DEPENDENCIAS ==========
def verificar_e_instalar_dependencias():
    print(f"{Colors.BOLD}{Colors.CYAN}🔍 Verificando dependencias...{Colors.RESET}")
    dependencias = [
        ("python-telegram-bot", "telegram"),
        ("httpx", "httpx"),
        ("apscheduler", "apscheduler"),
    ]
    faltantes = []
    actualizar = []
    for nombre, import_name in dependencias:
        try:
            __import__(import_name)
            print(f"   ✅ {nombre} - OK")
        except ImportError:
            print(f"   ❌ {nombre} - NO INSTALADO")
            faltantes.append(nombre)
    try:
        import telegram
        version = telegram.__version__
        print(f"   📦 python-telegram-bot version: {version}")
        if version < "20.0":
            print(f"   ⚠️ Versión {version} es antigua. Se actualizará.")
            actualizar.append("python-telegram-bot")
    except:
        pass
    if faltantes or actualizar:
        print(f"{Colors.YELLOW}📦 Instalando/actualizando dependencias...{Colors.RESET}")
        paquetes = faltantes + actualizar
        if not paquetes:
            paquetes = ["--upgrade", "python-telegram-bot", "httpx", "apscheduler"]
        else:
            paquetes = ["--upgrade"] + paquetes
        try:
            cmd = [sys.executable, "-m", "pip", "install"] + paquetes
            subprocess.check_call(cmd)
            print(f"{Colors.GREEN}✅ Dependencias instaladas/actualizadas correctamente{Colors.RESET}")
            for nombre, import_name in dependencias:
                try:
                    __import__(import_name)
                    print(f"   ✅ {nombre} - CONFIRMADO")
                except ImportError:
                    print(f"   ⚠️ {nombre} - aún no disponible")
        except Exception as e:
            print(f"{Colors.RED}❌ Error instalando dependencias: {e}{Colors.RESET}")
            print(f"{Colors.YELLOW}⚠️ Continuando con las dependencias existentes...{Colors.RESET}")
    else:
        print(f"{Colors.GREEN}✅ Todas las dependencias están instaladas y actualizadas{Colors.RESET}")
    print("=" * 70)

verificar_e_instalar_dependencias()

# ========== CONTROL DE INSTANCIA ÚNICA (MULTIPLATAFORMA) ==========
import time
import signal
import stat
import platform

# Detectar sistema operativo
ES_WINDOWS = platform.system() == "Windows"

# Intentar importar fcntl (solo en Linux/Mac)
try:
    import fcntl
    FCNTL_DISPONIBLE = True
except ImportError:
    fcntl = None
    FCNTL_DISPONIBLE = False

# En Windows usamos portalocker como sustituto
if ES_WINDOWS and not FCNTL_DISPONIBLE:
    try:
        import portalocker
        print(f"{Colors.GREEN}✅ Usando portalocker para control de instancia en Windows{Colors.RESET}")
    except ImportError:
        print(f"{Colors.RED}❌ En Windows necesitas portalocker. Instálalo con: python -m pip install portalocker{Colors.RESET}")
        sys.exit(1)
else:
    portalocker = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PID_DIR = os.path.join(BASE_DIR, "run")

try:
    os.makedirs(PID_DIR, exist_ok=True)
    if not ES_WINDOWS:
        os.chmod(PID_DIR, 0o755)
    print(f"{Colors.GREEN}📁 Directorio PID creado: {PID_DIR}{Colors.RESET}")
except Exception as e:
    print(f"{Colors.YELLOW}⚠️ No se pudo crear {PID_DIR}: {e}{Colors.RESET}")
    PID_DIR = BASE_DIR

if os.environ.get("TEST_MODE") == "true":
    PID_FILE = os.path.join(PID_DIR, "ultimate_xnova_test.pid")
    print(f"{Colors.CYAN}🧪 Modo TEST activado - PID file: {PID_FILE}{Colors.RESET}")
else:
    PID_FILE = os.path.join(PID_DIR, "ultimate_xnova.pid")
    print(f"{Colors.BLUE}🚀 Modo PRODUCCIÓN - PID file: {PID_FILE}{Colors.RESET}")

SKIP_PID_CHECK = os.environ.get("SKIP_PID_CHECK", "false").lower() == "true"

def check_single_instance():
    if SKIP_PID_CHECK:
        print(f"{Colors.YELLOW}⚠️ CONTROL DE INSTANCIA DESACTIVADO (SKIP_PID_CHECK=true){Colors.RESET}")
        return True

    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                old_pid = int(f.read().strip())
            if ES_WINDOWS:
                result = subprocess.run(['tasklist', '/FI', f'PID eq {old_pid}'], capture_output=True, text=True)
                if str(old_pid) in result.stdout:
                    print(f"{Colors.RED}❌ El bot ya está en ejecución con PID: {old_pid}{Colors.RESET}")
                    return None
                else:
                    print(f"{Colors.YELLOW}⚠️ PID {old_pid} huérfano. Eliminando...{Colors.RESET}")
                    os.unlink(PID_FILE)
                    time.sleep(1)
            else:
                try:
                    os.kill(old_pid, 0)
                    print(f"{Colors.RED}❌ El bot ya está en ejecución con PID: {old_pid}{Colors.RESET}")
                    return None
                except OSError:
                    print(f"{Colors.YELLOW}⚠️ PID {old_pid} huérfano. Eliminando...{Colors.RESET}")
                    os.unlink(PID_FILE)
                    time.sleep(1)
        except (ValueError, FileNotFoundError):
            if os.path.exists(PID_FILE):
                os.unlink(PID_FILE)
                time.sleep(1)

    try:
        f = open(PID_FILE, 'w')
        if ES_WINDOWS and portalocker:
            portalocker.lock(f, portalocker.LOCK_EX | portalocker.LOCK_NB)
        elif FCNTL_DISPONIBLE:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            print(f"{Colors.YELLOW}⚠️ Sin bloqueo de archivo, riesgo de duplicados{Colors.RESET}")
        f.write(str(os.getpid()))
        f.flush()
        if not ES_WINDOWS:
            os.chmod(PID_FILE, 0o644)
        print(f"{Colors.GREEN}✅ PID file creado: {PID_FILE} (PID: {os.getpid()}){Colors.RESET}")
        return f
    except Exception as e:
        print(f"{Colors.YELLOW}⚠️ Error creando PID file: {e} - Continuando sin PID{Colors.RESET}")
        return True

# ========== CONFIGURACIÓN DE LOGGING ==========
class ColoredFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': '\033[90m',
        'INFO': '\033[94m',
        'WARNING': '\033[93m',
        'ERROR': '\033[91m',
        'CRITICAL': '\033[91m',
        'RESET': '\033[0m',
    }
    MODULE_COLORS = {
        'SISTEMA': '\033[92m',
        'CALLBACK': '\033[94m',
        'MENÚ': '\033[96m',
        'MISIONES': '\033[95m',
        'ATAQUE': '\033[91m',
        'RECURSOS': '\033[92m',
        'RANKING': '\033[93m',
        'ERROR': '\033[91m',
        'WARNING': '\033[93m',
        'DEBUG': '\033[90m',
        'INFO': '\033[94m',
        'DEFAULT': '\033[97m',
    }
    def format(self, record):
        level_color = self.COLORS.get(record.levelname, '')
        reset = self.COLORS['RESET']
        module_name = record.name.split('.')[-1].upper()
        if module_name in ['ROOT', '__MAIN__']:
            module_name = 'SISTEMA'
        module_color = self.MODULE_COLORS.get(module_name, self.MODULE_COLORS['DEFAULT'])
        level_icon = {
            'DEBUG': '🐛',
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'ERROR': '❌',
            'CRITICAL': '💀',
        }.get(record.levelname, '📌')
        icon_color = {
            'DEBUG': '\033[90m',
            'INFO': '\033[94m',
            'WARNING': '\033[93m',
            'ERROR': '\033[91m',
            'CRITICAL': '\033[91m',
        }.get(record.levelname, '\033[97m')
        time_str = self.formatTime(record, '%H:%M:%S')
        colored_time = f"\033[90m{time_str}\033[0m"
        msg = record.getMessage()
        msg_color = {
            'DEBUG': '\033[90m',
            'INFO': '\033[94m',
            'WARNING': '\033[93m',
            'ERROR': '\033[91m',
            'CRITICAL': '\033[91m',
        }.get(record.levelname, '\033[97m')
        return (
            f"{colored_time} "
            f"{icon_color}{level_icon}{reset} "
            f"{module_color}{module_name:<10}{reset} "
            f"{msg_color}{msg}{reset}"
        )
    def formatTime(self, record, datefmt=None):
        return datetime.fromtimestamp(record.created).strftime(datefmt or '%H:%M:%S')

def setup_logging():
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(ColoredFormatter())
    root_logger.addHandler(console_handler)
    log_dir = os.path.join(BASE_DIR, 'log')
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'UltimateXnova.log')
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    root_logger.addHandler(file_handler)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('httpcore').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.INFO)
    logging.getLogger('asyncio').setLevel(logging.WARNING)
    logging.getLogger('apscheduler').setLevel(logging.WARNING)
    logger = logging.getLogger(__name__)
    logger.info("✅ Logging configurado con colores")
    return logger

logger = setup_logging()

print("=" * 70)
print(f"{Colors.BOLD}{Colors.CYAN}🚀 INICIANDO PROYECTO XNOVA...{Colors.RESET}")
print("=" * 70)

warnings.filterwarnings("ignore")
os.environ["PYTHONWARNINGS"] = "ignore"

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler, JobQueue
)
from telegram.request import HTTPXRequest
from telegram.error import NetworkError, TimedOut, RetryAfter

sys.path.append(os.path.dirname(__file__))

TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    print(f"{Colors.RED}❌ ERROR: La variable de entorno TOKEN no esta definida.{Colors.RESET}")
    print("   Ejecuta: export TOKEN='tu_token_aqui'")
    sys.exit(1)

try:
    ADMIN_USER_ID = int(os.environ.get("ADMIN_USER_ID", "0"))
except ValueError:
    ADMIN_USER_ID = 0
if ADMIN_USER_ID == 0:
    ADMIN_USER_ID = 7470037078
    print(f"{Colors.YELLOW}⚠️ ADMIN_USER_ID no definido, usando valor por defecto: 7470037078{Colors.RESET}")

VERSION = "v3.5.8"

# ===== DUMMY GLOBAL PARA PROCESAR MISIONES (NUNCA SERÁ NONE) =====
async def procesar_misiones_completadas_dummy(universo_id=None, bot=None):
    return []

procesar_misiones_completadas = procesar_misiones_completadas_dummy

# ========== IMPORTAR MODULOS ==========
try:
    from auth_system import (
        es_admin_global, obtener_universos, start_auth_handler,
        auth_callback_handler, obtener_conversation_handlers_auth,
        seleccionar_universo_handler as auth_seleccionar_universo,
        listar_universos_handler as auth_listar_universos,
    )
    USAR_AUTH_SIMPLE = True
except ImportError:
    USAR_AUTH_SIMPLE = False
    def es_admin_global(user_id): return user_id == ADMIN_USER_ID
    def obtener_universos(): return []
    async def start_auth_handler(update, context): await update.message.reply_text("🔓 SISTEMA INICIADO")
    async def auth_callback_handler(update, context): pass
    def obtener_conversation_handlers_auth(): return []
    async def auth_seleccionar_universo(update, context): pass
    async def auth_listar_universos(update, context): pass

try:
    from menus import (
        menu_principal, menu_mop, menu_recursos_handler,
        menu_cuenta_principal, menu_mis_datos, menu_estadisticas_completas,
        menu_cambiar_contrasena, cerrar_sesion, menu_galaxia,
        galaxia_selector_handler, ver_todas_colas_handler,
        menu_inventario_cofres,
        obtener_conversation_handler_cambiar_contrasena,
        obtener_conversation_handler_cambiar_nombre
    )
except ImportError:
    async def menu_principal(update, context): pass
    async def menu_mop(update, context): pass
    async def menu_recursos_handler(update, context): pass
    async def menu_cuenta_principal(update, context): pass
    async def menu_mis_datos(update, context): pass
    async def menu_estadisticas_completas(update, context): pass
    async def menu_cambiar_contrasena(update, context): pass
    async def cerrar_sesion(update, context): pass
    async def menu_galaxia(update, context): pass
    async def galaxia_selector_handler(update, context): pass
    async def ver_todas_colas_handler(update, context): pass
    async def menu_inventario_cofres(update, context): pass
    def obtener_conversation_handler_cambiar_contrasena(): return None
    def obtener_conversation_handler_cambiar_nombre(): return None

try:
    from mercado import mercado_principal, mercado_callback_handler, obtener_conversation_handlers_mercado
except ImportError:
    async def mercado_principal(update, context): pass
    async def mercado_callback_handler(update, context): pass
    def obtener_conversation_handlers_mercado(): return []

try:
    from baneo import menu_baneos_principal, menu_baneos_callback_handler, obtener_conversation_handlers_baneo
except ImportError:
    async def menu_baneos_principal(update, context): pass
    async def menu_baneos_callback_handler(update, context): pass
    def obtener_conversation_handlers_baneo(): return []

# 🔥 FLOTA con ConversationHandler de cantidad personalizada
try:
    from flota import menu_flota_principal, obtener_conversation_handler_personalizar_flota
except ImportError:
    async def menu_flota_principal(update, context): pass
    def obtener_conversation_handler_personalizar_flota(): return None

# 🛡️ DEFENSA con ConversationHandler de cantidad personalizada + handlers específicos
try:
    from defensa import (
        menu_defensa_principal,
        submenu_defensa,
        confirmar_construccion_defensa_handler,
        comprar_defensa_handler,
        ver_cola_defensa_handler,
        cancelar_construccion_defensa_handler,
        obtener_conversation_handler_personalizar_defensa
    )
    DEFENSA_HANDLERS_DISPONIBLES = True
    logger.info("✅ defensa.py cargado con handlers completos")
except ImportError as e:
    DEFENSA_HANDLERS_DISPONIBLES = False
    logger.warning(f"⚠️ defensa.py incompleto: {e}")
    async def menu_defensa_principal(update, context): pass
    async def submenu_defensa(update, context): pass
    async def confirmar_construccion_defensa_handler(update, context): pass
    async def comprar_defensa_handler(update, context): pass
    async def ver_cola_defensa_handler(update, context): pass
    async def cancelar_construccion_defensa_handler(update, context): pass
    def obtener_conversation_handler_personalizar_defensa(): return None

try:
    from edificios import menu_edificios_principal, modificar_nivel_menu
except ImportError:
    async def menu_edificios_principal(update, context): pass
    async def modificar_nivel_menu(update, context): pass

# 🔬 INVESTIGACIONES - Ahora importamos TODOS los handlers que necesitamos
try:
    from investigaciones import (
        menu_investigaciones_principal,
        submenu_investigacion,
        confirmar_investigacion_handler,
        iniciar_investigacion_handler,
        ver_cola_investigacion_handler,
        cancelar_investigacion_handler,
    )
    INVESTIGACIONES_HANDLERS_DISPONIBLES = True
    logger.info("✅ investigaciones.py cargado con handlers completos")
except ImportError as e:
    INVESTIGACIONES_HANDLERS_DISPONIBLES = False
    logger.warning(f"⚠️ investigaciones.py incompleto: {e}")
    async def menu_investigaciones_principal(update, context): pass
    async def submenu_investigacion(update, context): pass
    async def confirmar_investigacion_handler(update, context): pass
    async def iniciar_investigacion_handler(update, context): pass
    async def ver_cola_investigacion_handler(update, context): pass
    async def cancelar_investigacion_handler(update, context): pass

try:
    from oficiales import menu_oficiales_principal, oficial_callback_handler
except ImportError:
    async def menu_oficiales_principal(update, context): pass
    async def oficial_callback_handler(update, context): pass

# ========== ALIANZA ==========
try:
    from alianza import (
        menu_alianza_principal,
        alianza_callback_handler,
        obtener_conversation_handlers as obtener_conversation_handlers_alianza
    )
    ALIANZA_DISPONIBLE = True
    logger.info("✅ Alianza cargado correctamente")
except ImportError as e:
    ALIANZA_DISPONIBLE = False
    logger.warning(f"⚠️ Alianza no disponible: {e}")
    async def menu_alianza_principal(update, context): pass
    async def alianza_callback_handler(update, context): pass
    def obtener_conversation_handlers_alianza(): return []

try:
    from puntuacion import (
        menu_puntuacion,
        puntuacion_callback_handler,
        actualizar_cache_todos_universos
    )
    PUNTUACION_DISPONIBLE = True
    logger.info("✅ Puntuación/Ranking cargado correctamente")
except ImportError as e:
    PUNTUACION_DISPONIBLE = False
    logger.warning(f"⚠️ Puntuación/Ranking no disponible: {e}")
    async def menu_puntuacion(update, context): pass
    async def puntuacion_callback_handler(update, context): pass
    def actualizar_cache_todos_universos(): pass

# ================= SISTEMA DE MISIONES Y GUERRA (CLÁSICO) =================
try:
    from sistema_misiones import (
        menu_misiones_principal,
        misiones_callback_handler,
        menu_guerra,
        guerra_callback_handler,
        hay_guerra_activa,
    )
    from sistema_misiones.handlers import obtener_conversation_handler_misiones

    try:
        from sistema_misiones import procesar_misiones_completadas as real_procesar_misiones
        if real_procesar_misiones is not None and callable(real_procesar_misiones):
            procesar_misiones_completadas = real_procesar_misiones
            logger.info("✅ procesar_misiones_completadas importada correctamente desde sistema_misiones")
        else:
            logger.warning("⚠️ procesar_misiones_completadas en sistema_misiones es None o no callable, usando dummy")
            procesar_misiones_completadas = procesar_misiones_completadas_dummy
    except ImportError:
        logger.warning("⚠️ procesar_misiones_completadas no disponible en sistema_misiones, usando dummy")
        procesar_misiones_completadas = procesar_misiones_completadas_dummy

    MISIONES_NUEVO_SISTEMA = True
    logger.info("✅ Nuevo sistema de misiones y guerra cargado correctamente")
except ImportError as e:
    MISIONES_NUEVO_SISTEMA = False
    logger.warning(f"⚠️ Nuevo sistema de misiones y guerra no disponible: {e}")
    async def menu_misiones_principal(update, context):
        await update.callback_query.edit_message_text("❌ Sistema de misiones no disponible.")
    async def misiones_callback_handler(update, context):
        pass
    async def menu_guerra(update, context):
        await update.callback_query.edit_message_text("❌ Guerra no disponible.")
    async def guerra_callback_handler(update, context):
        pass
    def hay_guerra_activa(universo_id):
        return False
    def obtener_conversation_handler_misiones():
        return None

# ================= 🆕 SISTEMA DE GUERRA AVANZADA (INDEPENDIENTE) =================
try:
    from guerra import (
        war_menu,
        war_callback_handler,
        hay_guerra_activa as war_hay_guerra_activa,
        procesar_guerras_finalizadas,
        procesar_guerras_background
    )
    GUERRA_AVANZADA_DISPONIBLE = True
    logger.info("✅ Sistema de guerra avanzada cargado correctamente")
except ImportError as e:
    GUERRA_AVANZADA_DISPONIBLE = False
    logger.warning(f"⚠️ Sistema de guerra avanzada no disponible: {e}")
    async def war_menu(update, context):
        if update.callback_query:
            await update.callback_query.edit_message_text("❌ Sistema de guerra avanzada no disponible.")
    async def war_callback_handler(update, context):
        if update.callback_query:
            await update.callback_query.answer("❌ Sistema de guerra avanzada no disponible.", show_alert=True)
    def war_hay_guerra_activa(universo_id):
        return False
    def procesar_guerras_finalizadas(universo_id):
        return []
    async def procesar_guerras_background(context):
        pass

# ================= 🆕 ADMINISTRACIÓN DE GUERRA =================
try:
    from admin_guerra import obtener_conversation_handlers_admin_guerra
    ADMIN_GUERRA_DISPONIBLE = True
    logger.info("✅ Admin guerra cargado correctamente")
except ImportError as e:
    ADMIN_GUERRA_DISPONIBLE = False
    logger.warning(f"⚠️ Admin guerra no disponible: {e}")
    def obtener_conversation_handlers_admin_guerra():
        return []

try:
    from sistema_misiones import (
        menu_ranking,
        ranking_callback_handler,
        menu_recolector_escombros,
        recolector_callback_handler,
        menu_extraccion_mo,
        exmo_callback_handler
    )
    logger.info("✅ Nuevos módulos de misiones cargados correctamente")
except ImportError as e:
    logger.warning(f"⚠️ Nuevos módulos de misiones no disponibles: {e}")

# ================= SISTEMA DE TIEMPO REAL =================
try:
    from sistema_tiempo_real import (
        inicializar_tiempo_real,
        procesar_tiempo_real_background,
        verificar_auto_reboot,
        GestorTiempoReal,
        GestorAutoReboot,
        obtener_estado_auto_reboot
    )
    TIEMPO_REAL_DISPONIBLE = True
    logger.info("✅ Sistema de tiempo real cargado correctamente")
except ImportError as e:
    TIEMPO_REAL_DISPONIBLE = False
    logger.warning(f"⚠️ Sistema de tiempo real no disponible: {e}")

try:
    from razas_facciones import menu_razas, menu_facciones, razas_facciones_callback_handler
except ImportError:
    async def menu_razas(update, context): pass
    async def menu_facciones(update, context): pass
    async def razas_facciones_callback_handler(update, context): pass

try:
    from referidos import menu_referidos_handler, referidos_callback_handler
except ImportError:
    async def menu_referidos_handler(update, context): pass
    async def referidos_callback_handler(update, context): pass

try:
    from recompensa_diaria import menu_recompensa_diaria, reclamar_recompensa_handler
except ImportError:
    async def menu_recompensa_diaria(update, context): pass
    async def reclamar_recompensa_handler(update, context): pass

# ========== PANEL ADMIN ==========
try:
    from panel_admin import (
        panel_admin_menu,
        admin_universos_handler,
        admin_usuarios_handler,
        admin_gestionar_admins_handler,
        admin_regalos_menu,
        admin_mantenimiento_handler,
        admin_estadisticas_handler,
        admin_sistema_menu,
        admin_galaxias_menu,
        admin_galaxia_toggle,
        admin_galaxia_reiniciar,
        admin_galaxia_reiniciar_confirmar,
        mostrar_estado_banco,
        admin_modulos_panel,
        admin_modulo_toggle,
        admin_modulos_batalla,
        reboot_server,
        obtener_conversation_handler_resetear_contrasena,
        obtener_conversation_handler_resetear_usuario,
        obtener_conversation_handler_pull_mensaje,
        obtener_conversation_handler_crear_universo,
        admin_crear_universo_inicio,
        admin_crear_universo_recibir_nombre,
        admin_crear_universo_cancelar,
        admin_toggle_universo,
        admin_toggle_universo_ejecutar,
        obtener_conversation_handler_editar_universo
    )
    logger.info("✅ Panel admin cargado correctamente")
except ImportError as e:
    logger.warning(f"⚠️ Panel admin no disponible: {e}")
    async def panel_admin_menu(update, context): pass
    async def admin_universos_handler(update, context): pass
    async def admin_usuarios_handler(update, context): pass
    async def admin_gestionar_admins_handler(update, context): pass
    async def admin_regalos_menu(update, context): pass
    async def admin_mantenimiento_handler(update, context): pass
    async def admin_estadisticas_handler(update, context): pass
    async def admin_sistema_menu(update, context): pass
    async def admin_galaxias_menu(update, context): pass
    async def admin_galaxia_toggle(update, context): pass
    async def admin_galaxia_reiniciar(update, context): pass
    async def admin_galaxia_reiniciar_confirmar(update, context): pass
    async def mostrar_estado_banco(update, context): pass
    async def admin_modulos_panel(update, context): pass
    async def admin_modulo_toggle(update, context): pass
    async def admin_modulos_batalla(update, context): pass
    async def reboot_server(update, context): pass
    def obtener_conversation_handler_resetear_contrasena(): return None
    def obtener_conversation_handler_resetear_usuario(): return None
    def obtener_conversation_handler_pull_mensaje(): return None
    def obtener_conversation_handler_crear_universo(): return None
    async def admin_crear_universo_inicio(update, context): pass
    async def admin_crear_universo_recibir_nombre(update, context): pass
    async def admin_crear_universo_cancelar(update, context): pass
    async def admin_toggle_universo(update, context): pass
    async def admin_toggle_universo_ejecutar(update, context): pass
    def obtener_conversation_handler_editar_universo(): return None

try:
    from admin_usuarios import (
        admin_agregar_admin_inicio,
        seleccionar_usuario_admin,
        seleccionar_rol_admin,
        confirmar_agregar_admin,
        admin_remover_admin_menu,
        admin_remover_admin_ejecutar,
        admin_pendientes_handler
    )
except ImportError:
    async def admin_agregar_admin_inicio(update, context): pass
    async def seleccionar_usuario_admin(update, context): pass
    async def seleccionar_rol_admin(update, context): pass
    async def confirmar_agregar_admin(update, context): pass
    async def admin_remover_admin_menu(update, context): pass
    async def admin_remover_admin_ejecutar(update, context): pass
    async def admin_pendientes_handler(update, context): pass

# ========== ADMIN ANUNCIOS ==========
try:
    from admin_anuncios import (
        enviar_anuncio_menu,
        seleccionar_alcance_anuncio,
        obtener_conversation_handler_anuncios
    )
    ADMIN_ANUNCIOS_DISPONIBLE = True
    logger.info("✅ Admin anuncios cargado correctamente")
except ImportError as e:
    ADMIN_ANUNCIOS_DISPONIBLE = False
    logger.warning(f"⚠️ Admin anuncios no disponible: {e}")
    async def enviar_anuncio_menu(update, context): pass
    async def seleccionar_alcance_anuncio(update, context): pass
    def obtener_conversation_handler_anuncios(): return None

# ========== ADMIN MONEDAS, RECURSOS, EDIFICIOS, FLOTA, DEFENSA, INVESTIGACIONES ==========
try:
    from admin_monedas import menu_regalar_monedas, obtener_conversation_handler_monedas
    ADMIN_MONEDAS_DISPONIBLE = True
    logger.info("✅ Admin monedas cargado correctamente")
except ImportError as e:
    ADMIN_MONEDAS_DISPONIBLE = False
    logger.warning(f"⚠️ Admin monedas no disponible: {e}")
    async def menu_regalar_monedas(update, context): pass
    def obtener_conversation_handler_monedas(): return None

try:
    from admin_recursos import menu_regalar_recursos, obtener_conversation_handler_recursos
    ADMIN_RECURSOS_DISPONIBLE = True
    logger.info("✅ Admin recursos cargado correctamente")
except ImportError as e:
    ADMIN_RECURSOS_DISPONIBLE = False
    logger.warning(f"⚠️ Admin recursos no disponible: {e}")
    async def menu_regalar_recursos(update, context): pass
    def obtener_conversation_handler_recursos(): return None

try:
    from admin_edificios import menu_regalar_edificio, obtener_conversation_handler_edificios
    ADMIN_EDIFICIOS_DISPONIBLE = True
    logger.info("✅ Admin edificios cargado correctamente")
except ImportError as e:
    ADMIN_EDIFICIOS_DISPONIBLE = False
    logger.warning(f"⚠️ Admin edificios no disponible: {e}")
    async def menu_regalar_edificio(update, context): pass
    def obtener_conversation_handler_edificios(): return None

try:
    from admin_flota import menu_regalar_flota, obtener_conversation_handler_flota
    ADMIN_FLOTA_DISPONIBLE = True
    logger.info("✅ Admin flota cargado correctamente")
except ImportError as e:
    ADMIN_FLOTA_DISPONIBLE = False
    logger.warning(f"⚠️ Admin flota no disponible: {e}")
    async def menu_regalar_flota(update, context): pass
    def obtener_conversation_handler_flota(): return None

try:
    from admin_defensa import menu_regalar_defensa, obtener_conversation_handler_defensa
    ADMIN_DEFENSA_DISPONIBLE = True
    logger.info("✅ Admin defensa cargado correctamente")
except ImportError as e:
    ADMIN_DEFENSA_DISPONIBLE = False
    logger.warning(f"⚠️ Admin defensa no disponible: {e}")
    async def menu_regalar_defensa(update, context): pass
    def obtener_conversation_handler_defensa(): return None

try:
    from admin_investigaciones import menu_regalar_investigacion, obtener_conversation_handler_investigaciones
    ADMIN_INVESTIGACIONES_DISPONIBLE = True
    logger.info("✅ Admin investigaciones cargado correctamente")
except ImportError as e:
    ADMIN_INVESTIGACIONES_DISPONIBLE = False
    logger.warning(f"⚠️ Admin investigaciones no disponible: {e}")
    async def menu_regalar_investigacion(update, context): pass
    def obtener_conversation_handler_investigaciones(): return None

try:
    from admin_reboot import reboot_handler, reboot_confirm, reboot_cancel
except ImportError:
    async def reboot_handler(update, context): pass
    async def reboot_confirm(update, context): pass
    async def reboot_cancel(update, context): pass

# ========== TICKETS Y REPORTES DE BUGS ==========
try:
    from tickets import tickets_callback_handler
except ImportError:
    async def tickets_callback_handler(update, context): pass

try:
    from reportes_bugs import reportes_callback_handler
except ImportError:
    async def reportes_callback_handler(update, context): pass

try:
    from noticia import menu_noticias_admin, menu_noticias_global, menu_noticias_universo, noticias_callback_handler, obtener_conversation_handlers_noticias
except ImportError:
    async def menu_noticias_admin(update, context): pass
    async def menu_noticias_global(update, context): pass
    async def menu_noticias_universo(update, context): pass
    async def noticias_callback_handler(update, context): pass
    def obtener_conversation_handlers_noticias(): return []

# ========== MANTENIMIENTO ==========
try:
    from mantenimiento import (
        admin_activar_mantenimiento,
        admin_desactivar_mantenimiento,
        admin_cambiar_mensaje_mantenimiento,
        admin_activar_mantenimiento_global,
        admin_desactivar_mantenimiento_global,
        admin_cambiar_mensaje_global,
        admin_activar_mantenimiento_universo,
        admin_desactivar_mantenimiento_universo,
        universo_en_mantenimiento,
        obtener_conversation_handlers_mantenimiento
    )
except ImportError:
    async def admin_activar_mantenimiento(update, context): pass
    async def admin_desactivar_mantenimiento(update, context): pass
    async def admin_cambiar_mensaje_mantenimiento(update, context): pass
    async def admin_activar_mantenimiento_global(update, context): pass
    async def admin_desactivar_mantenimiento_global(update, context): pass
    async def admin_cambiar_mensaje_global(update, context): pass
    async def admin_activar_mantenimiento_universo(update, context): pass
    async def admin_desactivar_mantenimiento_universo(update, context): pass
    async def universo_en_mantenimiento(universo_id): return False, ""
    def obtener_conversation_handlers_mantenimiento(): return []

# ========== COMERCIANTE (ConversationHandler + fallback legacy) ==========
try:
    from comerciante import (
        comerciante_callback_handler,
        obtener_conversation_handlers_comerciante,
        comerciante_inicio,
    )
    COMERCIANTE_DISPONIBLE = True
    logger.info("✅ Comerciante cargado correctamente")
except ImportError as e:
    COMERCIANTE_DISPONIBLE = False
    logger.warning(f"⚠️ Comerciante no disponible: {e}")
    async def comerciante_callback_handler(update, context): pass
    def obtener_conversation_handlers_comerciante(): return []
    async def comerciante_inicio(update, context): pass

# ================= 🏦 BANCO (NUEVA ESTRUCTURA DE 3 ARCHIVOS) =================

# 1. BANCO PRINCIPAL (SIEMPRE NECESARIO)
try:
    from banco_principal import (
    menu_banco_principal,
    obtener_conversation_handlers_banco,
    inicializar_archivos_banco,
    admin_panel,
    configurar_tarjeta_inicio,
    ver_historial_banco,
    ver_detalle_admin,
    transferencias_inicio,
    transferencia_nueva_inicio,
    transferencia_seleccionar_origen,
    transferencia_seleccionar_destino,
    transferencia_confirmar,
    obtener_pendientes,
    gestionar_admins,
    agregar_admin_inicio,
    editar_admin,
    editar_campo_admin,
    admin_ver_mis_tarjetas,
    configurar_tasa_inicio,
    reiniciar_banco_confirmar,
    reiniciar_banco_ejecutar,
    ver_todas_tarjetas_telefonos,
    cmd_eliminar_tarjeta,
    cmd_eliminar_telefono,
    migrar_datos_banco
)
    BANCO_PRINCIPAL_DISPONIBLE = True
    logger.info("✅ Banco principal cargado correctamente")
except ImportError as e:
    BANCO_PRINCIPAL_DISPONIBLE = False
    logger.error(f"❌ Error crítico cargando banco_principal: {e}")
    async def menu_banco_principal(update, context): pass
    def obtener_conversation_handlers_banco(): return []
    async def inicializar_archivos_banco(universo_id): pass
    async def admin_panel(update, context): pass
    async def configurar_tarjeta_inicio(update, context): pass
    async def ver_historial_banco(update, context): pass
    async def ver_detalle_admin(update, context): pass
    async def transferencias_inicio(update, context): pass
    async def transferencia_nueva_inicio(update, context): pass
    async def transferencia_seleccionar_origen(update, context): pass
    async def transferencia_seleccionar_destino(update, context): pass
    async def transferencia_confirmar(update, context): pass
    async def obtener_pendientes(update, context): pass
    async def gestionar_admins(update, context): pass
    async def agregar_admin_inicio(update, context): pass
    async def editar_admin(update, context): pass
    async def editar_campo_admin(update, context): pass
    async def admin_ver_mis_tarjetas(update, context): pass
    async def configurar_tasa_inicio(update, context): pass
    async def reiniciar_banco_confirmar(update, context): pass
    async def reiniciar_banco_ejecutar(update, context): pass
    async def ver_todas_tarjetas_telefonos(update, context): pass
    async def cmd_eliminar_tarjeta(update, context): pass
    async def cmd_eliminar_telefono(update, context): pass
    async def migrar_datos_banco(universo_id): pass

# 2. INVERSIÓN (OPCIONAL)
try:
    from banco_inversion import inversion_handler
    INVERSION_DISPONIBLE = True
    logger.info("✅ Módulo de inversión cargado correctamente")
except ImportError as e:
    INVERSION_DISPONIBLE = False
    inversion_handler = None
    logger.warning(f"⚠️ Módulo de inversión no disponible: {e}")

# 3. RETIRO (OPCIONAL)
try:
    from banco_retiro import retiro_handler, confirmar_retiro_admin, rechazar_retiro_admin
    RETIRO_DISPONIBLE = True
    logger.info("✅ Módulo de retiro cargado correctamente")
except ImportError as e:
    RETIRO_DISPONIBLE = False
    retiro_handler = None
    async def confirmar_retiro_admin(update, context): pass
    async def rechazar_retiro_admin(update, context): pass
    logger.warning(f"⚠️ Módulo de retiro no disponible: {e}")

# ===== 🔥 NUEVA IMPORTACIÓN: CONTINUAR PENDIENTES (REENVÍO DE FOTO) =====
try:
    from continuar_pendientes import continuar_pendientes_handler
    CONTINUAR_PENDIENTES_DISPONIBLE = True
    logger.info("✅ Módulo continuar_pendientes cargado correctamente")
except ImportError as e:
    CONTINUAR_PENDIENTES_DISPONIBLE = False
    continuar_pendientes_handler = None
    logger.warning(f"⚠️ Módulo continuar_pendientes no disponible: {e}")

# ========== LUNA ==========
try:
    from luna import (
        menu_luna_principal,
        luna_callback_handler,
        inicializar_archivos_luna
    )
    LUNA_DISPONIBLE = True
    logger.info("✅ Luna cargado correctamente")
except ImportError as e:
    LUNA_DISPONIBLE = False
    logger.warning(f"⚠️ Luna no disponible: {e}")
    async def menu_luna_principal(update, context): pass
    async def luna_callback_handler(update, context): pass
    def inicializar_archivos_luna(universo_id): pass

# ========== ESPIONAJE ==========
try:
    from espionaje import (
        menu_espionaje_principal,
        espionaje_callback_handler,
        obtener_conversation_handlers_espionaje,
        procesar_espionaje_background
    )
    ESPIONAJE_DISPONIBLE = True
    logger.info("✅ Espionaje cargado correctamente")
except ImportError as e:
    ESPIONAJE_DISPONIBLE = False
    logger.warning(f"⚠️ Espionaje no disponible: {e}")
    async def menu_espionaje_principal(update, context): pass
    async def espionaje_callback_handler(update, context): pass
    def obtener_conversation_handlers_espionaje(): return []
    async def procesar_espionaje_background(context): pass

# ========== RECOLECTOR ==========
try:
    from recolector import (
        menu_recolector_escombros,
        recolector_callback_handler,
        obtener_conversation_handlers_recolector,
        obtener_coordenadas_con_escombros,
        recolectar_escombros,
        puede_recolectar,
        guardar_escombros_orbita,
        obtener_escombros_orbita
    )
    RECOLECTOR_DISPONIBLE = True
    logger.info("✅ Recolector de escombros cargado correctamente")
except ImportError as e:
    RECOLECTOR_DISPONIBLE = False
    logger.warning(f"⚠️ Recolector de escombros no disponible: {e}")
    async def menu_recolector_escombros(update, context): pass
    async def recolector_callback_handler(update, context): pass
    def obtener_conversation_handlers_recolector(): return []
    def obtener_coordenadas_con_escombros(user_id, universo_id): return []
    def recolectar_escombros(user_id, coords, nave, universo_id): return False, "", {}
    def puede_recolectar(user_id, universo_id): return True, 0, ""
    def guardar_escombros_orbita(coords, escombros, universo_id): return True
    def obtener_escombros_orbita(coords, universo_id): return {}

# ========== EXTRACCIÓN MO ==========
try:
    from misiones_luna import (
        menu_extraccion_mo,
        extraccion_callback_handler,
        obtener_conversation_handlers_misiones_luna,
        procesar_extraccion_background
    )
    EXTRACCION_MO_DISPONIBLE = True
    logger.info("✅ Extracción de MO cargado correctamente")
except ImportError as e:
    EXTRACCION_MO_DISPONIBLE = False
    logger.warning(f"⚠️ Extracción de MO no disponible: {e}")
    async def menu_extraccion_mo(update, context): pass
    async def extraccion_callback_handler(update, context): pass
    def obtener_conversation_handlers_misiones_luna(): return []
    async def procesar_extraccion_background(context): pass

# ========== RIFAS ==========
try:
    from rifas import (
        comando_rifas_global,
        rifas_callback_handler,
        obtener_conversation_handlers_rifas,
        programar_verificacion_rifas,
        crear_tablas_rifas,
        verificar_y_finalizar_rifas,
        registrar_handlers_rifas_completos
    )
    RIFAS_DISPONIBLE = True
    logger.info("✅ Sistema de rifas cargado correctamente")
except ImportError as e:
    RIFAS_DISPONIBLE = False
    logger.warning(f"⚠️ Sistema de rifas no disponible: {e}")
    async def comando_rifas_global(update, context): pass
    async def rifas_callback_handler(update, context): pass
    def obtener_conversation_handlers_rifas(): return []
    async def programar_verificacion_rifas(app): pass
    async def crear_tablas_rifas(universo_id): pass
    async def verificar_y_finalizar_rifas(context): pass
    def registrar_handlers_rifas_completos(application): pass

# ========== REINICIO AUTOMÁTICO ==========
try:
    from auto_reboot import programar_auto_reboot
    AUTO_REBOOT_DISPONIBLE = True
    logger.info("✅ Módulo de reinicio automático cargado")
except ImportError as e:
    AUTO_REBOOT_DISPONIBLE = False
    logger.warning(f"⚠️ Módulo de reinicio automático NO disponible: {e}")
    async def programar_auto_reboot(app):
        logger.warning("⚠️ Auto-reboot no disponible")

# ========== SISTEMA DE SINCRONIZACIÓN CON GITHUB ==========
try:
    from sync_manager import mostrar_mensaje_post_reinicio, limpiar_mantenimiento_al_inicio
    GITHUB_SYNC_DISPONIBLE = True
    logger.info("✅ Sincronización con GitHub cargada correctamente")
except ImportError as e:
    GITHUB_SYNC_DISPONIBLE = False
    logger.warning(f"⚠️ Sincronización con GitHub no disponible: {e}")
    async def mostrar_mensaje_post_reinicio(app):
        pass
    def limpiar_mantenimiento_al_inicio():
        pass

# ========== ⚔️ PASE DE BATALLA ==========
try:
    from pase_batalla import (
        menu_pase_batalla,
        pase_callback_handler,
        registrar_handlers_pase,
        verificar_reinicio
    )
    PASE_BATALLA_DISPONIBLE = True
    logger.info("✅ Pase de Batalla cargado correctamente")
except ImportError as e:
    PASE_BATALLA_DISPONIBLE = False
    logger.warning(f"⚠️ Pase de Batalla no disponible: {e}")
    async def menu_pase_batalla(update, context): pass
    async def pase_callback_handler(update, context): pass
    def registrar_handlers_pase(): return []
    def verificar_reinicio(*args): pass

# ========== CALLBACK HANDLER GENERAL ==========
from callback_handler import callback_handler

# ============================================================
# MANEJADOR GLOBAL DE ERRORES
# ============================================================
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update is None:
        logger.error(f"⚠️ Excepción no controlada (update=None): {context.error}")
        import traceback
        traceback.print_exception(type(context.error), context.error, context.error.__traceback__)
        return
    logger.error(f"⚠️ Excepción no controlada: {context.error}")
    logger.error(f"Update: {update}")
    import traceback
    traceback.print_exception(type(context.error), context.error, context.error.__traceback__)
    if update.callback_query:
        try:
            await update.callback_query.answer(
                "❌ Ocurrió un error. Revisa los logs.",
                show_alert=True
            )
        except Exception as e:
            logger.error(f"❌ Error al responder al callback_query: {e}")

# ============================================================
# 🔒 FIX: WRAPPER SEGURO PARA JOBS (EVITA 'NoneType' object can't be awaited)
# ============================================================
def make_safe_job(func, name):
    """
    Envuelve un callback de JobQueue para que sea seguro con funciones síncronas.

    - Si `func` es async def → la llama directamente con await.
    - Si `func` es sync def  → la ejecuta en asyncio.to_thread (evita el crash).
    - Cualquier excepción se loggea pero NO rompe el JobQueue.

    Esto previene el error:
        TypeError: 'NoneType' object can't be awaited
    que ocurre cuando PTB hace `await self.callback(context)` y el callback
    es síncrono (retorna None en lugar de una coroutine).
    """
    async def wrapper(context):
        try:
            if asyncio.iscoroutinefunction(func):
                await func(context)
            else:
                logger.warning(
                    f"⚠️ Job '{name}' tiene callback SÍNCRONO. "
                    f"Ejecutando en asyncio.to_thread para evitar crash."
                )
                await asyncio.to_thread(func, context)
        except Exception as e:
            logger.error(f"❌ Error en job '{name}': {e}")
            import traceback
            traceback.print_exc()
    wrapper.__name__ = f"safe_job_{name}"
    return wrapper

# ========== MAIN ==========
def main():
    pid_file = check_single_instance()
    if pid_file is None:
        sys.exit(1)

    # ═══ v7.33 — PARIDAD WEB → BOT: datos reales (costos/stats/requisitos)
    # del XNova web aplicados a edificios, investigaciones, naves, defensas
    # y oficiales ANTES de registrar los handlers. A prueba de fallos: si
    # algo falla el bot arranca igual y lo registra. ═══
    try:
        import paridad
        informe = paridad.aplicar_paridad()
        for k, v in informe.items():
            print(f"{Colors.CYAN}🌐 paridad {k}: {v}{Colors.RESET}")
    except Exception as _pe:
        print(f"{Colors.YELLOW}⚠️ Paridad web no aplicada: {_pe}{Colors.RESET}")

    try:
        import requests
        response = requests.post(f"https://api.telegram.org/bot{TOKEN}/deleteWebhook", timeout=5)
        print(f"{Colors.GREEN}✅ Webhook eliminado: {response.json()}{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.YELLOW}⚠️ No se pudo eliminar webhook: {e}{Colors.RESET}")

    print(f"{Colors.BOLD}{Colors.CYAN}🚀 Iniciando Proyect XNOVA...{Colors.RESET}")

    request = HTTPXRequest(connection_pool_size=8, connect_timeout=120, read_timeout=120)
    app = Application.builder().token(TOKEN).request(request).build()

    app.add_error_handler(error_handler)
    logger.info("✅ Error handler global registrado")

    # ═══ v7.33 — SEGURIDAD: rate limiter global (grupo -1, corre ANTES de
    # todos los handlers): corta el flood de mensajes/botones por usuario.
    # Los admins no tienen límite. Bloqueos auditados en SQLite. ═══
    try:
        from telegram.ext import MessageHandler as _MH, TypeHandler as _TH
        from seguridad import limitador_telegram as _lim
        app.add_handler(_TH(_lim), group=-1)
        logger.info("🔒 Rate limiter global de seguridad activo (grupo -1)")
    except Exception as _se:
        logger.warning(f"⚠️ Rate limiter no activado: {_se}")

    # 🔥 LIMPIAR MANTENIMIENTO TEMPORAL AL INICIO
    try:
        limpiar_mantenimiento_al_inicio()
        logger.info("🧹 Mantenimiento temporal limpiado al inicio del bot.")
    except Exception as e:
        logger.error(f"❌ Error limpiando mantenimiento temporal: {e}")

    if app.job_queue is None:
        logger.warning("⚠️ JobQueue es None, creando manualmente...")
        app.job_queue = JobQueue()
        app.job_queue.set_application(app)
        app.job_queue.start()
        logger.info("✅ JobQueue creado e iniciado manualmente")
    else:
        app.job_queue.start()
        logger.info("✅ JobQueue iniciado correctamente")

    # ========== INICIALIZAR TIEMPO REAL ==========
    if TIEMPO_REAL_DISPONIBLE:
        try:
            universos = obtener_universos()
            for universo in universos:
                universo_id = universo.get("id")
                if universo_id:
                    inicializar_tiempo_real(universo_id)
                    logger.info(f"⏱️ Tiempo real inicializado para universo {universo_id}")
            logger.info("✅ Sistema de tiempo real inicializado correctamente")
        except Exception as e:
            logger.error(f"❌ Error inicializando tiempo real: {e}")

    # ========== VERIFICAR AUTO-REBOOT AL INICIO ==========
    if TIEMPO_REAL_DISPONIBLE:
        try:
            gestor = GestorAutoReboot()
            if gestor.debe_reiniciar():
                logger.info("⏱️ El servidor debió reiniciarse mientras estaba offline. Registrando...")
                gestor.registrar_reinicio()
        except Exception as e:
            logger.error(f"❌ Error verificando auto-reboot al inicio: {e}")

    # ========== RECTIFICAR COORDENADAS ==========
    try:
        from galaxia import rectificar_coordenadas_todos
        rectificar_coordenadas_todos()
        logger.info("✅ Rectificación de coordenadas completada.")
    except Exception as e:
        logger.error(f"❌ Error durante la rectificación de coordenadas: {e}")

    # ========== INICIALIZAR LUNAS ==========
    if LUNA_DISPONIBLE:
        try:
            universos = obtener_universos()
            for universo in universos:
                universo_id = universo.get("id")
                if universo_id:
                    inicializar_archivos_luna(universo_id)
                    logger.info(f"🌙 Archivos de luna inicializados para universo {universo_id}")
            logger.info("✅ Inicialización de lunas completada.")
        except Exception as e:
            logger.error(f"❌ Error durante la inicialización de lunas: {e}")

    # ========== INICIALIZAR RIFAS ==========
    if RIFAS_DISPONIBLE:
        try:
            universos = obtener_universos()
            for universo in universos:
                universo_id = universo.get("id")
                if universo_id:
                    crear_tablas_rifas(universo_id)
                    logger.info(f"🎰 Tablas de rifas inicializadas para universo {universo_id}")
            logger.info("✅ Inicialización de rifas completada.")
        except Exception as e:
            logger.error(f"❌ Error durante la inicialización de rifas: {e}")

    # ========== INICIALIZAR CONFIGURACIÓN DE MÓDULOS ==========
    try:
        from modulos_config import cargar_config
        universos = obtener_universos()
        for universo in universos:
            universo_id = universo.get("id")
            if universo_id:
                cargar_config(universo_id)
                logger.info(f"🛠️ Configuración de módulos inicializada para universo {universo_id}")
        logger.info("✅ Inicialización de módulos completada.")
    except ImportError as e:
        logger.warning(f"⚠️ Módulo modulos_config no disponible: {e}")
    except Exception as e:
        logger.error(f"❌ Error durante la inicialización de módulos: {e}")

    # ========== 🌍 ASEGURAR QUE EXISTE AL MENOS UN UNIVERSO ==========
    try:
        universos = obtener_universos()
        if not universos:
            logger.info("🌍 No hay universos, creando universo por defecto (ID: 1)")
            from auth_system import inicializar_universo_si_no_existe
            inicializar_universo_si_no_existe(1, "Universo Primigenio")
            logger.info("✅ Universo por defecto creado.")
    except Exception as e:
        logger.error(f"❌ Error al verificar/crear universo por defecto: {e}")

    # ========== 🔥 MIGRAR DATOS DEL BANCO (UNA SOLA VEZ AL INICIO) ==========
    try:
        from banco_principal import migrar_datos_banco
        universos = obtener_universos()
        for universo in universos:
            universo_id = universo.get("id")
            if universo_id:
                migrar_datos_banco(universo_id)
                logger.info(f"✅ Migración de datos del banco completada para universo {universo_id}")
        logger.info("✅ Migración de datos del banco ejecutada correctamente (una sola vez)")
    except Exception as e:
        logger.error(f"❌ Error en migración de datos del banco: {e}")

    # ========== REGISTRO DE HANDLERS ==========
    # Comandos
    app.add_handler(CommandHandler("start", start_auth_handler))

    # ===== HANDLER DE /cancelar CON LIMPIEZA DE CONVERSACIONES =====
    async def cancelar_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Cancela TODAS las conversaciones activas y limpia los datos temporales.
        """
        universo_id = context.user_data.get('universo_id')

        context.user_data.clear()
        context.conversation_data.clear()

        if universo_id is not None:
            context.user_data['universo_id'] = universo_id

        await update.message.reply_text(
            "✅ <b>Todas las conversaciones han sido canceladas.</b>\n\n"
            "Puedes volver al menú principal con /start o continuar con cualquier otra acción.",
            parse_mode="HTML"
        )

        return ConversationHandler.END

    app.add_handler(CommandHandler("cancelar", cancelar_handler))

    app.add_handler(CommandHandler("eliminar_tarjeta", cmd_eliminar_tarjeta))
    app.add_handler(CommandHandler("eliminar_telefono", cmd_eliminar_telefono))
    logger.info("✅ Comandos de eliminación de tarjetas y teléfonos registrados")

    # ===== COMANDO DE PRUEBA PARA PRODUCCIÓN =====
    async def test_produccion(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        universo_id = context.user_data.get('universo_id')
        if not universo_id:
            try:
                from database import get_current_universo
                universo_id = get_current_universo()
            except:
                universo_id = 1
        try:
            from recursos import actualizar_recursos_tiempo
            res = actualizar_recursos_tiempo(user_id, universo_id)
            texto = (
                f"🔍 <b>PRUEBA DE PRODUCCIÓN</b>\n\n"
                f"⏱️ Minutos transcurridos: {res['minutos']:.2f}\n"
                f"📦 Producido:\n"
                f"   🔩 Metal: +{res['producido']['metal']}\n"
                f"   💎 Cristal: +{res['producido']['cristal']}\n"
                f"   🧪 Deuterio: +{res['producido']['deuterio']}\n"
                f"⚡ Energía disponible: {res['energia_disponible']:.2f}\n"
                f"📊 Estado: {res['estado']}\n\n"
                f"<i>Si ves números positivos, la producción funciona correctamente.</i>"
            )
            await update.message.reply_text(texto, parse_mode="HTML")
        except Exception as e:
            await update.message.reply_text(f"❌ Error en prueba: {e}")

    app.add_handler(CommandHandler("testprod", test_produccion))
    logger.info("✅ Comando de prueba de producción /testprod registrado")

    # ===== 🆕 COMANDO PARA GUERRA AVANZADA =====
    if GUERRA_AVANZADA_DISPONIBLE:
        async def guerra_avanzada_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
            """Comando para acceder al sistema de guerra avanzada."""
            class FakeQuery:
                def __init__(self, message, from_user):
                    self.message = message
                    self.from_user = from_user
                async def answer(self): pass
                async def edit_message_text(self, text, reply_markup, parse_mode):
                    await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
            fake_update = update
            fake_update.callback_query = FakeQuery(update.message, update.effective_user)
            await war_menu(fake_update, context)
        app.add_handler(CommandHandler("guerra_avanzada", guerra_avanzada_command))
        app.add_handler(CommandHandler("guerra", guerra_avanzada_command))
        logger.info("✅ Comandos /guerra_avanzada y /guerra registrados (sistema avanzado)")

    # ===== 🆕 COMANDO PARA INVENTARIO =====
    app.add_handler(CommandHandler("inventario", menu_inventario_cofres))
    logger.info("✅ Comando /inventario registrado")

    # ========== ConversationHandlers ==========
    for handler in obtener_conversation_handlers_auth():
        app.add_handler(handler)

    for handler in obtener_conversation_handlers_mercado():
        app.add_handler(handler)

    for handler in obtener_conversation_handlers_baneo():
        app.add_handler(handler)

    # 🔥 BANCO PRINCIPAL (SIEMPRE)
    if BANCO_PRINCIPAL_DISPONIBLE:
        try:
            banco_handlers = obtener_conversation_handlers_banco()
            logger.info(f"🧩 Handlers del banco principal obtenidos: {len(banco_handlers)}")
            for handler in banco_handlers:
                app.add_handler(handler)
                logger.info(f"   ✅ Handler añadido: {handler}")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers del banco principal: {e}")
    else:
        logger.error("❌ Banco principal no disponible, no se registran handlers")

    # 🔥 INVERSIÓN (OPCIONAL)
    if INVERSION_DISPONIBLE and inversion_handler is not None:
        try:
            app.add_handler(inversion_handler)
            logger.info("✅ Handler de inversión registrado")
        except Exception as e:
            logger.error(f"❌ Error registrando inversión: {e}")
    else:
        logger.warning("⚠️ Inversión no disponible, no se registra")

    # 🔥 RETIRO (OPCIONAL)
    if RETIRO_DISPONIBLE and retiro_handler is not None:
        try:
            app.add_handler(retiro_handler)
            logger.info("✅ Handler de retiro registrado")
        except Exception as e:
            logger.error(f"❌ Error registrando retiro: {e}")
    else:
        logger.warning("⚠️ Retiro no disponible, no se registra")

    # 🔥 CONTINUAR PENDIENTES (REENVÍO DE FOTO)
    if CONTINUAR_PENDIENTES_DISPONIBLE and continuar_pendientes_handler is not None:
        try:
            app.add_handler(continuar_pendientes_handler)
            logger.info("✅ Handler de continuar_pendientes registrado")
        except Exception as e:
            logger.error(f"❌ Error registrando continuar_pendientes: {e}")
    else:
        logger.warning("⚠️ Continuar pendientes no disponible, no se registra")

    # ========== ALIANZA ==========
    try:
        for handler in obtener_conversation_handlers_alianza():
            app.add_handler(handler)
        logger.info("✅ Handlers de alianza registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de alianza: {e}")

    # Anuncios
    try:
        handler_anuncios = obtener_conversation_handler_anuncios()
        if handler_anuncios:
            app.add_handler(handler_anuncios)
            logger.info("✅ Handler de anuncios registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de anuncios")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de anuncios: {e}")

    # ================= SISTEMA DE MISIONES (CLÁSICO) =================
    try:
        from sistema_misiones.handlers import obtener_conversation_handler_misiones
        handler_misiones = obtener_conversation_handler_misiones()
        if handler_misiones:
            app.add_handler(handler_misiones)
            logger.info("✅ Handler de misiones registrado (nuevo sistema)")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de misiones: {e}")

    # Espionaje
    try:
        for handler in obtener_conversation_handlers_espionaje():
            app.add_handler(handler)
        logger.info("✅ Handlers de espionaje registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de espionaje: {e}")

    # Recolector
    try:
        for handler in obtener_conversation_handlers_recolector():
            app.add_handler(handler)
        logger.info("✅ Handlers de recolector registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de recolector: {e}")

    # Extracción MO
    try:
        for handler in obtener_conversation_handlers_misiones_luna():
            app.add_handler(handler)
        logger.info("✅ Handlers de extracción de MO registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de extracción de MO: {e}")

    # ================= 🔥 RIFAS (REGISTRO UNIFICADO) =================
    if RIFAS_DISPONIBLE:
        try:
            registrar_handlers_rifas_completos(app)
            logger.info("✅ Handlers de rifas registrados correctamente (usando función unificada)")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers de rifas: {e}")
    else:
        logger.warning("⚠️ Rifas no disponible, no se registran handlers")

    # Admin handlers
    try:
        handler_monedas = obtener_conversation_handler_monedas()
        if handler_monedas:
            app.add_handler(handler_monedas)
            logger.info("✅ Handler de admin_monedas registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_monedas: {e}")

    try:
        handler_recursos = obtener_conversation_handler_recursos()
        if handler_recursos:
            app.add_handler(handler_recursos)
            logger.info("✅ Handler de admin_recursos registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_recursos: {e}")

    try:
        handler_edificios = obtener_conversation_handler_edificios()
        if handler_edificios:
            app.add_handler(handler_edificios)
            logger.info("✅ Handler de admin_edificios registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_edificios: {e}")

    try:
        handler_flota = obtener_conversation_handler_flota()
        if handler_flota:
            app.add_handler(handler_flota)
            logger.info("✅ Handler de admin_flota registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_flota: {e}")

    try:
        handler_defensa = obtener_conversation_handler_defensa()
        if handler_defensa:
            app.add_handler(handler_defensa)
            logger.info("✅ Handler de admin_defensa registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_defensa: {e}")

    try:
        handler_investigacion = obtener_conversation_handler_investigaciones()
        if handler_investigacion:
            app.add_handler(handler_investigacion)
            logger.info("✅ Handler de admin_investigaciones registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de admin_investigaciones: {e}")

    # Cambio de contraseña
    try:
        handler_cambiar_pass = obtener_conversation_handler_cambiar_contrasena()
        if handler_cambiar_pass:
            app.add_handler(handler_cambiar_pass)
            logger.info("✅ Handler de cambio de contraseña de usuario registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de cambio de contraseña de usuario")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de cambio de contraseña: {e}")

    # ✏️ CAMBIO DE NOMBRE DE USUARIO
    try:
        handler_cambiar_nombre = obtener_conversation_handler_cambiar_nombre()
        if handler_cambiar_nombre:
            app.add_handler(handler_cambiar_nombre)
            logger.info("✅ Handler de cambio de nombre de usuario registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de cambio de nombre de usuario")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de cambio de nombre: {e}")

    # Reseteo de contraseñas
    try:
        handler_reset_pass = obtener_conversation_handler_resetear_contrasena()
        if handler_reset_pass:
            app.add_handler(handler_reset_pass)
            logger.info("✅ Handler de reseteo de mi contraseña (admin) registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de reseteo de mi contraseña")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de reseteo de mi contraseña: {e}")

    try:
        handler_reset_user = obtener_conversation_handler_resetear_usuario()
        if handler_reset_user:
            app.add_handler(handler_reset_user)
            logger.info("✅ Handler de reseteo de usuario por ID (admin) registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de reseteo de usuario por ID")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de reseteo de usuario por ID: {e}")

    # ===== Sincronización con GitHub (SIN ConversationHandler) =====
    try:
        crear_univ_conv = obtener_conversation_handler_crear_universo()
        if crear_univ_conv:
            app.add_handler(crear_univ_conv)
            logger.info("✅ Handler de creación de universo registrado")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de GitHub: {e}")

    # ===== NUEVO: Handler para editar nombre de universo =====
    try:
        editar_univ_conv = obtener_conversation_handler_editar_universo()
        if editar_univ_conv:
            app.add_handler(editar_univ_conv)
            logger.info("✅ Handler de edición de nombre de universo registrado")
        else:
            logger.warning("⚠️ No se pudo obtener handler de edición de universo")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de edición de universo: {e}")

    # ========== 🆕 ADMIN GUERRA (ConversationHandlers) ==========
    if ADMIN_GUERRA_DISPONIBLE:
        try:
            for handler in obtener_conversation_handlers_admin_guerra():
                app.add_handler(handler)
                logger.info(f"   ✅ Handler de admin_guerra añadido: {handler}")
            logger.info("✅ Handlers de admin_guerra registrados")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers de admin_guerra: {e}")

    # 🔥 NUEVO: REGISTRO DE CONVERSATIONHANDLERS DE NOTICIAS (CORRECCIÓN)
    try:
        from noticia import obtener_conversation_handlers_noticias
        for handler in obtener_conversation_handlers_noticias():
            app.add_handler(handler)
            logger.info(f"   ✅ Handler de noticias añadido: {handler}")
        logger.info("✅ Handlers de noticias registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de noticias: {e}")

    # ========== 🎫 TICKETS Y REPORTES DE BUGS ==========
    try:
        from tickets import obtener_conversation_handlers_tickets
        for handler in obtener_conversation_handlers_tickets():
            app.add_handler(handler)
        logger.info("✅ Handlers de tickets registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de tickets: {e}")

    try:
        from reportes_bugs import obtener_conversation_handlers_reportes
        for handler in obtener_conversation_handlers_reportes():
            app.add_handler(handler)
        logger.info("✅ Handlers de reportes de bugs registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de reportes de bugs: {e}")

    # Mantenimiento
    try:
        from mantenimiento import obtener_conversation_handlers_mantenimiento
        handlers = obtener_conversation_handlers_mantenimiento()
        logger.info(f"📦 Handlers de mantenimiento obtenidos: {len(handlers)}")
        for handler in handlers:
            app.add_handler(handler)
            logger.info(f"   ✅ Handler de mantenimiento registrado: {handler}")
        logger.info("✅ Handlers de mantenimiento registrados")
    except Exception as e:
        logger.error(f"❌ Error registrando handlers de mantenimiento: {e}")
        try:
            from mantenimiento import (
                admin_activar_mantenimiento_global,
                admin_cambiar_mensaje_global,
                admin_activar_mantenimiento_universo,
                recibir_mensaje_mantenimiento,
                cancelar_mantenimiento,
                saltar_mantenimiento_callback,
                ESPERANDO_MENSAJE_MANTENIMIENTO
            )
            mantenimiento_conv = ConversationHandler(
                entry_points=[
                    CallbackQueryHandler(admin_activar_mantenimiento_global, pattern="^admin_mantenimiento_global_activar$"),
                    CallbackQueryHandler(admin_cambiar_mensaje_global, pattern="^admin_mantenimiento_global_mensaje$"),
                    CallbackQueryHandler(admin_activar_mantenimiento_universo, pattern="^admin_mantenimiento_universo_activar_")
                ],
                states={
                    ESPERANDO_MENSAJE_MANTENIMIENTO: [
                        MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje_mantenimiento),
                        CommandHandler("saltar", recibir_mensaje_mantenimiento),
                        CommandHandler("cancelar", cancelar_mantenimiento),
                        CallbackQueryHandler(saltar_mantenimiento_callback, pattern="^saltar_mantenimiento$")
                    ],
                },
                fallbacks=[
                    CommandHandler("cancelar", cancelar_mantenimiento),
                    CallbackQueryHandler(cancelar_mantenimiento, pattern="^admin_mantenimiento$")
                ],
                name="mantenimiento_activar",
                persistent=False
            )
            app.add_handler(mantenimiento_conv)
            logger.info("✅ Handler de mantenimiento registrado manualmente (fallback)")
        except Exception as e2:
            logger.error(f"❌ Error en fallback de mantenimiento: {e2}")

    # ========== 🛒 COMERCIANTE (ConversationHandler) ==========
    if COMERCIANTE_DISPONIBLE:
        try:
            for handler in obtener_conversation_handlers_comerciante():
                if handler is not None:
                    app.add_handler(handler)
                    logger.info(f"   ✅ Handler de comerciante añadido: {handler}")
            logger.info("✅ Handlers de COMERCIANTE registrados (ConversationHandler)")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers del comerciante: {e}")
    else:
        logger.warning("⚠️ Comerciante no disponible, no se registran handlers")

    # ========== ⚔️ PASE DE BATALLA ==========
    if PASE_BATALLA_DISPONIBLE:
        try:
            for handler in registrar_handlers_pase():
                app.add_handler(handler)
            logger.info("✅ Handlers del Pase de Batalla registrados")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers del Pase de Batalla: {e}")

    # ===== REGISTRAR HANDLER DE MISIONES DIARIAS (RECLAMAR RECOMPENSA) =====
    from misiones_diarias import misiones_diarias_callback_handler
    app.add_handler(CallbackQueryHandler(
        misiones_diarias_callback_handler,
        pattern="^(menu_misiones_diarias|mision_reclamar_|mision_donar_universo_|donar_)"
    ))
    logger.info("✅ Handler de misiones diarias (reclamar) registrado")

    # ===== 🆕 HANDLER DE CANTIDAD PERSONALIZADA DE FLOTA =====
    try:
        handler_personalizar_flota = obtener_conversation_handler_personalizar_flota()
        if handler_personalizar_flota:
            app.add_handler(handler_personalizar_flota)
            logger.info("✅ Handler de cantidad personalizada de flota registrado (ConversationHandler)")
        else:
            logger.warning("⚠️ No se pudo obtener handler de cantidad personalizada de flota")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de cantidad personalizada de flota: {e}")

    # ===== 🆕 HANDLER DE CANTIDAD PERSONALIZADA DE DEFENSA =====
    try:
        handler_personalizar_defensa = obtener_conversation_handler_personalizar_defensa()
        if handler_personalizar_defensa:
            app.add_handler(handler_personalizar_defensa)
            logger.info("✅ Handler de cantidad personalizada de defensa registrado (ConversationHandler)")
        else:
            logger.warning("⚠️ No se pudo obtener handler de cantidad personalizada de defensa")
    except Exception as e:
        logger.error(f"❌ Error registrando handler de cantidad personalizada de defensa: {e}")

    # ===== 🛡️ HANDLERS ESPECÍFICOS DE DEFENSA (ANTES DEL GENERAL) =====
    if DEFENSA_HANDLERS_DISPONIBLES:
        try:
            app.add_handler(CallbackQueryHandler(
                ver_cola_defensa_handler,
                pattern="^defensa_cola$"
            ))
            app.add_handler(CallbackQueryHandler(
                cancelar_construccion_defensa_handler,
                pattern="^defensa_cancelar_"
            ))
            app.add_handler(CallbackQueryHandler(
                confirmar_construccion_defensa_handler,
                pattern="^confirmar_defensa_"
            ))
            app.add_handler(CallbackQueryHandler(
                comprar_defensa_handler,
                pattern="^comprar_defensa_"
            ))
            app.add_handler(CallbackQueryHandler(
                submenu_defensa,
                pattern=r"^defensa_(?!cola$|cancelar_)"
            ))
            logger.info("✅ Handlers de DEFENSA registrados (cola/cancelar/confirmar/comprar/submenu)")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers de defensa: {e}")
    else:
        logger.warning("⚠️ defensa.py incompleto, no se registran handlers específicos")

    # ===== 🔥 MANEJADOR DE CALLBACKS DEL PULL DE GITHUB (ANTES DEL GENERAL) =====
    async def pull_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Delega los callbacks del pull a sync_manager."""
        try:
            from sync_manager import seleccionar_notificacion_pull
            return await seleccionar_notificacion_pull(update, context)
        except Exception as e:
            logger.error(f"❌ Error en pull_callback_handler: {e}")
            try:
                await update.callback_query.answer("❌ Error procesando la opción.", show_alert=True)
            except Exception:
                pass

    app.add_handler(CallbackQueryHandler(
        pull_callback_handler,
        pattern="^(pull_notificar_si|pull_notificar_no|pull_cancelar)$"
    ))
    logger.info("✅ Handler de callbacks del pull de GitHub registrado (ANTES del general)")

    # ===== 🆕 SISTEMA DE GUERRA AVANZADA (war_) - ANTES DEL GENERAL =====
    if GUERRA_AVANZADA_DISPONIBLE:
        app.add_handler(CallbackQueryHandler(war_callback_handler, pattern="^war_"))
        logger.info("✅ Handlers del sistema de guerra avanzada registrados (prefijo war_)")
    else:
        logger.warning("⚠️ Sistema de guerra avanzada no disponible, no se registran handlers")

    # ===== 🆕 MANEJADOR PARA EL MENÚ DE INVENTARIO - ANTES DEL GENERAL =====
    app.add_handler(CallbackQueryHandler(menu_inventario_cofres, pattern="^menu_inventario$"))
    logger.info("✅ Handler del inventario de cofres registrado")

    # ===== 🔬 HANDLERS DE INVESTIGACIONES (ANTES DEL GENERAL) =====
    if INVESTIGACIONES_HANDLERS_DISPONIBLES:
        try:
            app.add_handler(CallbackQueryHandler(
                confirmar_investigacion_handler,
                pattern="^confirmar_investigar_"
            ))
            app.add_handler(CallbackQueryHandler(
                iniciar_investigacion_handler,
                pattern="^construir_investigacion_"
            ))
            app.add_handler(CallbackQueryHandler(
                submenu_investigacion,
                pattern=r"^investigacion_(?!cancelar_)"
            ))
            app.add_handler(CallbackQueryHandler(
                ver_cola_investigacion_handler,
                pattern="^investigaciones_cola$"
            ))
            app.add_handler(CallbackQueryHandler(
                cancelar_investigacion_handler,
                pattern="^investigacion_cancelar_"
            ))
            logger.info("✅ Handlers de INVESTIGACIONES registrados (confirmar/iniciar/submenu/cola/cancelar)")
        except Exception as e:
            logger.error(f"❌ Error registrando handlers de investigaciones: {e}")
    else:
        logger.warning("⚠️ investigaciones.py no disponible, no se registran handlers específicos")

    # ===== MANEJADOR MANUAL PARA EL PULL DE GITHUB (TEXTO, CON FILTRO PERSONALIZADO) =====
    class PullPendingFilter(filters.BaseFilter):
        def filter(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
            return context.user_data.get('pull_pending', False) is True

    async def pull_mensaje_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if context.user_data.get('pull_pending'):
            from sync_manager import admin_recibir_mensaje_pull, admin_cancelar_pull
            if update.message.text and update.message.text.lower() == "/cancelar":
                await admin_cancelar_pull(update, context)
            else:
                await admin_recibir_mensaje_pull(update, context)
        else:
            return

    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE & PullPendingFilter(),
        pull_mensaje_handler,
        block=False
    ))
    app.add_handler(CommandHandler("cancelar", pull_mensaje_handler))
    logger.info("✅ Handler manual para pull de GitHub registrado (con filtro personalizado)")

    # ===== 📸 MANEJADOR PARA FOTOS DE INVERSIÓN =====
    from banco_inversion import recibir_foto_inversion
    app.add_handler(MessageHandler(filters.PHOTO, recibir_foto_inversion))
    logger.info("✅ Handler para fotos de inversión registrado")

    # ===== HANDLER GENERAL DE CALLBACKS (SIEMPRE AL FINAL) =====
    app.add_handler(CallbackQueryHandler(callback_handler))
    logger.info("✅ Handler general de callbacks registrado (AL FINAL)")

    # ========== TAREAS PROGRAMADAS ==========
    # 🔒 FIX: TODAS las tareas van envueltas en make_safe_job() para evitar
    # el error 'NoneType' object can't be awaited cuando alguna función importada
    # resulta ser síncrona (no async def).

    try:
        from edificios import procesar_colas_background as procesar_colas_edificios
        if procesar_colas_edificios is not None:
            app.job_queue.run_repeating(
                make_safe_job(procesar_colas_edificios, "colas_edificios"),
                interval=60, first=5
            )
            logger.info("✅ Tarea de colas de edificios programada (60s)")
        else:
            logger.warning("⚠️ procesar_colas_edificios es None, no se programó")
    except ImportError as e:
        logger.warning(f"⚠️ No se pudo importar procesar_colas_background desde edificios: {e}")

    try:
        from flota import procesar_colas_background as procesar_colas_flota
        if procesar_colas_flota is not None:
            app.job_queue.run_repeating(
                make_safe_job(procesar_colas_flota, "colas_flota"),
                interval=60, first=10
            )
            logger.info("✅ Tarea de colas de flota programada (60s)")
        else:
            logger.warning("⚠️ procesar_colas_flota es None, no se programó")
    except ImportError as e:
        logger.warning(f"⚠️ No se pudo importar procesar_colas_background desde flota: {e}")

    try:
        from defensa import procesar_colas_background as procesar_colas_defensa
        if procesar_colas_defensa is not None:
            app.job_queue.run_repeating(
                make_safe_job(procesar_colas_defensa, "colas_defensa"),
                interval=60, first=15
            )
            logger.info("✅ Tarea de colas de defensa programada (60s)")
        else:
            logger.warning("⚠️ procesar_colas_defensa es None, no se programó")
    except ImportError as e:
        logger.warning(f"⚠️ No se pudo importar procesar_colas_background desde defensa: {e}")

    try:
        from investigaciones import procesar_colas_background as procesar_colas_investigacion
        if procesar_colas_investigacion is not None:
            app.job_queue.run_repeating(
                make_safe_job(procesar_colas_investigacion, "colas_investigacion"),
                interval=60, first=20
            )
            logger.info("✅ Tarea de colas de investigación programada (60s)")
        else:
            logger.warning("⚠️ procesar_colas_investigacion es None, no se programó")
    except ImportError as e:
        logger.warning(f"⚠️ No se pudo importar procesar_colas_background desde investigaciones: {e}")

    # ===== PROCESAR MISIONES COMPLETADAS =====
    async def procesar_misiones_task(context):
        try:
            from database import get_current_universo
            func = procesar_misiones_completadas
            if func is None or not callable(func):
                logger.warning("⚠️ procesar_misiones_completadas no disponible, saltando tarea.")
                return
            universo_id = get_current_universo()
            if universo_id is None:
                logger.warning("⚠️ Universo no disponible, saltando.")
                return
            try:
                universo_id = int(universo_id)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ Universo ID no numérico: {universo_id}, usando 1")
                universo_id = 1
            if asyncio.iscoroutinefunction(func):
                await func(universo_id, bot=context.bot)
            else:
                await asyncio.to_thread(func, universo_id, bot=context.bot)
        except Exception as e:
            logger.error(f"❌ Error en procesar_misiones_task: {e}")
            import traceback
            traceback.print_exc()

    try:
        for job in app.job_queue.jobs():
            if job.name == "procesar_misiones":
                job.schedule_removal()
                logger.info("🔄 Tarea antigua de misiones eliminada")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo limpiar tareas antiguas: {e}")

    try:
        app.job_queue.run_repeating(
            procesar_misiones_task,
            interval=30,
            first=25,
            name="procesar_misiones"
        )
        logger.info("✅ Tarea de procesamiento de misiones programada (30s)")
    except Exception as e:
        logger.warning(f"⚠️ Error programando tarea de misiones: {e}")

    # ===== 🆕 PROCESAR GUERRAS FINALIZADAS (SISTEMA AVANZADO) =====
    if GUERRA_AVANZADA_DISPONIBLE:
        async def procesar_guerras_avanzadas_task(context):
            try:
                await procesar_guerras_background(context)
            except Exception as e:
                logger.error(f"❌ Error en tarea de guerras avanzadas: {e}")
                import traceback
                traceback.print_exc()

        try:
            app.job_queue.run_repeating(
                procesar_guerras_avanzadas_task,
                interval=60,
                first=35,
                name="procesar_guerras_avanzadas"
            )
            logger.info("✅ Tarea de procesamiento de GUERRAS AVANZADAS programada (60s)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando tarea de guerras avanzadas: {e}")
    else:
        logger.warning("⚠️ Guerra avanzada no disponible, tarea omitida")

    logger.info("✅ Sistema de guerra CLÁSICO (sistema_misiones) permanece activo")

    # Espionaje
    if ESPIONAJE_DISPONIBLE and procesar_espionaje_background is not None:
        try:
            app.job_queue.run_repeating(
                make_safe_job(procesar_espionaje_background, "espionaje"),
                interval=30, first=30
            )
            logger.info("✅ Tarea de espionaje programada (30s)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando espionaje: {e}")
    else:
        logger.warning("⚠️ Espionaje no disponible, tarea omitida")

    # Extracción MO
    if EXTRACCION_MO_DISPONIBLE and procesar_extraccion_background is not None:
        try:
            app.job_queue.run_repeating(
                make_safe_job(procesar_extraccion_background, "extraccion_mo"),
                interval=30, first=35
            )
            logger.info("✅ Tarea de extracción de MO programada (30s)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando extracción de MO: {e}")
    else:
        logger.warning("⚠️ Extracción MO no disponible, tarea omitida")

    # Extracción MO con wrapper seguro
    try:
        from sistema_misiones.misiones_luna import procesar_misiones_mo_background
        from database import get_current_universo

        async def mo_wrapper(context):
            try:
                from sistema_misiones.misiones_luna import procesar_misiones_mo_background as func
                if func is None or not callable(func):
                    logger.warning("⚠️ procesar_misiones_mo_background no disponible en tiempo de ejecución, saltando")
                    return
                universo = get_current_universo()
                if universo is None:
                    logger.warning("⚠️ Universo es None, saltando extracción MO")
                    return
                if asyncio.iscoroutinefunction(func):
                    await func(universo)
                else:
                    await asyncio.to_thread(func, universo)
                logger.info("🌑 Extracción MO procesada correctamente")
            except Exception as e:
                logger.error(f"Error en extracción MO: {e}")
                import traceback
                traceback.print_exc()

        app.job_queue.run_repeating(mo_wrapper, interval=60, first=50)
        logger.info("✅ Tarea de extracción MO programada (60s) con wrapper seguro")
    except Exception as e:
        logger.warning(f"⚠️ Error programando extracción MO: {e}")

    # Tiempo real
    if TIEMPO_REAL_DISPONIBLE and procesar_tiempo_real_background is not None:
        try:
            app.job_queue.run_repeating(
                make_safe_job(procesar_tiempo_real_background, "tiempo_real"),
                interval=30, first=55
            )
            logger.info("✅ Tarea de tiempo real programada (30s)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando tiempo real: {e}")
    else:
        logger.warning("⚠️ Tiempo real no disponible, tarea omitida")

    # Recursos
    try:
        from recursos import actualizar_todos_recursos
        if actualizar_todos_recursos is not None:
            app.job_queue.run_repeating(
                make_safe_job(actualizar_todos_recursos, "recursos"),
                interval=60, first=40
            )
            logger.info("✅ Tarea de recursos programada (60s)")
        else:
            logger.warning("⚠️ actualizar_todos_recursos es None, tarea omitida")
    except ImportError as e:
        logger.warning(f"⚠️ No se pudo importar actualizar_todos_recursos desde recursos: {e}")

    # Rifas
    if RIFAS_DISPONIBLE and verificar_y_finalizar_rifas is not None:
        try:
            app.job_queue.run_repeating(
                make_safe_job(verificar_y_finalizar_rifas, "rifas"),
                interval=60, first=45
            )
            logger.info("✅ Tarea de verificación de rifas programada (60s)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando rifas: {e}")
    else:
        logger.warning("⚠️ Rifa no disponible, tarea omitida")

    # Caché de puntuación
    if PUNTUACION_DISPONIBLE:
        try:
            async def actualizar_cache_wrapper(context):
                try:
                    universos = obtener_universos()
                    logger.info(f"🔄 Actualizando caché de puntuación para {len(universos)} universos...")
                    for universo in universos:
                        universo_id = universo.get("id")
                        if not universo_id:
                            continue
                        if not universo.get("activo", True):
                            logger.info(f"⏭️ Universo {universo_id} inactivo - saltando")
                            continue
                        await asyncio.to_thread(actualizar_cache_todos_universos)
                        logger.info(f"✅ Caché actualizado para universo {universo_id}")
                        await asyncio.sleep(1)
                    logger.info("✅ Actualización de caché completada para todos los universos")
                except Exception as e:
                    logger.error(f"❌ Error actualizando caché de todos los universos: {e}")

            app.job_queue.run_repeating(actualizar_cache_wrapper, interval=2100, first=60)
            logger.info("✅ Tarea de actualización de caché de puntuación programada (35min)")
        except Exception as e:
            logger.warning(f"⚠️ Error programando actualización de caché de puntuación: {e}")

    # Auto-reboot
    if AUTO_REBOOT_DISPONIBLE:
        try:
            asyncio.run(programar_auto_reboot(app))
            logger.info("✅ Reinicio automático programado correctamente")
        except Exception as e:
            logger.error(f"❌ Error programando auto-reboot: {e}")
    else:
        logger.warning("⚠️ Reinicio automático NO disponible")

    # ========== ⚔️ VERIFICAR REINICIO DEL PASE DE BATALLA ==========
    if PASE_BATALLA_DISPONIBLE:
        try:
            async def verificar_reinicios_pase(context):
                try:
                    universos = obtener_universos()
                    for u in universos:
                        if u.get("activo", True):
                            try:
                                verificar_reinicio(u["id"])
                            except Exception as e:
                                logger.error(f"Error verificando reinicio pase en universo {u['id']}: {e}")
                except Exception as e:
                    logger.error(f"Error en tarea de verificación de reinicio del pase: {e}")

            app.job_queue.run_repeating(verificar_reinicios_pase, interval=3600, first=60)
            logger.info("✅ Tarea de verificación de reinicio del Pase de Batalla programada (cada hora)")
        except Exception as e:
            logger.error(f"❌ Error programando verificación de reinicio del Pase de Batalla: {e}")

    # ========== MOSTRAR MENSAJE POST-REINICIO ==========
    try:
        asyncio.create_task(mostrar_mensaje_post_reinicio(app))
    except Exception as e:
        logger.warning(f"⚠️ No se pudo mostrar mensaje post-reinicio: {e}")

    # ========== INICIO DEL BOT ==========
    logger.info("▶️ Iniciando bot en modo POLLING...")

    try:
        app.run_polling()
    except Exception as e:
        logger.error(f"❌ Error en polling: {e}")
        traceback.print_exc()
    finally:
        if pid_file:
            try:
                os.unlink(PID_FILE)
                pid_file.close()
            except:
                pass

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n{Colors.RED}❌ Error fatal: {e}{Colors.RESET}")
        traceback.print_exc()
        try:
            if os.path.exists(PID_FILE):
                os.unlink(PID_FILE)
        except:
            pass
