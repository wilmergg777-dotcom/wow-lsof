#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import time
import asyncio
import subprocess
import shutil
import tarfile
import tempfile
import requests
import html
from datetime import datetime
from typing import Dict, Optional, Any, List

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes, ConversationHandler

from github_sync import (
    get_file_sha,
    get_branch_code,
    get_branch_data,
    is_sync_enabled,
    GITHUB_TOKEN,
    GITHUB_OWNER,
    GITHUB_REPO,
)
from log_config import setup_module_logger
from config import Config

from mantenimiento import (
    activar_mantenimiento_temporal,
    desactivar_mantenimiento_temporal,
    esta_mantenimiento_temporal_activo
)

from notificaciones_config import enviar_notificacion

from database import load_json, save_json
from auth_system import SESIONES_FILE, es_admin_global, obtener_username, enviar_menu_con_foto

from admin_anuncios import obtener_usuarios_todos_universos

logger = setup_module_logger(__name__)

# ================= DIRECTORIO BASE DEL PROYECTO =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Asegurar que el directorio existe
os.makedirs(BASE_DIR, exist_ok=True)

RESTART_FLAG_FILE = os.path.join(BASE_DIR, "restart_flag.json")
REBOOT_SIGNAL_FILE = "/tmp/ultimate_xnova_reboot.signal"
GITHUB_BRANCH = get_branch_code()

# Nuevo estado para la conversación
SELECCIONAR_NOTIFICACION = 100
ESPERANDO_MENSAJE_PULL = 101


# ================= HELPERS SEGUROS PARA CALLBACK_QUERY =================

async def _safe_answer(query, text: str = None, show_alert: bool = False):
    """
    🔒 Responde al callback_query de forma segura.
    Ignora errores de expiración ("Query is too old") sin romper el flujo.
    """
    try:
        if text:
            await query.answer(text, show_alert=show_alert)
        else:
            await query.answer()
    except Exception as e:
        logger.warning(f"⚠️ No se pudo responder al callback (query expirada): {e}")


async def _safe_edit(query, text: str, parse_mode: str = "HTML", reply_markup=None):
    """
    🔒 Edita el mensaje del callback de forma segura.
    Si falla (query expirada), intenta enviar un mensaje nuevo.
    """
    try:
        if reply_markup:
            await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
        else:
            await query.edit_message_text(text, parse_mode=parse_mode)
        return True
    except Exception as e:
        logger.warning(f"⚠️ No se pudo editar mensaje (query expirada): {e}")
        return False


# ================= FUNCIONES AUXILIARES DE GIT =================

def ejecutar_comando_git(comando: list, cwd: str = None) -> tuple:
    """Ejecuta un comando git en el directorio base del proyecto."""
    if cwd is None:
        cwd = BASE_DIR
    # Verificar que el directorio existe
    if not os.path.exists(cwd):
        logger.error(f"❌ El directorio {cwd} no existe. Creándolo...")
        try:
            os.makedirs(cwd, exist_ok=True)
            logger.info(f"✅ Directorio {cwd} creado.")
        except Exception as e:
            logger.error(f"❌ No se pudo crear el directorio {cwd}: {e}")
            return False, "", f"Directorio {cwd} no existe y no se pudo crear"
    try:
        result = subprocess.run(
            comando,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
            timeout=300
        )
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        logger.error(f"⏱️ Timeout ejecutando: {' '.join(comando)}")
        return False, "", "Timeout"
    except Exception as e:
        logger.error(f"❌ Error ejecutando git: {e}")
        return False, "", str(e)


def configurar_remoto_git() -> bool:
    """Configura el remoto de GitHub en el repositorio local."""
    if not GITHUB_TOKEN:
        logger.error("❌ GITHUB_TOKEN no configurado.")
        return False

    # Verificar que BASE_DIR existe
    if not os.path.exists(BASE_DIR):
        logger.error(f"❌ El directorio base {BASE_DIR} no existe. No se puede continuar.")
        return False

    # Cambiar al directorio base para todas las operaciones git
    try:
        os.chdir(BASE_DIR)
        logger.info(f"📂 Directorio cambiado a {BASE_DIR}")
    except OSError as e:
        logger.error(f"❌ No se pudo cambiar al directorio {BASE_DIR}: {e}")
        return False

    git_dir = os.path.join(BASE_DIR, ".git")
    if not os.path.exists(git_dir):
        logger.info("📁 No se encontró repositorio Git. Inicializando...")
        ok, stdout, stderr = ejecutar_comando_git(["git", "init"])
        if not ok:
            logger.error(f"❌ Error al inicializar repositorio: {stderr}")
            return False
        logger.info("✅ Repositorio Git inicializado.")

    remote_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_OWNER}/{GITHUB_REPO}.git"
    try:
        # Usar subprocess directamente con cwd para asegurar el directorio
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=False,
            cwd=BASE_DIR
        )
        if result.returncode == 0:
            subprocess.run(
                ["git", "remote", "set-url", "origin", remote_url],
                check=True,
                capture_output=True,
                cwd=BASE_DIR
            )
        else:
            subprocess.run(
                ["git", "remote", "add", "origin", remote_url],
                check=True,
                capture_output=True,
                cwd=BASE_DIR
            )
        logger.info("✅ Remoto de GitHub configurado con token.")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Error configurando remoto: {e.stderr}")
        return False


def hay_cambios_locales() -> bool:
    ok, stdout, stderr = ejecutar_comando_git(["git", "status", "--porcelain"])
    if not ok:
        logger.warning(f"⚠️ No se pudo verificar cambios locales: {stderr}")
        return False
    return bool(stdout.strip())


def obtener_commit_hash_remoto() -> Optional[str]:
    ok, stdout, stderr = ejecutar_comando_git(["git", "rev-parse", f"origin/{GITHUB_BRANCH}"])
    if ok:
        return stdout.strip()
    return None


def obtener_commit_hash_local() -> Optional[str]:
    ok, stdout, stderr = ejecutar_comando_git(["git", "rev-parse", "HEAD"])
    if ok:
        return stdout.strip()
    return None


def rama_remota_existe() -> bool:
    ok, stdout, stderr = ejecutar_comando_git(["git", "rev-parse", f"origin/{GITHUB_BRANCH}"])
    return ok


def obtener_archivos_ultimo_commit() -> List[str]:
    """
    🔥 CORREGIDO: obtiene solo archivos AÑADIDOS/MODIFICADOS/RENOMBRADOS/COPIADOS del último commit.
    Los archivos ELIMINADOS (status D) se EXCLUYEN aquí y aparecen solo en la lista de eliminados.
    Esto evita que un archivo eliminado aparezca duplicado en "Archivos subidos" y en "Archivos eliminados".
    """
    ok, stdout, stderr = ejecutar_comando_git(
        ["git", "show", "--name-status", "--format=", "HEAD"]
    )
    if not ok or not stdout:
        return []
    archivos = []
    for linea in stdout.split("\n"):
        linea = linea.strip()
        if not linea:
            continue
        partes = linea.split("\t")
        if len(partes) >= 2:
            status = partes[0].strip()
            # Excluir eliminados (D) → esos van a la lista de eliminados
            # A = Added, M = Modified, C = Copied, R = Renamed, T = Type changed
            if not status.startswith("D"):
                archivos.append(partes[1])
    return archivos


