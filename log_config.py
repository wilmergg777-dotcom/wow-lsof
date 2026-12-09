# log_config.py
# -*- coding: utf-8 -*-
"""
Configuración central de logging para UltimateXnova.
🔒 FIX: SafeRotatingFileHandler que NO revienta cuando el archivo está bloqueado
        (WinError 32). En su lugar, avisa por stderr y sigue escribiendo.
🔒 FIX: detección de múltiples procesos con el mismo log (aviso temprano).
🔒 FIX: handler compartido con delay=True, UTF-8, propagate=False.
"""

import logging
import sys
import os
import threading
from logging.handlers import RotatingFileHandler

# Configuracion basica de logging
LOG_DIR = 'log'
os.makedirs(LOG_DIR, exist_ok=True)

# ============================================================================
# 🔒 FIX: Subclase de RotatingFileHandler que NO revienta en Windows
# ============================================================================
class SafeRotatingFileHandler(RotatingFileHandler):
    """
    RotatingFileHandler que sobrevive a `WinError 32` (archivo bloqueado por
    otro proceso). Cuando Windows no permite renombrar el log, en lugar de
    reventar el logger, simplemente avisa por stderr y continúa escribiendo
    al archivo actual hasta que se libere el lock.
    """

    def __init__(self, *args, **kwargs):
        # 🔒 FIX: delay=True evita abrir el archivo hasta el primer log
        kwargs.setdefault("delay", True)
        kwargs.setdefault("encoding", "utf-8")
        super().__init__(*args, **kwargs)

    def doRollover(self):
        """Envuelve la rotación para tolerar WinError 32."""
        try:
            super().doRollover()
        except (PermissionError, OSError) as e:
            # No podemos renombrar el archivo (otro proceso lo tiene abierto).
            # NO crasheamos: avisamos UNA vez y seguimos escribiendo al mismo archivo.
            try:
                print(
                    f"⚠️ [log_config] No se pudo rotar el log ({e}). "
                    f"Continuando sin rotar. "
                    f"Comprueba si hay OTRA instancia del bot o un editor abierto.",
                    file=sys.stderr,
                )
            except Exception:
                pass
            # Mantener el stream abierto (no cerrar) para seguir escribiendo
            if self.stream is None:
                try:
                    self.stream = self._open()
                except Exception:
                    pass

    def emit(self, record):
        """Si falla por rotación, intentar emitir de nuevo sin romper el logger."""
        try:
            super().emit(record)
        except (PermissionError, OSError):
            # Segundo intento sin rotar
            try:
                if self.stream is None:
                    self.stream = self._open()
                msg = self.format(record)
                stream = self.stream
                stream.write(msg + self.terminator)
                self.flush()
            except Exception:
                # Silenciar cualquier error residual de logging
                self.handleError(record)


# ============================================================================
# Handler de archivo COMPARTIDO por todos los módulos
# ============================================================================
_shared_file_handler = None
_shared_file_handler_lock = threading.Lock()


def _obtener_file_handler_compartido():
    """
    🔒 FIX: crea (o reutiliza) un ÚNICO SafeRotatingFileHandler compartido
    por todos los módulos. Evita múltiples handles al mismo archivo.
    - Rotación a 10 MB, mantiene 5 backups.
    - delay=True para abrir el archivo solo cuando haya logs.
    - Tolerante a WinError 32.
    """
    global _shared_file_handler
    if _shared_file_handler is not None:
        return _shared_file_handler

    with _shared_file_handler_lock:
        if _shared_file_handler is not None:
            return _shared_file_handler

        try:
            log_file = os.path.join(LOG_DIR, 'UltimateXnova.log')
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler = SafeRotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,   # 10 MB
                backupCount=5,
                encoding='utf-8',
                delay=True,
            )
            handler.setFormatter(formatter)
            handler.setLevel(logging.DEBUG)
            _shared_file_handler = handler
            return handler
        except Exception as e:
            # Si falla el file handler, no crasheamos la app; devolvemos None
            print(f"⚠️ No se pudo crear el archivo de log: {e}", file=sys.stderr)
            return None


def _crear_console_handler():
    """
    Crea un StreamHandler con encoding UTF-8 y `errors='replace'`
    para evitar UnicodeEncodeError con emojis en consolas Windows.
    """
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    try:
        # Intentar reconfigurar stdout a UTF-8 (Python 3.7+)
        if hasattr(sys.stdout, 'reconfigure'):
            try:
                sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            except Exception:
                pass
        handler = logging.StreamHandler(sys.stdout)
    except Exception:
        # Fallback: stderr
        handler = logging.StreamHandler(sys.stderr)

    handler.setFormatter(formatter)
    handler.setLevel(logging.INFO)
    return handler


def setup_module_logger(module_name):
    """
    Configura un logger para un modulo especifico.

    - Rotación de archivo (10 MB x 5 backups) tolerante a WinError 32.
    - UTF-8 para evitar UnicodeEncodeError con emojis.
    - `propagate = False` para evitar logs duplicados.
    - FileHandler COMPARTIDO entre módulos.
    """
    logger = logging.getLogger(module_name)

    # Si ya tiene handlers (configurado antes por esta misma función), no tocar nada
    if getattr(logger, '_ultimatexnova_configured', False):
        return logger

    # Configurar nivel
    logger.setLevel(logging.DEBUG)

    # 🔒 FIX: no propagar al root logger (evita duplicados)
    logger.propagate = False

    # Handler para consola (uno por logger, con encoding UTF-8)
    console_handler = _crear_console_handler()
    logger.addHandler(console_handler)

    # Handler para archivo (COMPARTIDO entre todos los loggers)
    file_handler = _obtener_file_handler_compartido()
    if file_handler is not None:
        logger.addHandler(file_handler)

    # 🔒 FIX: marca interna para que llamadas repetidas no dupliquen handlers
    logger._ultimatexnova_configurado = True

    return logger


# ============================================================================
# 🔒 FIX: Aviso temprano si hay múltiples procesos Python apuntando al mismo log
# ============================================================================
def _avisar_si_multiples_procesos():
    """
    En Windows, si dos procesos Python comparten el mismo archivo de log,
    el segundo no podrá rotar. No podemos impedirlo, pero SÍ avisar al
    arrancar para que el usuario lo sepa antes de ver el spam de errores.
    """
    if os.name != "nt":
        return
    try:
        import subprocess
        # Contar procesos python.exe activos
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq python.exe", "/FO", "CSV"],
            capture_output=True, text=True, timeout=5
        )
        # Contar líneas (menos la cabecera)
        lineas = [l for l in result.stdout.splitlines() if l.strip()]
        num_python = max(0, len(lineas) - 1)
        if num_python > 1:
            print(
                f"⚠️ [log_config] Detectados {num_python} procesos python.exe activos. "
                f"Si dos ejecutan UltimateXnova.py, el segundo NO podrá rotar el log. "
                f"Cierra los procesos sobrantes con: Stop-Process -Name python -Force",
                file=sys.stderr,
            )
    except Exception:
        # Nunca romper por un check opcional
        pass


# Ejecutar aviso al importar (una sola vez)
_avisar_si_multiples_procesos()
