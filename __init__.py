"""
Sistema de Misiones y Guerra - Ultimate Xnova
# -*- coding: utf-8 -*-

🔒 FIX CRÍTICO: hay_guerra_activa ya no es `lambda: False` sino una función
                 con la firma correcta `hay_guerra_activa(universo_id=None)`.
                 Antes, todos los módulos que la llamaban con 1 argumento
                 recibían `<lambda>() takes 0 positional arguments but 1 was
                 given` y no se podía determinar el estado de guerra.
🔒 FIX: import de .guerra ahora intenta múltiples nombres (menu_guerra,
         war_menu, guerra_callback_handler, war_callback_handler).
🔒 FIX: fallback de hay_guerra_activa intenta cargar la versión real del
         guerra.py de la raíz del proyecto si existe.
🔒 FIX: todos los fallbacks tienen la firma correcta.
"""

import logging

logger = logging.getLogger(__name__)

# ================= INICIALIZAR TODAS LAS VARIABLES COMO None =================
menu_misiones_principal = None
misiones_callback_handler = None
misiones_activas_handler = None
mision_coordenadas_inicio = None
ver_detalle_mision = None
historial_bajas_handler = None
procesar_misiones_completadas = None

# ================= IMPORTACIONES CON TOLERANCIA A FALLOS =================

# Config
try:
    from .config import *
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar config: {e}")

# Modelos
try:
    from .modelos import (
        TipoMision,
        EstadoMision,
        FaseMision,
        Coordenadas,
        Flota,
        Mision
    )
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar modelos: {e}")

# Base de datos
try:
    from .base_datos import (
        MisionRepository,
        obtener_mision,
        guardar_mision,
        eliminar_mision,
        obtener_misiones_usuario,
        registrar_baja
    )
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar base_datos: {e}")

# Cálculos
try:
    from .calculos import (
        calcular_tiempo_vuelo,
        calcular_tiempo_vuelta,
        calcular_consumo_deuterio,
        calcular_poder_flota,
        calcular_puntos_guerra
    )
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar calculos: {e}")

# Animaciones
try:
    from .animaciones import (
        formatear_tiempo_corto,
        generar_animacion_vuelo,
        generar_barra_progreso
    )
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar animaciones: {e}")

# Procesador (necesario para JobQueue)
try:
    from .procesador import procesar_misiones_completadas as _procesar_misiones_completadas
    procesar_misiones_completadas = _procesar_misiones_completadas
    logger.info("✅ Procesador importado correctamente")
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar procesador: {e}")

# Handlers (necesarios para el menú)
try:
    from .handlers import (
        menu_misiones_principal as _menu_misiones_principal,
        misiones_callback_handler as _misiones_callback_handler,
        misiones_activas_handler as _misiones_activas_handler,
        mision_coordenadas_inicio as _mision_coordenadas_inicio,
        ver_detalle_mision as _ver_detalle_mision,
        historial_bajas_handler as _historial_bajas_handler
    )
    menu_misiones_principal = _menu_misiones_principal
    misiones_callback_handler = _misiones_callback_handler
    misiones_activas_handler = _misiones_activas_handler
    mision_coordenadas_inicio = _mision_coordenadas_inicio
    ver_detalle_mision = _ver_detalle_mision
    historial_bajas_handler = _historial_bajas_handler
    logger.info("✅ Handlers importados correctamente")
except Exception as e:
    logger.warning(f"⚠️ No se pudo importar handlers: {e}")

# ================= IMPORTACIONES OPCIONALES =================

# ---------------------------------------------------------------------------
# GUERRA (opcional)
# ---------------------------------------------------------------------------
# 🔒 FIX: intentamos importar varios nombres posibles. Si sistema_misiones/guerra.py
# expone `menu_guerra`/`guerra_callback_handler` los usamos; si expone
# `war_menu`/`war_callback_handler`, los aliasamos. Si no expone nada de eso,
# dejamos los fallbacks seguros.
menu_guerra = None
guerra_callback_handler = None

try:
    from .guerra import hay_guerra_activa as _hay_guerra_activa_real
    hay_guerra_activa = _hay_guerra_activa_real
    logger.info("✅ sistema_misiones.guerra.hay_guerra_activa importada correctamente")