def obtener_archivos_eliminados_staged() -> List[str]:
    """
    🔥 NUEVO: Detecta los archivos que están marcados como eliminados (D) en el índice de Git.
    Se debe llamar DESPUÉS de `git add -A` y ANTES de `git commit`.
    Devuelve una lista de rutas de archivos eliminados.
    """
    try:
        ok, stdout, stderr = ejecutar_comando_git(
            ["git", "diff", "--cached", "--name-status", "--diff-filter=D"]
        )
        if not ok or not stdout:
            return []
        eliminados = []
        for linea in stdout.split("\n"):
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split("\t")
            if len(partes) >= 2:
                eliminados.append(partes[1])
        return eliminados
    except Exception as e:
        logger.warning(f"⚠️ No se pudieron detectar archivos eliminados (staged): {e}")
        return []


def obtener_archivos_eliminados_remoto() -> List[str]:
    """
    🔥 NUEVO: Detecta los archivos que existen en local (HEAD) pero NO en el remoto.
    Es decir, los que van a desaparecer del local al hacer reset --hard.
    Se debe llamar ANTES de `git reset --hard origin/rama`.
    Devuelve una lista de rutas de archivos que se eliminarán localmente.
    """
    try:
        ok, stdout, stderr = ejecutar_comando_git(
            ["git", "diff", "--name-status", "--diff-filter=D", "HEAD", f"origin/{GITHUB_BRANCH}"]
        )
        if not ok or not stdout:
            return []
        eliminados = []
        for linea in stdout.split("\n"):
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split("\t")
            if len(partes) >= 2:
                eliminados.append(partes[1])
        return eliminados
    except Exception as e:
        logger.warning(f"⚠️ No se pudieron detectar archivos eliminados (remoto): {e}")
        return []


def formatear_lista_eliminados(eliminados: List[str], max_mostrar: int = 10) -> str:
    """
    🔥 NUEVO: Formatea la lista de archivos eliminados para mostrar en el mensaje final.
    Devuelve un string vacío si no hay eliminados.
    """
    if not eliminados:
        return ""
    if len(eliminados) <= max_mostrar:
        lineas = "\n".join([f"   • <code>{html.escape(f)}</code>" for f in eliminados])
        return f"\n🗑️ <b>Archivos eliminados:</b>\n{lineas}\n"
    else:
        lineas = "\n".join([f"   • <code>{html.escape(f)}</code>" for f in eliminados[:max_mostrar]])
        restantes = len(eliminados) - max_mostrar
        return f"\n🗑️ <b>Archivos eliminados:</b>\n{lineas}\n   ... y {restantes} más\n"


# ================= DESCONEXIÓN Y NOTIFICACIONES =================

def desconectar_todos_usuarios() -> int:
    try:
        sesiones = load_json(SESIONES_FILE, {})
        contador = 0
        for uid, datos in sesiones.items():
            if datos.get("activa", False):
                datos["activa"] = False
                contador += 1
        if contador > 0:
            save_json(SESIONES_FILE, sesiones)
            logger.info(f"🔒 {contador} usuarios desconectados.")
        else:
            logger.info("🔒 No había sesiones activas.")
        return contador
    except Exception as e:
        logger.error(f"❌ Error desconectando usuarios: {e}")
        return 0


async def enviar_mensaje_masivo(texto: str, bot=None) -> int:
    try:
        usuarios_dict = obtener_usuarios_todos_universos()
        if not usuarios_dict:
            logger.info("📭 No hay usuarios para notificar.")
            return 0

        from telegram import Bot
        if bot is None:
            bot = Bot(token=Config.TOKEN)

        enviados = 0
        for universo_id, lista_usuarios in usuarios_dict.items():
            for uid in lista_usuarios:
                try:
                    await bot.send_message(chat_id=uid, text=texto, parse_mode="HTML")
                    enviados += 1
                    await asyncio.sleep(0.05)
                except Exception:
                    pass
        logger.info(f"📨 Mensaje masivo enviado a {enviados} usuarios.")
        return enviados
    except Exception as e:
        logger.error(f"❌ Error en envío masivo: {e}")
        return 0


# ================= REINICIO =================

def guardar_flag_reinicio(datos: Dict[str, Any]) -> bool:
    try:
        with open(RESTART_FLAG_FILE, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"❌ Error guardando flag: {e}")
        return False


def leer_flag_reinicio() -> Optional[Dict[str, Any]]:
    try:
        if os.path.exists(RESTART_FLAG_FILE):
            with open(RESTART_FLAG_FILE, "r", encoding="utf-8") as f:
                datos = json.load(f)
            os.remove(RESTART_FLAG_FILE)
            return datos
        return None
    except Exception as e:
        logger.error(f"❌ Error leyendo flag: {e}")
        return None


def reiniciar_bot():
    logger.info("🔄 Iniciando reinicio controlado...")
    try:
        desactivar_mantenimiento_temporal()
        logger.info("🧹 Mantenimiento temporal desactivado antes del reinicio.")
    except Exception as e:
        logger.error(f"❌ Error desactivando mantenimiento temporal: {e}")

    try:
        try:
            from auto_reboot import crear_senal_reinicio
            crear_senal_reinicio()
        except ImportError:
            os.makedirs("/tmp", exist_ok=True)
            with open(REBOOT_SIGNAL_FILE, "w") as f:
                f.write("manual_reboot\n")
    except Exception as e:
        logger.error(f"❌ Error creando señal de reinicio: {e}")

    time.sleep(1)
    sys.exit(0)


# ================= BACKUP DE DATOS =================

def comprimir_carpeta_data() -> Optional[str]:
    carpeta_origen = os.path.join(BASE_DIR, "data")
    if not os.path.exists(carpeta_origen):
        logger.error(f"❌ La carpeta data no existe")
        return None

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"data_backup_{timestamp}.tar.gz"
        ruta_completa = os.path.join(tempfile.gettempdir(), nombre_archivo)

        with tarfile.open(ruta_completa, "w:gz") as tar:
            tar.add(carpeta_origen, arcname="data")

        logger.info(f"✅ Carpeta data comprimida en {ruta_completa} ({os.path.getsize(ruta_completa)} bytes)")
        return ruta_completa
    except Exception as e:
        logger.error(f"❌ Error comprimiendo carpeta data: {e}")
        return None


