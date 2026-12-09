# -*- coding: utf-8 -*-
"""
sistema_misiones — v7.33 PAQUETE DE COMPATIBILIDAD
UltimateXnova.py importa `from sistema_misiones import (...)` pero los
módulos viven aplanados en la raíz del bot. Este paquete re-exporta TODO
lo que el main espera, desde los módulos reales.
"""
from handlers import (            # noqa: F401
    menu_misiones_principal,
    misiones_callback_handler,
    obtener_conversation_handler_misiones,
)
from procesador import procesar_misiones_completadas          # noqa: F401

# guerra real no existe como UI (solo admin_guerra): el estado de guerra
# SÍ se lee del sistema real de auth_system
from auth_system import hay_guerra_activa_universo            # noqa: F401


def hay_guerra_activa(universo_id=None):
    """Compatibilidad: firma (universo_id) usada por los módulos de misiones."""
    try:
        resultado = hay_guerra_activa_universo(universo_id if universo_id is not None else 1)
        return bool(resultado)
    except Exception:
        return False


async def menu_guerra(update, context):
    """La guerra avanzada independiente está en mantenimiento."""
    q = getattr(update, "callback_query", None)
    if q is not None:
        try:
            await q.edit_message_text("⚔️ El sistema de guerra avanzada está en mantenimiento. Usa las misiones normales.")
        except Exception:
            pass


async def guerra_callback_handler(update, context):
    try:
        q = getattr(update, "callback_query", None)
        if q is not None:
            await q.answer("Guerra avanzada en mantenimiento", show_alert=False)
    except Exception:
        pass
