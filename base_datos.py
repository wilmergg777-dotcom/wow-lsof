"""
Operaciones CRUD para misiones.
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: try/except en operaciones de archivo (evita crashes silenciosos)
🔒 FIX: guardar_mision no muta el dict original + valida tipos
🔒 FIX: MisionRepository.save valida que sea Mision
🔒 FIX: get_by_usuario con try/except individual por misión
🔒 FIX: registrar_baja valida naves_perdidas (dict de str->int)
🔒 FIX: __init__ valida universo_id (log de advertencia)
🔒 FIX: añadido __all__
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, get_current_universo
from .config import MISIONES_FLOTA_FILE, BAJAS_FLOTA_FILE
from .modelos import Mision, EstadoMision


class MisionRepository:
    """Repositorio para operaciones de misiones en la base de datos."""

    def __init__(self, universo_id: Optional[int] = None):
        # 🔒 FIX: validar universo_id
        resolved = universo_id if universo_id is not None else get_current_universo()
        if resolved is None:
            logger.warning(
                "⚠️ [base_datos] MisionRepository inicializado sin universo_id. "
                "Las operaciones usarán el universo actual (puede ser None)."
            )
        self.universo_id = resolved

    def get(self, mision_id: str) -> Optional[Mision]:
        """Obtiene una misión por su ID."""
        try:
            data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=self.universo_id)
            if not isinstance(data, dict):
                logger.warning(f"⚠️ [base_datos] {MISIONES_FLOTA_FILE} no es dict")
                return None
            mision_data = data.get(mision_id)
            if not mision_data:
                return None
            return Mision.from_dict(mision_data)
        except Exception as e:
            logger.error(f"❌ [base_datos] Error en get({mision_id}): {e}", exc_info=True)
            return None

    def save(self, mision: Mision) -> bool:
        """Guarda o actualiza una misión."""
        # 🔒 FIX: validar tipo
        if not isinstance(mision, Mision):
            logger.error(f"❌ [base_datos] save() espera Mision, recibió {type(mision).__name__}")
            return False
        try:
            data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=self.universo_id)
            if not isinstance(data, dict):
                data = {}
            data[mision.id] = mision.to_dict()
            return save_json(MISIONES_FLOTA_FILE, data, universo_id=self.universo_id)
        except Exception as e:
            logger.error(f"❌ [base_datos] Error en save({mision.id}): {e}", exc_info=True)
            return False

    def delete(self, mision_id: str) -> bool:
        """Elimina una misión."""
        try:
            data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=self.universo_id)
            if not isinstance(data, dict):
                return True
            if mision_id in data:
                del data[mision_id]
                return save_json(MISIONES_FLOTA_FILE, data, universo_id=self.universo_id)
            return True
        except Exception as e:
            logger.error(f"❌ [base_datos] Error en delete({mision_id}): {e}", exc_info=True)
            return False

    def get_by_usuario(self, user_id: int) -> List[Mision]:
        """Obtiene todas las misiones de un usuario."""
        try:
            data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=self.universo_id)
            if not isinstance(data, dict):
                return []
        except Exception as e:
            logger.error(f"❌ [base_datos] Error cargando misiones para get_by_usuario: {e}")
            return []

        misiones = []
        for mision_id, mision_data in data.items():
            # 🔒 FIX: try/except individual por misión
            try:
                if not isinstance(mision_data, dict):
                    continue
                if (mision_data.get("atacante") == user_id
                        or mision_data.get("defensor") == user_id):
                    misiones.append(Mision.from_dict(mision_data))
            except Exception as e:
                logger.warning(f"⚠️ [base_datos] Misión {mision_id} corrupta: {e}")
                continue
        return misiones

    def get_en_vuelo(self, limit: Optional[int] = None) -> List[Mision]:
        """Obtiene las misiones en vuelo."""
        try:
            data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=self.universo_id)
            if not isinstance(data, dict):
                return []
        except Exception as e:
            logger.error(f"❌ [base_datos] Error cargando misiones para get_en_vuelo: {e}")
            return []

        misiones = []
        for mision_id, mision_data in data.items():
            try:
                if not isinstance(mision_data, dict):
                    continue
                if mision_data.get("estado") == "en_vuelo":
                    misiones.append(Mision.from_dict(mision_data))
                    if limit and len(misiones) >= limit:
                        break
            except Exception as e:
                logger.warning(f"⚠️ [base_datos] Misión {mision_id} corrupta: {e}")
                continue
        return misiones


# ================= FUNCIONES DE CONVENIENCIA =================

def obtener_mision(mision_id: str, universo_id: Optional[int] = None) -> Optional[Mision]:
    return MisionRepository(universo_id).get(mision_id)


def guardar_mision(mision_id: str, mision_data: Dict[str, Any], universo_id: Optional[int] = None) -> bool:
    """
    Guarda una misión a partir de un dict o un objeto Mision.
    🔒 FIX: no muta el dict original + valida tipos.
    """
    # 🔒 FIX: si ya es Mision, guardar directo
    if isinstance(mision_data, Mision):
        return MisionRepository(universo_id).save(mision_data)

    # 🔒 FIX: validar que sea dict
    if not isinstance(mision_data, dict):
        logger.error(
            f"❌ [base_datos] guardar_mision: mision_data debe ser dict o Mision, "
            f"recibió {type(mision_data).__name__}"
        )
        return False

    # 🔒 FIX: copia para no mutar el original del llamador
    data_copia = dict(mision_data)
    data_copia["id"] = mision_id

    try:
        mision = Mision.from_dict(data_copia)
    except Exception as e:
        logger.error(f"❌ [base_datos] Error construyendo Mision desde dict: {e}", exc_info=True)
        return False

    return MisionRepository(universo_id).save(mision)


def eliminar_mision(mision_id: str, universo_id: Optional[int] = None) -> bool:
    return MisionRepository(universo_id).delete(mision_id)


def obtener_misiones_usuario(user_id: int, universo_id: Optional[int] = None) -> Dict[str, Dict]:
    misiones = MisionRepository(universo_id).get_by_usuario(user_id)
    return {m.id: m.to_dict() for m in misiones}


def registrar_baja(
    user_id: int,
    mision_id: str,
    naves_perdidas: Dict[str, int],
    universo_id: Optional[int] = None,
) -> bool:
    """
    Registra las bajas de una misión en el historial del usuario.
    🔒 FIX: validación de naves_perdidas + try/except global.
    """
    try:
        if universo_id is None:
            universo_id = get_current_universo()

        # 🔒 FIX: validar naves_perdidas
        if not isinstance(naves_perdidas, dict):
            logger.error(
                f"❌ [base_datos] registrar_baja: naves_perdidas debe ser dict, "
                f"recibió {type(naves_perdidas).__name__}"
            )
            return False

        # Filtrar solo entradas numéricas positivas
        naves_limpias: Dict[str, int] = {}
        for nave, cant in naves_perdidas.items():
            try:
                cant_int = int(cant)
            except (ValueError, TypeError):
                continue
            if cant_int > 0:
                naves_limpias[str(nave)] = cant_int

        if not naves_limpias:
            logger.debug(f"ℹ️ [base_datos] registrar_baja: sin naves que registrar")
            return True

        data = load_json(BAJAS_FLOTA_FILE, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}

        uid = str(user_id)
        if uid not in data or not isinstance(data[uid], list):
            data[uid] = []

        data[uid].append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "mision_id": mision_id,
            "naves": naves_limpias,
            "total": sum(naves_limpias.values()),
        })

        # Limitar a las últimas 50 entradas
        if len(data[uid]) > 50:
            data[uid] = data[uid][-50:]

        return save_json(BAJAS_FLOTA_FILE, data, universo_id=universo_id)

    except Exception as e:
        logger.error(f"❌ [base_datos] Error en registrar_baja({user_id}): {e}", exc_info=True)
        return False


# ================= EXPORTAR =================

__all__ = [
    'MisionRepository',
    'obtener_mision',
    'guardar_mision',
    'eliminar_mision',
    'obtener_misiones_usuario',
    'registrar_baja',
]