def subir_respaldo_data(archivo_comprimido: str) -> bool:
    if not is_sync_enabled():
        logger.warning("⚠️ Sincronización desactivada")
        return False

    if not os.path.exists(archivo_comprimido):
        logger.error(f"❌ Archivo comprimido no encontrado: {archivo_comprimido}")
        return False

    branch = get_branch_data()
    nombre_remoto = "data_backup_latest.tar.gz"

    try:
        with open(archivo_comprimido, "rb") as f:
            contenido_bytes = f.read()

        sha_existente = get_file_sha(nombre_remoto, branch)
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }
        import base64
        content_b64 = base64.b64encode(contenido_bytes).decode("utf-8")

        payload = {
            "message": f"Backup de data/ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "content": content_b64,
            "branch": branch
        }
        if sha_existente:
            payload["sha"] = sha_existente

        url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/contents/{nombre_remoto}"
        response = requests.put(url, headers=headers, json=payload)
        if response.status_code in [200, 201]:
            logger.info(f"✅ Respaldo subido exitosamente: {nombre_remoto}")
            return True
        else:
            logger.error(f"❌ Error subiendo respaldo: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        logger.error(f"❌ Error subiendo respaldo: {e}")
        return False
    finally:
        try:
            os.remove(archivo_comprimido)
            logger.info(f"🧹 Archivo temporal eliminado: {archivo_comprimido}")
        except:
            pass


# ================= SUBIR CÓDIGO (PUSH) =================

async def subir_codigo(admin_id: int, notify=None, mensaje_commit: str = "Actualización automática") -> Dict[str, Any]:
    inicio = datetime.now()
    resultado = {
        "estado": "error",
        "subidos": [],
        "archivos": [],
        "eliminados": [],
        "errores": [],
        "duracion": 0,
        "timestamp": "",
        "mensaje_final": ""
    }

    if not is_sync_enabled():
        resultado["mensaje_final"] = "⚠️ Sincronización con GitHub desactivada"
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    if not configurar_remoto_git():
        resultado["mensaje_final"] = "❌ No se pudo configurar el remoto de GitHub."
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    if notify:
        await notify("🔍 Verificando estado del repositorio...")

    # Verificar si la rama local existe, si no, crearla
    ok, stdout, stderr = ejecutar_comando_git(["git", "rev-parse", "--verify", GITHUB_BRANCH])
    if not ok:
        logger.info(f"📌 La rama local '{GITHUB_BRANCH}' no existe. Creándola...")
        ok, stdout, stderr = ejecutar_comando_git(["git", "checkout", "-b", GITHUB_BRANCH])
        if not ok:
            error_escapado = html.escape(stderr)
            resultado["errores"].append(f"Error al crear la rama {GITHUB_BRANCH}: {error_escapado}")
            resultado["mensaje_final"] = f"❌ Error al crear la rama {GITHUB_BRANCH}: {error_escapado}"
            if notify:
                await notify(resultado["mensaje_final"])
            return resultado
        logger.info(f"✅ Rama '{GITHUB_BRANCH}' creada.")
        if notify:
            await notify(f"📌 Rama '{GITHUB_BRANCH}' creada localmente.")

    if not hay_cambios_locales():
        resultado["estado"] = "exito"
        resultado["mensaje_final"] = "✅ No hay cambios locales para subir."
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    if notify:
        await notify("📦 Agregando archivos y creando commit...")

    # 1. git add -A (detecta adiciones, modificaciones Y eliminaciones)
    ok, stdout, stderr = ejecutar_comando_git(["git", "add", "-A"])
    if not ok:
        error_escapado = html.escape(stderr)
        resultado["errores"].append(f"Error en git add: {error_escapado}")
        resultado["mensaje_final"] = f"❌ Error al agregar archivos: {error_escapado}"
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    # 🔥 NUEVO: Detectar archivos eliminados (staged) ANTES del commit
    archivos_eliminados = obtener_archivos_eliminados_staged()
    resultado["eliminados"] = archivos_eliminados
    if archivos_eliminados:
        logger.info(f"🗑️ {len(archivos_eliminados)} archivos marcados para eliminar del remoto:")
        for f in archivos_eliminados[:20]:
            logger.info(f"   - {f}")

    # NOTA: ya NO se fuerza la inclusión de data/themas_file_ids.json
    # La carpeta data/ está completamente ignorada

    # 2. git commit
    commit_msg = f"{mensaje_commit} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ok, stdout, stderr = ejecutar_comando_git(["git", "commit", "-m", commit_msg])
    if not ok:
        if "nothing to commit" in stderr:
            resultado["estado"] = "exito"
            resultado["mensaje_final"] = "✅ No hay cambios para commitear."
            if notify:
                await notify(resultado["mensaje_final"])
            return resultado
        error_escapado = html.escape(stderr)
        resultado["errores"].append(f"Error en git commit: {error_escapado}")
        resultado["mensaje_final"] = f"❌ Error al hacer commit: {error_escapado}"
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    archivos_modificados = obtener_archivos_ultimo_commit()
    resultado["archivos"] = archivos_modificados
    resultado["subidos"] = archivos_modificados

    commit_hash = stdout.strip().split()[1] if stdout else "desconocido"

    if notify:
        await notify(f"⬆️ Subiendo cambios a GitHub (commit: {html.escape(commit_hash[:8])})...")

    # 3. Intentar push, con reintento si hay rechazo
    push_exitoso = False
    intentos = 0
    max_intentos = 2

    while not push_exitoso and intentos < max_intentos:
        intentos += 1
        ok, stdout, stderr = ejecutar_comando_git(["git", "push", "-u", "origin", GITHUB_BRANCH])

        if ok:
            push_exitoso = True
            break

        # Análisis de errores (igual que antes)
        if "rejected" in stderr or "failed to push" in stderr:
            if "fetch first" in stderr or "remote contains work" in stderr or "non-fast-forward" in stderr:
                logger.warning("⚠️ Push rechazado porque el remoto tiene cambios. Intentando integrar cambios...")
                if notify:
                    await notify("🔄 El remoto tiene cambios. Haciendo pull --rebase para integrarlos...")

                ejecutar_comando_git(["git", "fetch", "origin"])
                ok_pull, stdout_pull, stderr_pull = ejecutar_comando_git(["git", "pull", "--rebase", "origin", GITHUB_BRANCH])
                if not ok_pull:
                    ejecutar_comando_git(["git", "rebase", "--abort"])
                    if "unrelated histories" in stderr_pull:
                        logger.warning("⚠️ Rebase falló por historias no relacionadas. Intentando merge con --allow-unrelated-histories...")
                        if notify:
                            await notify("⚠️ Las historias no están relacionadas. Intentando merge forzado...")
                        ok_pull, stdout_pull, stderr_pull = ejecutar_comando_git(
                            ["git", "pull", "--no-rebase", "--allow-unrelated-histories", "origin", GITHUB_BRANCH]
                        )
                        if not ok_pull:
                            logger.warning("⚠️ Pull con --allow-unrelated-histories falló. Intentando merge -X theirs...")
                            if notify:
                                await notify("⚠️ Hubo conflictos. Intentando resolver automáticamente...")
                            ok_merge, stdout_merge, stderr_merge = ejecutar_comando_git(
                                ["git", "merge", "-X", "theirs", f"origin/{GITHUB_BRANCH}"]
                            )
                            if not ok_merge:
                                ejecutar_comando_git(["git", "merge", "--abort"])
                                logger.warning("⚠️ Todas las estrategias de integración fallaron. Intentando force push...")
                                if notify:
                                    await notify("⚠️ No se pudo integrar cambios. Intentando FORCE PUSH (sobrescribirá el remoto)...")
                                ok_force, stdout_force, stderr_force = ejecutar_comando_git(
                                    ["git", "push", "-f", "origin", GITHUB_BRANCH]
                                )
                                if ok_force:
                                    logger.info("✅ Force push completado.")
                                    push_exitoso = True
                                    resultado["estado"] = "exito"
                                    archivos_final = obtener_archivos_ultimo_commit()
                                    resultado["archivos"] = archivos_final
                                    resultado["subidos"] = archivos_final
                                    msg_archivos = ""
                                    if archivos_final:
                                        max_mostrar = 10
                                        if len(archivos_final) <= max_mostrar:
                                            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos_final])
                                        else:
                                            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos_final[:max_mostrar]]) + f"\n   ... y {len(archivos_final)-max_mostrar} más"
                                    msg_eliminados = formatear_lista_eliminados(resultado.get("eliminados", []))
                                    resultado["mensaje_final"] = (
                                        f"✅ <b>SUBIDA COMPLETADA CON FORCE PUSH</b> 🚨\n\n"
                                        f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
                                        f"⏱️ Duración: {int((datetime.now() - inicio).total_seconds())}s\n"
                                        f"📦 Commit: {html.escape(commit_hash[:8])}\n"
                                        f"📤 Subido a la rama: <b>{html.escape(GITHUB_BRANCH)}</b>\n"
                                        f"{msg_archivos}"
                                        f"{msg_eliminados}\n"
                                        f"⚠️ <b>El remoto fue sobrescrito con la versión local.</b>\n"
                                        f"Si había cambios en GitHub, se perdieron."
                                    )
                                    if notify:
                                        await notify(resultado["mensaje_final"])
                                    return resultado
                                else:
                                    error_escapado = html.escape(stderr_force)
                                    resultado["errores"].append(f"Error en force push: {error_escapado}")
                                    resultado["mensaje_final"] = (
                                        f"❌ No se pudo subir el código incluso con force push.\n\n"
                                        f"📌 Detalle técnico:\n<code>{error_escapado}</code>\n\n"
                                        f"🔧 Para resolverlo manualmente, ejecuta en el servidor:\n"
                                        f"<code>git push -f origin {GITHUB_BRANCH}</code>"
                                    )
                                    if notify:
                                        await notify(resultado["mensaje_final"])
                                    return resultado
                            else:
                                logger.info("✅ Conflictos resueltos con merge -X theirs.")
                                if notify:
                                    await notify("✅ Conflictos resueltos automáticamente.")
                                ejecutar_comando_git(["git", "commit", "--no-edit"])
                                resultado["archivos"] = obtener_archivos_ultimo_commit()
                                resultado["subidos"] = resultado["archivos"]
                                continue
                        else:
                            logger.info("✅ Pull con --allow-unrelated-histories completado.")
                            if notify:
                                await notify("✅ Cambios integrados (historias fusionadas). Reintentando push...")
                            resultado["archivos"] = obtener_archivos_ultimo_commit()
                            resultado["subidos"] = resultado["archivos"]
                            continue
                    else:
                        logger.warning("⚠️ Rebase falló. Intentando merge...")
                        if notify:
                            await notify("⚠️ Rebase falló. Intentando merge para integrar cambios...")
                        ok_pull, stdout_pull, stderr_pull = ejecutar_comando_git(["git", "pull", "--no-rebase", "origin", GITHUB_BRANCH])
                        if not ok_pull:
                            logger.warning("⚠️ Pull normal falló. Intentando merge -X theirs...")
                            if notify:
                                await notify("⚠️ Hubo conflictos. Intentando resolver automáticamente...")
                            ok_merge, stdout_merge, stderr_merge = ejecutar_comando_git(
                                ["git", "merge", "-X", "theirs", f"origin/{GITHUB_BRANCH}"]
                            )
                            if not ok_merge:
                                ejecutar_comando_git(["git", "merge", "--abort"])
                                logger.warning("⚠️ Todas las estrategias de integración fallaron. Intentando force push...")
                                if notify:
                                    await notify("⚠️ No se pudo integrar cambios. Intentando FORCE PUSH (sobrescribirá el remoto)...")
                                ok_force, stdout_force, stderr_force = ejecutar_comando_git(
                                    ["git", "push", "-f", "origin", GITHUB_BRANCH]
                                )
                                if ok_force:
                                    logger.info("✅ Force push completado.")
                                    push_exitoso = True
                                    resultado["estado"] = "exito"
                                    archivos_final = obtener_archivos_ultimo_commit()
                                    resultado["archivos"] = archivos_final
                                    resultado["subidos"] = archivos_final
                                    msg_archivos = ""
                                    if archivos_final:
                                        max_mostrar = 10
                                        if len(archivos_final) <= max_mostrar:
                                            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos_final])
                                        else:
                                            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos_final[:max_mostrar]]) + f"\n   ... y {len(archivos_final)-max_mostrar} más"
                                    msg_eliminados = formatear_lista_eliminados(resultado.get("eliminados", []))
                                    resultado["mensaje_final"] = (
                                        f"✅ <b>SUBIDA COMPLETADA CON FORCE PUSH</b> 🚨\n\n"
                                        f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
                                        f"⏱️ Duración: {int((datetime.now() - inicio).total_seconds())}s\n"
                                        f"📦 Commit: {html.escape(commit_hash[:8])}\n"
                                        f"📤 Subido a la rama: <b>{html.escape(GITHUB_BRANCH)}</b>\n"
                                        f"{msg_archivos}"
                                        f"{msg_eliminados}\n"
                                        f"⚠️ <b>El remoto fue sobrescrito con la versión local.</b>\n"
                                        f"Si había cambios en GitHub, se perdieron."
                                    )
                                    if notify:
                                        await notify(resultado["mensaje_final"])
                                    return resultado
                                else:
                                    error_escapado = html.escape(stderr_force)
                                    resultado["errores"].append(f"Error en force push: {error_escapado}")
                                    resultado["mensaje_final"] = (
                                        f"❌ No se pudo subir el código incluso con force push.\n\n"
                                        f"📌 Detalle técnico:\n<code>{error_escapado}</code>\n\n"
                                        f"🔧 Para resolverlo manualmente, ejecuta en el servidor:\n"
                                        f"<code>git push -f origin {GITHUB_BRANCH}</code>"
                                    )
                                    if notify:
                                        await notify(resultado["mensaje_final"])
                                    return resultado
                            else:
                                logger.info("✅ Conflictos resueltos con merge -X theirs.")
                                if notify:
                                    await notify("✅ Conflictos resueltos automáticamente.")
                                ejecutar_comando_git(["git", "commit", "--no-edit"])
                                resultado["archivos"] = obtener_archivos_ultimo_commit()
                                resultado["subidos"] = resultado["archivos"]
                                continue
                        else:
                            logger.info("✅ Merge completado.")
                            if notify:
                                await notify("✅ Cambios integrados mediante merge. Reintentando push...")
                            resultado["archivos"] = obtener_archivos_ultimo_commit()
                            resultado["subidos"] = resultado["archivos"]
                            continue
                else:
                    error_escapado = html.escape(stderr)
                    resultado["errores"].append(f"Error en git push: {error_escapado}")
                    resultado["mensaje_final"] = f"❌ Error al subir a GitHub: {error_escapado}"
                    if notify:
                        await notify(resultado["mensaje_final"])
                    return resultado
            else:
                error_escapado = html.escape(stderr)
                resultado["errores"].append(f"Error en git push: {error_escapado}")
                resultado["mensaje_final"] = f"❌ Error al subir a GitHub: {error_escapado}"
                if notify:
                    await notify(resultado["mensaje_final"])
                return resultado
        else:
            error_escapado = html.escape(stderr)
            resultado["errores"].append(f"Error en git push: {error_escapado}")
            resultado["mensaje_final"] = f"❌ Error al subir a GitHub: {error_escapado}"
            if notify:
                await notify(resultado["mensaje_final"])
            return resultado

    if not push_exitoso:
        resultado["errores"].append("No se pudo subir después de varios intentos.")
        resultado["mensaje_final"] = "❌ No se pudo subir el código. Revisa los logs."
        if notify:
            await notify(resultado["mensaje_final"])
        return resultado

    fin = datetime.now()
    duracion = int((fin - inicio).total_seconds())

    msg_archivos = ""
    if resultado["archivos"]:
        max_mostrar = 10
        archivos = resultado["archivos"]
        if len(archivos) <= max_mostrar:
            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos])
        else:
            msg_archivos = "\n📋 <b>Archivos subidos:</b>\n" + "\n".join([f"   • <code>{html.escape(f)}</code>" for f in archivos[:max_mostrar]]) + f"\n   ... y {len(archivos)-max_mostrar} más"

    # 🔥 NUEVO: Añadir eliminados al mensaje si hay
    msg_eliminados = formatear_lista_eliminados(resultado.get("eliminados", []))

    resultado["estado"] = "exito"
    resultado["timestamp"] = fin.strftime("%d/%m/%Y %H:%M:%S")
    resultado["duracion"] = duracion
    resultado["mensaje_final"] = (
        f"✅ <b>SUBIDA COMPLETADA</b> 🎉\n\n"
        f"📅 {resultado['timestamp']}\n"
        f"⏱️ Duración: {duracion}s\n"
        f"📦 Commit: {html.escape(commit_hash[:8])}\n"
        f"📤 Subido a la rama: <b>{html.escape(GITHUB_BRANCH)}</b>\n"
        f"{msg_archivos}"
        f"{msg_eliminados}"
    )
    if notify:
        await notify(resultado["mensaje_final"])
    return resultado