except Exception as e_hay:
    hay_guerra_activa = None
    logger.warning(f"⚠️ No se pudo importar hay_guerra_activa de sistema_misiones.guerra: {e_hay}")

try:
    # Intentar nombres "clásicos"
    from .guerra import menu_guerra as _menu_guerra
    menu_guerra = _menu_guerra
except Exception:
    try:
        # Si fallan, intentar nombres "war_*"
        from .guerra import war_menu as _war_menu
        menu_guerra = _war_menu
        logger.info("✅ menu_guerra aliasado desde war_menu (sistema_misiones.guerra)")
    except Exception:
        pass

try:
    from .guerra import guerra_callback_handler as _guerra_cb
    guerra_callback_handler = _guerra_cb
except Exception:
    try:
        from .guerra import war_callback_handler as _war_cb
        guerra_callback_handler = _war_cb
        logger.info("✅ guerra_callback_handler aliasado desde war_callback_handler (sistema_misiones.guerra)")
    except Exception:
        pass

# 🔒 FIX CRÍTICO: si no se pudo importar la función real, definir un fallback
# con la FIRMA CORRECTA (1 argumento: universo_id). Antes era una lambda sin
# argumentos, lo que causaba:
#   "<lambda>() takes 0 positional arguments but 1 was given"
if hay_guerra_activa is None:
    # Intentar cargar la versión del guerra.py de la raíz del proyecto
    try:
        from guerra import hay_guerra_activa as _hay_raiz
        hay_guerra_activa = _hay_raiz
        logger.info("✅ hay_guerra_activa cargada desde guerra.py (raíz del proyecto)")
    except Exception:
        # Fallback final: función real con la firma correcta
        def hay_guerra_activa(universo_id=None):
            """Fallback: no hay guerra activa si no podemos consultarlo."""
            return False
        logger.warning("⚠️ Usando fallback hay_guerra_activa(universo_id=None) → False")

# ---------------------------------------------------------------------------
# RANKING (opcional)
# ---------------------------------------------------------------------------
try:
    from .ranking import (
        menu_ranking,
        ranking_callback_handler,
        registrar_batalla_ranking,
        obtener_top_usuarios,
        obtener_top_batallas,
        obtener_batallas_usuario
    )
except ImportError:
    menu_ranking = None
    ranking_callback_handler = None
    registrar_batalla_ranking = None
    obtener_top_usuarios = None
    obtener_top_batallas = None
    obtener_batallas_usuario = None

# ---------------------------------------------------------------------------
# RECOLECTOR (opcional)
# ---------------------------------------------------------------------------
try:
    from .recolector import (
        menu_recolector_escombros,
        recolector_callback_handler
    )
except ImportError:
    menu_recolector_escombros = None
    recolector_callback_handler = None

# ---------------------------------------------------------------------------
# EXTRACCIÓN MO (opcional)
# ---------------------------------------------------------------------------
try:
    from .misiones_luna import (
        menu_extraccion_mo,
        exmo_callback_handler
    )
except ImportError:
    menu_extraccion_mo = None
    exmo_callback_handler = None

# ================= EXPORTAR =================
__all__ = [
    'TipoMision',
    'EstadoMision',
    'FaseMision',
    'Coordenadas',
    'Flota',
    'Mision',
    'MisionRepository',
    'obtener_mision',
    'guardar_mision',
    'eliminar_mision',
    'obtener_misiones_usuario',
    'registrar_baja',
    'calcular_tiempo_vuelo',
    'calcular_tiempo_vuelta',
    'calcular_consumo_deuterio',
    'calcular_poder_flota',
    'calcular_puntos_guerra',
    'formatear_tiempo_corto',
    'generar_animacion_vuelo',
    'generar_barra_progreso',
    'procesar_misiones_completadas',
    'menu_misiones_principal',
    'misiones_callback_handler',
    'misiones_activas_handler',
    'mision_coordenadas_inicio',
    'ver_detalle_mision',
    'historial_bajas_handler',
    'menu_guerra',
    'guerra_callback_handler',
    'hay_guerra_activa',
    'menu_ranking',
    'ranking_callback_handler',
    'registrar_batalla_ranking',
    'obtener_top_usuarios',
    'obtener_top_batallas',
    'obtener_batallas_usuario',
    'menu_recolector_escombros',
    'recolector_callback_handler',
    'menu_extraccion_mo',
    'exmo_callback_handler'
]
