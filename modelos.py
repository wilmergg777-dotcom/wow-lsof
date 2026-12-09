"""
Definiciones de clases de datos para el sistema de misiones.
🔒 FIX: campos custom (cantidad_extractores, mo_obtenido, exito, luna_id) declarados explícitamente
🔒 FIX: to_dict serializa TODOS los campos (incluyendo custom)
🔒 FIX: from_dict usa .get() con fallbacks (no KeyError)
🔒 FIX: datetime.fromisoformat con try/except
🔒 FIX: Coordenadas.from_dict valida claves faltantes
🔒 FIX: Flota.from_dict valida tipo dict
🔒 FIX: defensor ahora es Optional[int]
🔒 FIX: to_dict con try/except para campos que podrían ser None
🔒 FIX: eliminado import no usado (List)
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional, Any
from enum import Enum


# ============================================================
# ENUMS
# ============================================================

class TipoMision(str, Enum):
    ATAQUE = "ataque"
    ATAQUE_SAC = "ataque_sac"
    EXPEDICION = "expedicion"
    ESPIONAJE = "espionaje"
    MISILES = "misiles"                      # 🆕 Ataque con misiles
    TRANSPORTE = "transporte"
    TRANSPORTE_INTERNO = "transporte_interno"
    DESPLIEGUE = "despliegue"
    DESPLIEGUE_DEFENSIVO = "despliegue_defensivo"
    DESPLIEGUE_INTERNO = "despliegue_interno"
    EXTRACCION_MO = "extraccion_mo"          # 🆕 Extracción de Materia Oscura
    RECOLECTOR = "recolector"                # 🆕 Recolección de escombros


class EstadoMision(str, Enum):
    EN_VUELO = "en_vuelo"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class FaseMision(str, Enum):
    IDA = "ida"
    VUELTA = "vuelta"


# ============================================================
# 🔒 HELPERS INTERNOS
# ============================================================

def _safe_fromisoformat(valor, default: Optional[datetime] = None) -> datetime:
    """🔒 FIX: parsea ISO con try/except, fallback a `now()`."""
    if isinstance(valor, datetime):
        return valor
    if isinstance(valor, str):
        try:
            return datetime.fromisoformat(valor)
        except (ValueError, TypeError):
            pass
    return default if default is not None else datetime.now()


def _safe_int(valor, default: int = 0) -> int:
    """🔒 FIX: convierte a int de forma segura."""
    try:
        return int(valor)
    except (ValueError, TypeError):
        return default


def _safe_dict(valor) -> Dict[str, Any]:
    """🔒 FIX: garantiza dict."""
    if isinstance(valor, dict):
        return valor
    return {}


# ============================================================
# COORDENADAS
# ============================================================

@dataclass
class Coordenadas:
    galaxia: int
    sistema: int
    orbita: int

    def __str__(self) -> str:
        return f"{self.galaxia}:{self.sistema}:{self.orbita}"

    def to_dict(self) -> Dict[str, int]:
        return {"galaxia": self.galaxia, "sistema": self.sistema, "orbita": self.orbita}

    @classmethod
    def from_dict(cls, data) -> 'Coordenadas':
        """
        🔒 FIX: valida que data sea dict y tenga las claves requeridas.
        Si falta alguna, usa 1 como fallback.
        """
        if not isinstance(data, dict):
            return cls(1, 1, 1)
        return cls(
            galaxia=_safe_int(data.get("galaxia"), 1),
            sistema=_safe_int(data.get("sistema"), 1),
            orbita=_safe_int(data.get("orbita"), 1),
        )


# ============================================================
# FLOTA
# ============================================================

@dataclass
class Flota:
    naves: Dict[str, int] = field(default_factory=dict)

    def agregar(self, nave: str, cantidad: int):
        """🔒 FIX: valida cantidad positiva."""
        if not isinstance(nave, str):
            return
        cantidad = _safe_int(cantidad, 0)
        if cantidad <= 0:
            return
        self.naves[nave] = self.naves.get(nave, 0) + cantidad

    def quitar(self, nave: str, cantidad: int) -> bool:
        """🔒 FIX: valida tipos y cantidades."""
        if not isinstance(nave, str):
            return False
        cantidad = _safe_int(cantidad, 0)
        if cantidad <= 0:
            return False
        if self.naves.get(nave, 0) < cantidad:
            return False
        self.naves[nave] = self.naves.get(nave, 0) - cantidad
        if self.naves[nave] <= 0:
            del self.naves[nave]
        return True

    def total(self) -> int:
        """🔒 FIX: valida que los valores sean numéricos."""
        total = 0
        for cantidad in self.naves.values():
            total += _safe_int(cantidad, 0)
        return total

    def to_dict(self) -> Dict[str, int]:
        return self.naves.copy()

    @classmethod
    def from_dict(cls, data) -> 'Flota':
        """🔒 FIX: valida que data sea dict y filtra entradas inválidas."""
        if not isinstance(data, dict):
            return cls({})
        naves_limpias = {}
        for nave, cantidad in data.items():
            if not isinstance(nave, str):
                continue
            cant_int = _safe_int(cantidad, 0)
            if cant_int > 0:
                naves_limpias[nave] = cant_int
        return cls(naves_limpias)


# ============================================================
# MISIÓN
# ============================================================

@dataclass
class Mision:
    """Modelo principal de una misión."""
    id: str
    tipo: TipoMision
    atacante: int
    # 🔒 FIX: defensor ahora es Optional (puede ser None si no hay dueño)
    defensor: Optional[int]
    origen_coords: Coordenadas
    destino_coords: Coordenadas
    naves: Flota
    distancia: int
    tiempo_ida: int
    tiempo_vuelta: int
    inicio: datetime
    fin_ida: datetime
    fin_vuelta: datetime
    fase: FaseMision = FaseMision.IDA
    estado: EstadoMision = EstadoMision.EN_VUELO
    deuterio_consumido: int = 0
    es_retirada: bool = False
    origen_luna_id: Optional[str] = None
    destino_luna_id: Optional[str] = None
    destino_tipo: str = "planeta"
    naves_vuelta: Optional[Dict[str, int]] = None
    supervivientes_atacante: Optional[Dict[str, int]] = None
    recursos_enviados: Optional[Dict[str, int]] = None
    resultado: Optional[Dict[str, Any]] = None
    tiempo_estacionamiento: Optional[int] = None
    sondas_enviadas: Optional[Dict[str, int]] = None
    # 🆕 Para misiles
    cantidad_misiles: Optional[int] = None
    defensas_destruidas: Optional[Dict[str, int]] = None
    # 🔒 FIX: campos custom usados por misiones_luna.py y otros
    luna_id: Optional[str] = None
    cantidad_extractores: Optional[int] = None
    mo_obtenido: int = 0
    exito: bool = False

    def __post_init__(self):
        """Valida y normaliza los tipos Enum."""
        # Asegurar que tipo sea un Enum
        if not isinstance(self.tipo, TipoMision):
            if isinstance(self.tipo, str):
                try:
                    self.tipo = TipoMision(self.tipo.lower())
                except (ValueError, AttributeError):
                    self.tipo = TipoMision.ATAQUE
            else:
                self.tipo = TipoMision.ATAQUE

        # Asegurar que fase sea un Enum
        if not isinstance(self.fase, FaseMision):
            if isinstance(self.fase, str):
                try:
                    self.fase = FaseMision(self.fase.lower())
                except (ValueError, AttributeError):
                    self.fase = FaseMision.IDA
            else:
                self.fase = FaseMision.IDA

        # Asegurar que estado sea un Enum
        if not isinstance(self.estado, EstadoMision):
            if isinstance(self.estado, str):
                try:
                    self.estado = EstadoMision(self.estado.lower())
                except (ValueError, AttributeError):
                    self.estado = EstadoMision.EN_VUELO
            else:
                self.estado = EstadoMision.EN_VUELO

        # 🔒 FIX: validar defensor (puede ser None o int)
        if self.defensor is not None:
            self.defensor = _safe_int(self.defensor, None)

        # 🔒 FIX: validar atacante
        self.atacante = _safe_int(self.atacante, 0)

    # ================= CONSULTAS =================

    def esta_en_ida(self) -> bool:
        return self.fase == FaseMision.IDA

    def esta_en_vuelta(self) -> bool:
        return self.fase == FaseMision.VUELTA

    def esta_completada(self) -> bool:
        return self.estado == EstadoMision.COMPLETADA

    def tiempo_restante_ida(self) -> int:
        if not self.esta_en_ida():
            return 0
        try:
            return max(0, int((self.fin_ida - datetime.now()).total_seconds()))
        except (TypeError, AttributeError):
            return 0

    def tiempo_restante_vuelta(self) -> int:
        if not self.esta_en_vuelta():
            return 0
        try:
            return max(0, int((self.fin_vuelta - datetime.now()).total_seconds()))
        except (TypeError, AttributeError):
            return 0

    def progreso_ida(self) -> float:
        if self.tiempo_ida <= 0:
            return 1.0
        restante = self.tiempo_restante_ida()
        return 1.0 - (restante / self.tiempo_ida)

    def progreso_vuelta(self) -> float:
        if self.tiempo_vuelta <= 0:
            return 1.0
        restante = self.tiempo_restante_vuelta()
        return 1.0 - (restante / self.tiempo_vuelta)

    # ================= SERIALIZACIÓN =================

    def to_dict(self) -> Dict[str, Any]:
        """
        🔒 FIX: serializa TODOS los campos, incluyendo los custom.
        Cada campo está envuelto en try/except para no crashear si algo es None.
        """
        # Obtener el valor del tipo (maneja Enum o string)
        tipo_val = self.tipo.value if hasattr(self.tipo, 'value') else self.tipo
        fase_val = self.fase.value if hasattr(self.fase, 'value') else self.fase
        estado_val = self.estado.value if hasattr(self.estado, 'value') else self.estado

        # 🔒 FIX: serializar coordenadas y naves de forma segura
        try:
            origen_coords_val = self.origen_coords.to_dict() if isinstance(self.origen_coords, Coordenadas) else _safe_dict(self.origen_coords)
        except Exception:
            origen_coords_val = {"galaxia": 1, "sistema": 1, "orbita": 1}

        try:
            destino_coords_val = self.destino_coords.to_dict() if isinstance(self.destino_coords, Coordenadas) else _safe_dict(self.destino_coords)
        except Exception:
            destino_coords_val = {"galaxia": 1, "sistema": 1, "orbita": 1}

        try:
            naves_val = self.naves.to_dict() if isinstance(self.naves, Flota) else _safe_dict(self.naves)
        except Exception:
            naves_val = {}

        # 🔒 FIX: serializar datetimes de forma segura
        def _iso(valor) -> Optional[str]:
            if isinstance(valor, datetime):
                try:
                    return valor.isoformat()
                except Exception:
                    return None
            return None

        return {
            "id": self.id,
            "tipo": tipo_val,
            "atacante": self.atacante,
            "defensor": self.defensor,
            "origen_coords": origen_coords_val,
            "destino_coords": destino_coords_val,
            "naves": naves_val,
            "distancia": self.distancia,
            "tiempo_ida": self.tiempo_ida,
            "tiempo_vuelta": self.tiempo_vuelta,
            "inicio": _iso(self.inicio),
            "fin_ida": _iso(self.fin_ida),
            "fin_vuelta": _iso(self.fin_vuelta),
            "fase": fase_val,
            "estado": estado_val,
            "deuterio_consumido": self.deuterio_consumido,
            "es_retirada": self.es_retirada,
            "origen_luna_id": self.origen_luna_id,
            "destino_luna_id": self.destino_luna_id,
            "destino_tipo": self.destino_tipo,
            "naves_vuelta": self.naves_vuelta,
            "supervivientes_atacante": self.supervivientes_atacante,
            "recursos_enviados": self.recursos_enviados,
            "resultado": self.resultado,
            "tiempo_estacionamiento": self.tiempo_estacionamiento,
            "sondas_enviadas": self.sondas_enviadas,
            "cantidad_misiles": self.cantidad_misiles,
            "defensas_destruidas": self.defensas_destruidas,
            # 🔒 FIX: campos custom incluidos
            "luna_id": self.luna_id,
            "cantidad_extractores": self.cantidad_extractores,
            "mo_obtenido": self.mo_obtenido,
            "exito": self.exito,
        }

    @classmethod
    def from_dict(cls, data) -> 'Mision':
        """
        🔒 FIX: usa .get() con fallbacks y try/except para no crashear
        con JSONs corruptos o incompletos.
        """
        # Validación inicial
        if not isinstance(data, dict):
            raise ValueError(f"Mision.from_dict espera dict, recibió {type(data).__name__}")

        # ===== ID (requerido) =====
        mision_id = data.get("id")
        if not mision_id:
            raise ValueError("Mision.from_dict: falta 'id'")

        # ===== Tipo (Enum) =====
        tipo_raw = data.get("tipo", "ataque")
        if isinstance(tipo_raw, TipoMision):
            tipo_enum = tipo_raw
        elif isinstance(tipo_raw, str):
            try:
                tipo_enum = TipoMision(tipo_raw.lower())
            except (ValueError, AttributeError):
                tipo_enum = TipoMision.ATAQUE
        else:
            tipo_enum = TipoMision.ATAQUE

        # ===== Fase (Enum) =====
        fase_raw = data.get("fase", "ida")
        if isinstance(fase_raw, FaseMision):
            fase_enum = fase_raw
        elif isinstance(fase_raw, str):
            try:
                fase_enum = FaseMision(fase_raw.lower())
            except (ValueError, AttributeError):
                fase_enum = FaseMision.IDA
        else:
            fase_enum = FaseMision.IDA

        # ===== Estado (Enum) =====
        estado_raw = data.get("estado", "en_vuelo")
        if isinstance(estado_raw, EstadoMision):
            estado_enum = estado_raw
        elif isinstance(estado_raw, str):
            try:
                estado_enum = EstadoMision(estado_raw.lower())
            except (ValueError, AttributeError):
                estado_enum = EstadoMision.EN_VUELO
        else:
            estado_enum = EstadoMision.EN_VUELO

        # ===== defensor (puede ser None) =====
        defensor_raw = data.get("defensor")
        defensor_val: Optional[int] = None
        if defensor_raw is not None:
            defensor_val = _safe_int(defensor_raw, None)

        # ===== Datetimes (con fallback) =====
        ahora = datetime.now()
        inicio_val = _safe_fromisoformat(data.get("inicio"), ahora)
        fin_ida_val = _safe_fromisoformat(data.get("fin_ida"), ahora)
        fin_vuelta_val = _safe_fromisoformat(data.get("fin_vuelta"), ahora)

        # ===== Construir Mision =====
        return cls(
            id=mision_id,
            tipo=tipo_enum,
            atacante=_safe_int(data.get("atacante"), 0),
            defensor=defensor_val,
            origen_coords=Coordenadas.from_dict(data.get("origen_coords", {})),
            destino_coords=Coordenadas.from_dict(data.get("destino_coords", {})),
            naves=Flota.from_dict(data.get("naves", {})),
            distancia=_safe_int(data.get("distancia"), 0),
            tiempo_ida=_safe_int(data.get("tiempo_ida"), 0),
            tiempo_vuelta=_safe_int(data.get("tiempo_vuelta"), 0),
            inicio=inicio_val,
            fin_ida=fin_ida_val,
            fin_vuelta=fin_vuelta_val,
            fase=fase_enum,
            estado=estado_enum,
            deuterio_consumido=_safe_int(data.get("deuterio_consumido"), 0),
            es_retirada=bool(data.get("es_retirada", False)),
            origen_luna_id=data.get("origen_luna_id"),
            destino_luna_id=data.get("destino_luna_id"),
            destino_tipo=data.get("destino_tipo", "planeta"),
            naves_vuelta=data.get("naves_vuelta"),
            supervivientes_atacante=data.get("supervivientes_atacante"),
            recursos_enviados=data.get("recursos_enviados"),
            resultado=data.get("resultado"),
            tiempo_estacionamiento=data.get("tiempo_estacionamiento"),
            sondas_enviadas=data.get("sondas_enviadas"),
            cantidad_misiles=data.get("cantidad_misiles"),
            defensas_destruidas=data.get("defensas_destruidas"),
            # 🔒 FIX: campos custom restaurados
            luna_id=data.get("luna_id"),
            cantidad_extractores=data.get("cantidad_extractores"),
            mo_obtenido=_safe_int(data.get("mo_obtenido"), 0),
            exito=bool(data.get("exito", False)),
        )


# ============================================================
# EXPORTAR
# ============================================================
__all__ = [
    'TipoMision',
    'EstadoMision',
    'FaseMision',
    'Coordenadas',
    'Flota',
    'Mision',
]