# ================= BAJAR CÓDIGO (PULL FORZADO) CON OPCIÓN DE NOTIFICAR =================

async def bajar_codigo(admin_id: int, mensaje_novedades: str, notify=None, bot=None, notificar: bool = True) -> str:
    """
    Descarga el código desde GitHub.
    Si notificar es True, envía mensajes a usuarios y al grupo.
    Si notificar es False, omite todos los envíos masivos (solo informa al admin).
    """
    if not is_sync_enabled():
        return "⚠️ La sincronización con GitHub está desactivada"

    if not configurar_remoto_git():
        return "❌ No se pudo configurar el remoto de GitHub."

    inicio = datetime.now()

    if notify:
        await notify("⏳ Activando mantenimiento temporal...")
    activar_mantenimiento_temporal()

    mensaje_final = mensaje_novedades if mensaje_novedades and mensaje_novedades != "0" else "✅ Se realizaron correcciones en el servidor."
    mensaje_final_escapado = html.escape(mensaje_final)

    # ========== NOTIFICACIONES SOLO SI `notificar` ES True ==========
    if notificar:
        if bot:
            try:
                # Usamos el tópico "anuncios" (ID 66) que funciona
                await enviar_notificacion(
                    tipo="anuncios",
                    mensaje=f"📢 <b>Novedades del servidor</b>\n\n{mensaje_final_escapado}",
                    bot=bot,
                    parse_mode="HTML"
                )
                logger.info("📢 Mensaje de novedades enviado al grupo (tópico: anuncios).")
            except Exception as e:
                logger.error(f"❌ Error enviando notificación al grupo: {e}")
        else:
            logger.warning("⚠️ bot es None, no se envió notificación al grupo.")

        # Aviso masivo a usuarios
        aviso_inicial = (
            f"🔄 <b>ACTUALIZACIÓN DEL SERVIDOR</b>\n\n"
            f"{mensaje_final_escapado}\n\n"
            f"⏳ El servidor se está actualizando. Por favor, espera unos minutos.\n"
            f"🔄 Se reiniciará automáticamente cuando termine.\n\n"
            f"📌 Serás desconectado en breve. Vuelve a iniciar sesión después del reinicio."
        )
        await enviar_mensaje_masivo(aviso_inicial, bot)
        if notify:
            await notify("📢 Aviso de actualización enviado a todos los usuarios.")
    else:
        if notify:
            await notify("🔇 Notificaciones omitidas. No se enviaron mensajes a usuarios ni al grupo.")

    desconectados = desconectar_todos_usuarios()
    if notify:
        await notify(f"🔒 {desconectados} usuarios han sido desconectados.")

    # ========== PROCESO DE PULL (SIEMPRE SE EJECUTA) ==========
    try:
        if notify:
            await notify("📥 Descargando cambios desde GitHub...")

        # 🔥 fetch no-bloqueante con --depth=1
        # - asyncio.to_thread: evita bloquear el event loop de APScheduler
        # - --depth=1: descarga solo el último commit (10x más rápido)
        ok, stdout, stderr = await asyncio.to_thread(
            ejecutar_comando_git,
            ["git", "fetch", "--depth=1", "origin"]
        )
        if not ok:
            desactivar_mantenimiento_temporal()
            error_escapado = html.escape(stderr)
            return f"❌ Error al hacer fetch: {error_escapado}"

        if not rama_remota_existe():
            desactivar_mantenimiento_temporal()
            return f"⚠️ La rama remota '{html.escape(GITHUB_BRANCH)}' no existe. Sube código primero."

        remote_hash = obtener_commit_hash_remoto()
        local_hash = obtener_commit_hash_local()

        if remote_hash is None:
            desactivar_mantenimiento_temporal()
            return "❌ No se pudo obtener el hash del commit remoto."

        remote_hash_escapado = html.escape(remote_hash[:8]) if remote_hash else "none"
        local_hash_escapado = html.escape(local_hash[:8]) if local_hash else "none"

        if notify:
            await notify(f"🔍 Comparando: local={local_hash_escapado} -> remoto={remote_hash_escapado}")

        if local_hash == remote_hash:
            desactivar_mantenimiento_temporal()
            return f"✅ No hay cambios. Ambos están en {remote_hash_escapado}."

        # 🔥 NUEVO: Detectar archivos que se van a eliminar localmente ANTES del reset
        archivos_eliminados_pull = obtener_archivos_eliminados_remoto()
        if archivos_eliminados_pull:
            logger.info(f"🗑️ {len(archivos_eliminados_pull)} archivos se eliminarán de local:")
            for f in archivos_eliminados_pull[:20]:
                logger.info(f"   - {f}")

        if notify:
            await notify(f"🔄 Aplicando cambios remotos (reset --hard)...")
        ok, stdout, stderr = ejecutar_comando_git(["git", "reset", "--hard", f"origin/{GITHUB_BRANCH}"])
        if not ok:
            desactivar_mantenimiento_temporal()
            error_escapado = html.escape(stderr)
            return f"❌ Error al hacer reset: {error_escapado}"

        if notify:
            await notify("🧹 Limpiando archivos no trackeados...")
        subprocess.run(["git", "clean", "-fd"], check=False, capture_output=True, cwd=BASE_DIR)

        fin = datetime.now()
        duracion = int((fin - inicio).total_seconds())

        # 🔥 NUEVO: mensaje de éxito con eliminados si los hay
        msg_eliminados = formatear_lista_eliminados(archivos_eliminados_pull)

        msg_exito = (
            f"✅ <b>DESCARGA COMPLETADA</b> 🎉\n\n"
            f"📅 {fin.strftime('%d/%m/%Y %H:%M:%S')}\n"
            f"⏱️ Duración: {duracion}s\n"
            f"📦 Nuevo commit: {remote_hash_escapado}\n"
            f"{msg_eliminados}\n"
            f"🔄 El servidor se reiniciará en 60 segundos."
        )

        if notificar:
            await enviar_mensaje_masivo(msg_exito, bot)

        async def contar_y_reiniciar():
            if notificar:
                await asyncio.sleep(30)

                texto_30s = (
                    f"🔄 <b>REINICIO EN 30 SEGUNDOS</b>\n\n"
                    f"⏳ El servidor se reiniciará automáticamente.\n"
                    f"📦 Actualizaciones aplicadas: {remote_hash_escapado}\n"
                    f"🔄 Por favor, finaliza tus acciones."
                )
                await enviar_mensaje_masivo(texto_30s, bot)

                await asyncio.sleep(27)

                texto_3s = (
                    f"🔄 <b>REINICIO EN 3 SEGUNDOS</b>\n\n"
                    f"⏳ El servidor se reiniciará automáticamente.\n"
                    f"🔄 Por favor, espera unos momentos."
                )
                await enviar_mensaje_masivo(texto_3s, bot)

                await asyncio.sleep(1)
                await enviar_mensaje_masivo("🔄 <b>REINICIO EN 2 SEGUNDOS</b>\n\n⏳ Preparando reinicio...", bot)

                await asyncio.sleep(1)
                await enviar_mensaje_masivo("🔄 <b>REINICIO EN 1 SEGUNDO</b>\n\n⏳ Reiniciando ahora...", bot)

                await asyncio.sleep(1)

                texto_final_reboot = (
                    f"🔄 <b>REINICIANDO EL SERVIDOR</b>\n\n"
                    f"✅ El servidor se está reiniciando ahora.\n"
                    f"⏳ Estaremos de vuelta en unos segundos.\n"
                    f"🔄 Vuelve a iniciar sesión cuando termine."
                )
                await enviar_mensaje_masivo(texto_final_reboot, bot)
            else:
                # Si no se notificó, solo esperar 5 segundos antes de reiniciar
                await asyncio.sleep(5)

            guardar_flag_reinicio({
                "tipo": "pull_code",
                "mensaje": mensaje_final,
                "timestamp": datetime.now().isoformat(),
                "archivos_actualizados": [remote_hash],
                "archivos_eliminados": archivos_eliminados_pull
            })

            if notify:
                await notify("🔄 Ejecutando reinicio...")

            reiniciar_bot()

        asyncio.create_task(contar_y_reiniciar())

        return f"✅ Código actualizado. El servidor se reiniciará en 60 segundos.{(' ' + str(len(archivos_eliminados_pull)) + ' archivos eliminados.') if archivos_eliminados_pull else ''}"

    except Exception as e:
        logger.error(f"❌ Error en bajar_codigo: {e}")
        desactivar_mantenimiento_temporal()
        return f"❌ Error inesperado: {html.escape(str(e))}"


