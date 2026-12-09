# sistema_misiones/transporte.py
# -*- coding: utf-8 -*-
"""
📦 Lógica de transporte de recursos - Sistema de Misiones

🔒 FIX CRÍTICO: obtener_recursos_luna y guardar_recursos_luna ahora usan la
                 firma correcta de luna.py:
                    obtener_recursos_luna(luna_id, universo_id)
                    guardar_recursos_luna(luna_id, recursos, universo_id)
                 Antes se pasaban 3 y 4 argumentos respectivamente, lo que
                 rompía el transporte a lunas con TypeError.
🔒 FIX: user_id_destino se inicializa siempre (antes solo en la rama de planeta).
🔒 FIX: verificaciones del retorno de guardar_recursos_usuario / guardar_recursos_luna.
🔒 FIX: comparación de tipo con .value consistente.
"""

import logging
from typing import Dict, Optional

from .modelos import Mision, TipoMision

logger = logging.getLogger(__name__)

def procesar_transporte(mision: Mision, universo_id: int) -> Optional[Dict]:
    """
    Procesa el transporte de recursos.

    Args:
        mision: Objeto Mision con los datos del transporte
        universo_id: ID del universo

    Returns:
        Dict con el resultado del transporte, incluyendo 'recursos_entregados'
        para que procesador.py pueda notificar al receptor.
    """
    logger.info(f"📦 Procesando transporte: {mision.id}")

    try:
        # Usar recursos_transportados (guardado en handlers.py al crear la misión)
        recursos_enviados = getattr(mision, 'recursos_transportados', {}) or {}

        if not recursos_enviados or sum(recursos_enviados.values()) == 0:
            logger.warning(f"⚠️ No se enviaron recursos en la misión {mision.id}")
            return {
                "mensaje": "⚠️ No se enviaron recursos.",
                "recursos_entregados": {}
            }

        # 🔒 FIX: inicializar siempre para evitar NameError en el return final
        user_id_destino = None
        es_destino_luna = bool(getattr(mision, 'destino_luna_id', None))

        if es_destino_luna:
            # ========== TRANSPORTE A LUNA ==========
            # 🔒 FIX CRÍTICO: firma correcta según luna.py
            #   obtener_recursos_luna(luna_id, universo_id)
            #   guardar_recursos_luna(luna_id, recursos, universo_id)
            try:
                from luna import obtener_recursos_luna, guardar_recursos_luna
            except ImportError as e:
                logger.error(f"❌ Módulo luna no disponible: {e}")
                return {
                    "mensaje": "❌ Módulo de lunas no disponible.",
                    "recursos_entregados": {}
                }

            luna_id = mision.destino_luna_id
            recursos_destino = obtener_recursos_luna(luna_id, universo_id) or {}

            for recurso, cantidad in recursos_enviados.items():
                if cantidad > 0:
                    recursos_destino[recurso] = recursos_destino.get(recurso, 0) + cantidad

            # 🔒 FIX CRÍTICO: firma correcta (3 args)
            guardado_ok = guardar_recursos_luna(luna_id, recursos_destino, universo_id)
            if not guardado_ok:
                logger.error(f"❌ No se pudo guardar recursos en luna {luna_id}")
                return {
                    "mensaje": "❌ Error al guardar los recursos en la luna.",
                    "recursos_entregados": {}
                }

            user_id_destino = mision.atacante  # para logs
            destino_str = "luna"

        else:
            # ========== TRANSPORTE A PLANETA ==========
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario

            # Si es transporte a aliado, usar el ID del defensor
            # Si es transporte interno, usar el mismo ID del atacante
            # 🔒 FIX: comparación robusta con valor de enum
            tipo_valor = getattr(mision.tipo, "value", mision.tipo)
            if tipo_valor == "transporte":
                user_id_destino = mision.defensor
            else:  # transporte_interno u otro
                user_id_destino = mision.atacante

            if not user_id_destino:
                logger.error(f"❌ Destino inválido para transporte {mision.id}")
                return {
                    "mensaje": "❌ Destino inválido.",
                    "recursos_entregados": {}
                }

            recursos_destino = obtener_recursos_usuario(user_id_destino, universo_id) or {}

            for recurso, cantidad in recursos_enviados.items():
                if cantidad > 0:
                    recursos_destino[recurso] = recursos_destino.get(recurso, 0) + cantidad

            # 🔒 FIX: verificar retorno del guardado
            guardado_ok = guardar_recursos_usuario(user_id_destino, recursos_destino, universo_id)
            if not guardado_ok:
                logger.error(f"❌ No se pudo guardar recursos para usuario {user_id_destino}")
                return {
                    "mensaje": "❌ Error al guardar los recursos en el destino.",
                    "recursos_entregados": {}
                }

            destino_str = "planeta"

        # Guardar supervivientes (las naves regresan)
        try:
            mision.supervivientes_atacante = mision.naves.to_dict()
        except Exception as e:
            logger.warning(f"⚠️ No se pudo asignar supervivientes_atacante: {e}")

        total = sum(recursos_enviados.values())
        logger.info(
            f"✅ Transporte completado: {total} recursos entregados "
            f"a {user_id_destino} ({destino_str})"
        )

        return {
            "mensaje": f"✅ Transporte completado exitosamente. {total} recursos entregados.",
            "recursos_entregados": recursos_enviados,
            "destino": destino_str
        }

    except Exception as e:
        logger.error(f"❌ Error procesando transporte {mision.id}: {e}", exc_info=True)
        return {
            "mensaje": f"❌ Error procesando transporte: {str(e)}",
            "recursos_entregados": {}
        }

# ============================================================
# EXPORTAR
# ============================================================

__all__ = [
    'procesar_transporte',
]