# ================= HANDLERS DE ADMIN =================

async def admin_push_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await _safe_answer(query, "⏳ Subiendo código...")
    admin_id = query.from_user.id

    async def notify(msg):
        # Intenta editar el mensaje del callback; si falla, no pasa nada
        try:
            await query.edit_message_text(msg, parse_mode="HTML")
        except Exception:
            pass

    resultado = await subir_codigo(admin_id, notify=notify)

    # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
    keyboard = [
        [InlineKeyboardButton("⚙️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]
    ]

    await enviar_menu_con_foto(update, resultado["mensaje_final"], keyboard, "HTML", imagen="themas/sync_manager.jpg")


async def admin_pull_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia la conversación para bajar código, preguntando si notificar o no."""
    query = update.callback_query
    await _safe_answer(query)
    context.user_data['pull_pending'] = True

    mensaje = (
        "📥 <b>BAJAR CÓDIGO DE GITHUB</b>\n\n"
        "¿Deseas enviar notificaciones a los usuarios y al grupo?\n\n"
        "• <b>Enviar notificación</b>: Se pedirá un mensaje y se enviará a todos.\n"
        "• <b>Omitir notificación</b>: Se ejecutará el pull sin enviar nada.\n\n"
        "💡 <i>Elige una opción:</i>"
    )

    # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
    keyboard = [
        [InlineKeyboardButton("📢 Enviar notificación", callback_data="pull_notificar_si")],
        [InlineKeyboardButton("🔇 Omitir notificación", callback_data="pull_notificar_no")],
        [InlineKeyboardButton("❌ Cancelar", callback_data="pull_cancelar")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sync_manager.jpg")
    return SELECCIONAR_NOTIFICACION


async def seleccionar_notificacion_pull(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja la selección de notificar o no."""
    query = update.callback_query
    await _safe_answer(query)
    data = query.data

    if data == "pull_notificar_si":
        context.user_data['pull_notificar'] = True
        mensaje = (
            "📥 <b>BAJAR CÓDIGO DE GITHUB</b>\n\n"
            "✏️ Escribe el mensaje de novedades del update.\n"
            "Si escribes <code>0</code>, se usará el mensaje predeterminado:\n"
            "<i>\"✅ Se realizaron correcciones en el servidor.\"</i>\n\n"
            "📌 <i>Escribe /cancelar para volver.</i>"
        )
        # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("❌ Cancelar", callback_data="pull_cancelar")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sync_manager.jpg")
        return ESPERANDO_MENSAJE_PULL

    elif data == "pull_notificar_no":
        context.user_data['pull_notificar'] = False
        # Ejecutar pull sin notificaciones
        admin_id = update.effective_user.id
        await _safe_edit(query, "⏳ Ejecutando pull sin notificaciones...")

        async def notify(msg):
            try:
                await query.edit_message_text(msg, parse_mode="HTML")
            except Exception:
                pass

        resultado = await bajar_codigo(
            admin_id,
            mensaje_novedades="0",
            notify=notify,
            bot=context.bot,
            notificar=False  # Clave: omitir notificaciones
        )

        context.user_data.pop('pull_pending', None)
        context.user_data.pop('pull_notificar', None)

        # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("⚙️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")],
            [InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]
        ]
        await enviar_menu_con_foto(update, f"📥 <b>RESULTADO DE LA BAJADA</b>\n\n{resultado}", keyboard, "HTML", imagen="themas/sync_manager.jpg")
        return ConversationHandler.END

    elif data == "pull_cancelar":
        mensaje = "❌ Operación cancelada."
        # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
        keyboard = [[
            InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
        ]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sync_manager.jpg")
        context.user_data.pop('pull_pending', None)
        context.user_data.pop('pull_notificar', None)
        return ConversationHandler.END

    return ConversationHandler.END


async def admin_recibir_mensaje_pull(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe el mensaje del admin (solo si eligió notificar)."""
    admin_id = update.effective_user.id
    if not es_admin_global(admin_id):
        await update.message.reply_text("⛔ No autorizado.")
        context.user_data.pop('pull_pending', None)
        context.user_data.pop('pull_notificar', None)
        return ConversationHandler.END

    mensaje = update.message.text.strip()
    if mensaje.lower() == "/cancelar":
        await update.message.reply_text(
            "❌ Operación cancelada.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
            ]])
        )
        context.user_data.pop('pull_pending', None)
        context.user_data.pop('pull_notificar', None)
        return ConversationHandler.END

    # Verificar que el usuario eligió notificar (por si acaso)
    notificar = context.user_data.get('pull_notificar', True)

    status_msg = await update.message.reply_text(
        "📥 <b>DESCARGANDO CÓDIGO DESDE GITHUB</b>\n\n"
        "⏳ El proceso puede tomar unos segundos. Espera por favor.",
        parse_mode="HTML"
    )

    async def notify(msg):
        try:
            await status_msg.edit_text(msg, parse_mode="HTML")
        except Exception:
            pass

    resultado = await bajar_codigo(
        admin_id,
        mensaje_novedades=mensaje,
        notify=notify,
        bot=context.bot,
        notificar=notificar
    )

    context.user_data.pop('pull_pending', None)
    context.user_data.pop('pull_notificar', None)

    if "reiniciando" not in resultado.lower():
        # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("⚙️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")],
            [InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]
        ]
        await enviar_menu_con_foto(update, f"📥 <b>RESULTADO DE LA BAJADA</b>\n\n{resultado}", keyboard, "HTML", imagen="themas/sync_manager.jpg")
    else:
        try:
            await status_msg.edit_text(
                f"🔄 <b>REINICIANDO EL BOT</b>\n\n{resultado}",
                parse_mode="HTML"
            )
        except Exception:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=f"🔄 <b>REINICIANDO EL BOT</b>\n\n{resultado}",
                parse_mode="HTML"
            )

    return ConversationHandler.END


async def admin_cancelar_pull(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = "❌ Operación cancelada."
    # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
    keyboard = [[
        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
    ]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sync_manager.jpg")
    context.user_data.pop('pull_pending', None)
    context.user_data.pop('pull_notificar', None)


async def admin_backup_db(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await _safe_answer(query, "💾 Generando respaldo...")
    admin_id = query.from_user.id
    if not es_admin_global(admin_id):
        await _safe_edit(query, "⛔ No autorizado.")
        return

    mensaje_inicio = (
        "💾 <b>RESPALDO DE BASE DE DATOS</b>\n\n"
        "⏳ Conectando con GitHub...\n"
        "📤 Comprimiendo carpeta data/...\n"
        "🔄 Por favor, espera unos segundos."
    )
    await _safe_edit(query, mensaje_inicio)

    desconectar_todos_usuarios()

    archivo_comprimido = comprimir_carpeta_data()
    if not archivo_comprimido:
        texto = "❌ <b>RESPALDO FALLIDO</b>\n\nNo se pudo comprimir la carpeta data/."
        # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("⚙️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")],
            [InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]
        ]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/sync_manager.jpg")
        return

    exito = subir_respaldo_data(archivo_comprimido)

    if exito:
        texto = (
            "✅ <b>RESPALDO COMPLETADO</b> 🎉\n\n"
            "💾 La carpeta <b>data/</b> ha sido comprimida y subida a GitHub.\n"
            "📤 Archivo subido: <b>data_backup_latest.tar.gz</b>\n"
            "🔒 Los datos están seguros en la nube.\n\n"
            "📌 Puedes descargar el respaldo desde el repositorio de GitHub."
        )
    else:
        texto = (
            "❌ <b>RESPALDO FALLIDO</b> 😞\n\n"
            "⚠️ No se pudo completar el respaldo.\n"
            "🔍 Revisa los logs para más detalles.\n"
            "🔄 Intenta nuevamente más tarde."
        )

    # 🔧 CORREGIDO: lista de listas de botones, NO InlineKeyboardMarkup
    keyboard = [
        [InlineKeyboardButton("⚙️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]
    ]

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/sync_manager.jpg")


# ================= INICIALIZACIÓN Y LIMPIEZA =================

def limpiar_mantenimiento_al_inicio():
    try:
        if esta_mantenimiento_temporal_activo():
            logger.info("🧹 Mantenimiento temporal activo al inicio. Desactivando...")
        desactivar_mantenimiento_temporal()
        logger.info("✅ Mantenimiento temporal limpiado al inicio del bot.")
    except Exception as e:
        logger.error(f"❌ Error limpiando mantenimiento temporal al inicio: {e}")


async def mostrar_mensaje_post_reinicio(application):
    flag = leer_flag_reinicio()
    if not flag:
        return
    if flag.get("tipo") == "pull_code":
        mensaje = flag.get("mensaje", "✅ Se realizaron correcciones.")
        mensaje_escapado = html.escape(mensaje)
        actualizados = flag.get("archivos_actualizados", [])
        eliminados = flag.get("archivos_eliminados", [])
        texto = (
            f"🔄 <b>EL SERVIDOR HA SIDO REINICIADO</b>\n\n"
            f"📢 {mensaje_escapado}\n\n"
            f"📊 Actualizados: {len(actualizados)}\n"
        )
        if eliminados:
            texto += f"🗑️ Eliminados: {len(eliminados)}\n"
        texto += f"\n✅ Los usuarios pueden iniciar sesión normalmente."
        try:
            from notificaciones_config import enviar_notificacion
            await enviar_notificacion(
                tipo="anuncios",
                mensaje=texto,
                bot=application.bot,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error enviando mensaje post-reinicio: {e}")


# ================= CONFIGURACIÓN INICIAL DE ENTORNO =================

def setup_environment():
    """
    Configura el entorno: carpetas, Git y .gitignore.
    ✅ data/ se ignora COMPLETAMENTE (incluyendo themas_file_ids.json)
    ✅ Si data/themas_file_ids.json estaba trackeado, se elimina del índice automáticamente
    """
    for dir_name in ["log", "data", "run"]:
        os.makedirs(os.path.join(BASE_DIR, dir_name), exist_ok=True)

    # Configurar usuario de Git
    try:
        subprocess.run(["git", "config", "--global", "user.name"], check=True, capture_output=True, cwd=BASE_DIR)
    except subprocess.CalledProcessError:
        subprocess.run(["git", "config", "--global", "user.name", "UltimateXnova Bot"], check=True, cwd=BASE_DIR)
    try:
        subprocess.run(["git", "config", "--global", "user.email"], check=True, capture_output=True, cwd=BASE_DIR)
    except subprocess.CalledProcessError:
        subprocess.run(["git", "config", "--global", "user.email", "bot@ultimatexnova.com"], check=True, cwd=BASE_DIR)

    subprocess.run(["git", "config", "--global", "--add", "safe.directory", BASE_DIR], check=False, cwd=BASE_DIR)

    gitignore_path = os.path.join(BASE_DIR, ".gitignore")

    # 🔥 PATRONES BASE: data/ completamente ignorado
    patrones_base = [
        "bot.db", "*.log", "__pycache__/", "*.pyc", ".env", "*.tmp",
        "run/*", "data/", "data/**", "log/*", "*.7z", "*.zip", "*.tar.gz", "*.rar",
        "*.backup", "*.pid", ".env.*",
    ]

    if os.path.exists(gitignore_path):
        with open(gitignore_path, "r", encoding="utf-8") as f:
            lineas = f.readlines()
    else:
        lineas = ["# Archivos ignorados automáticamente\n"]

    # 🔥 Limpiar líneas problemáticas del .gitignore
    #   - "*.json" global (bloquearía todos los json de configuración del bot)
    #   - "log/" y "run/" (los normalizamos a log/* y run/*)
    #   - Cualquier excepción de themas_file_ids.json (ya no aplica)
    # NOTA: "data/" y "data/*.json" SÍ los dejamos (queremos bloquear data/ completo)
    patrones_prohibidos_exactos = [
        "*.json", "log/", "run/",
    ]
    nuevas_lineas = []
    for linea in lineas:
        linea_strip = linea.strip()
        # Saltar patrones prohibidos
        if linea_strip in patrones_prohibidos_exactos:
            logger.info(f"🗑️ Eliminando línea prohibida del .gitignore: {linea_strip}")
            continue
        # Saltar "*.json" pero conservar negaciones (!*.json)
        if linea_strip.startswith("*.json") and not linea_strip.startswith("!"):
            logger.info(f"🗑️ Eliminando patrón '*.json' del .gitignore: {linea_strip}")
            continue
        # Saltar excepciones obsoletas de themas_file_ids.json
        if "themas_file_ids" in linea_strip:
            logger.info(f"🗑️ Eliminando excepción obsoleta del .gitignore: {linea_strip}")
            continue
        nuevas_lineas.append(linea)

    # 🔥 Asegurar que los patrones base estén presentes
    for patron in patrones_base:
        if not any(patron == linea.strip() for linea in nuevas_lineas):
            nuevas_lineas.append(f"{patron}\n")

    # Escribir el .gitignore actualizado
    with open(gitignore_path, "w", encoding="utf-8") as f:
        f.writelines(nuevas_lineas)
    logger.info("✅ .gitignore actualizado: data/ COMPLETAMENTE ignorado (incluye themas_file_ids.json).")

    # Limpiar bot.db del índice si existe
    try:
        result = subprocess.run(["git", "ls-files", "--error-unmatch", "bot.db"], capture_output=True, check=False, cwd=BASE_DIR)
        if result.returncode == 0:
            subprocess.run(["git", "rm", "--cached", "bot.db"], check=True, cwd=BASE_DIR)
            logger.info("🗑️ bot.db eliminado del índice de Git.")
    except Exception:
        pass

    # 🔥 AUTOMÁTICO: Sacar data/themas_file_ids.json del índice si estaba trackeado
    # Esto se ejecuta cada vez que arranca el bot, 100% automático.
    # El archivo NO se borra del disco, solo del índice de Git.
    # A partir del próximo push, ya no se subirá a GitHub.
    try:
        result = subprocess.run(
            ["git", "ls-files", "--error-unmatch", "data/themas_file_ids.json"],
            capture_output=True, check=False, cwd=BASE_DIR
        )
        if result.returncode == 0:
            subprocess.run(
                ["git", "rm", "--cached", "data/themas_file_ids.json"],
                check=True, capture_output=True, cwd=BASE_DIR
            )
            logger.info("🗑️ data/themas_file_ids.json ELIMINADO del índice de Git (ya no se subirá a GitHub).")
        else:
            logger.info("ℹ️ data/themas_file_ids.json no estaba trackeado en Git (correcto).")
    except Exception as e:
        logger.debug(f"ℹ️ data/themas_file_ids.json no estaba trackeado o ya se eliminó: {e}")

    # 🔥 AUTOMÁTICO: Sacar CUALQUIER otro archivo de data/ que esté trackeado
    # (por si acaso quedó alguno huérfano de configuraciones anteriores)
    try:
        result = subprocess.run(
            ["git", "ls-files", "data/"],
            capture_output=True, text=True, check=False, cwd=BASE_DIR
        )
        if result.returncode == 0 and result.stdout.strip():
            archivos_trackeados = [l.strip() for l in result.stdout.strip().split("\n") if l.strip()]
            if archivos_trackeados:
                logger.warning(f"⚠️ {len(archivos_trackeados)} archivo(s) de data/ están trackeados. Eliminando del índice...")
                for archivo in archivos_trackeados:
                    try:
                        subprocess.run(
                            ["git", "rm", "--cached", archivo],
                            check=True, capture_output=True, cwd=BASE_DIR
                        )
                        logger.info(f"🗑️ {archivo} eliminado del índice de Git.")
                    except Exception as e:
                        logger.debug(f"No se pudo eliminar {archivo} del índice: {e}")
        else:
            logger.info("ℹ️ No hay archivos de data/ trackeados en Git (correcto).")
    except Exception as e:
        logger.debug(f"ℹ️ No se pudo verificar archivos de data/ trackeados: {e}")


setup_environment()

__all__ = [
    'subir_codigo',
    'bajar_codigo',
    'desconectar_todos_usuarios',
    'reiniciar_bot',
    'enviar_mensaje_masivo',
    'admin_push_code',
    'admin_pull_code',
    'admin_recibir_mensaje_pull',
    'admin_cancelar_pull',
    'admin_backup_db',
    'mostrar_mensaje_post_reinicio',
    'limpiar_mantenimiento_al_inicio',
    'seleccionar_notificacion_pull',
]
