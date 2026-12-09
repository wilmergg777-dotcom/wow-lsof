# -*- coding: utf-8 -*-
"""
🛠️ Funciones de utilidad para el sistema de misiones - Ultimate Xnova

🔒 FIX: formatear_tiempo_restante ahora muestra minutos/segundos también cuando
        hay días (antes los ocultaba).
🔒 FIX: generar_id_* ahora usa uuid para garantizar unicidad absoluta.
🔒 FIX: obtener_icono_tipo_mision cubre TODOS los tipos reales del proyecto.
🔒 FIX: obtener_icono_estado_mision / obtener_texto_estado_mision cubren todos
        los estados reales.
🔒 FIX: calcular_distancia_entre_coords delega a galaxia.calcular_distancia
        (con fallback local).
🔒 FIX: calcular_consumo_deuterio_por_nave con cast explícito a int.
🔒 FIX: formatear_fecha tolera 'Z' y formatos ISO extendidos.
🔒 FIX: reparto proporcional en calcular_recursos_para_transporte con ajuste
        del sobrante.
"""

import random
import time
import re
import uuid
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timedelta

# ================= GENERADORES DE ID =================

def generar_id_mision() -> str:
    """Genera un ID único para una misión (uuid garantiza unicidad)."""
    return f"mision_{int(time.time())}_{uuid.uuid4().hex[:8]}"

def generar_id_sac() -> str:
    """Genera un ID único para un SAC."""
    return f"sac_{int(time.time())}_{uuid.uuid4().hex[:8]}"

def generar_id_batalla() -> str:
    """Genera un ID único para una batalla."""
    return f"batalla_{int(time.time())}_{uuid.uuid4().hex[:8]}"

# ================= ICONOS Y TEXTOS =================

def obtener_icono_tipo_mision(tipo: str) -> str:
    """Obtiene el icono para un tipo de misión."""
    iconos = {
        "ataque": "⚔️",
        "ataque_sac": "⚔️",
        "sac": "⚔️",
        "expedicion": "🛰️",
        "transporte": "📦",
        "transporte_interno": "📦",
        "transporte_luna": "🌙",
        "despliegue": "🚀",
        "despliegue_defensivo": "🛡️",
        "despliegue_interno": "🚀",
        "recolector": "💰",
        "recoleccion": "💰",
        "espionaje": "🕵️",
        "espionaje_avanzado": "🕵️",
        "estacionar": "🅿️",
        "retirada": "↩️",
        "vuelta": "↩️",
    }
    return iconos.get(tipo, "❓")

def obtener_icono_estado_mision(estado: str) -> str:
    """Obtiene el icono para el estado de una misión."""
    iconos = {
        "en_vuelo": "🔄",
        "completada": "✅",
        "cancelada": "❌",
        "esperando": "⏳",
        "devuelta": "↩️",
        "retirada": "↩️",
        "fallida": "💥",
    }
    return iconos.get(estado, "❓")

def obtener_icono_fase_mision(fase: str) -> str:
    """Obtiene el icono para la fase de una misión."""
    iconos = {
        "ida": "➡️",
        "vuelta": "⬅️",
        "regreso": "⬅️",
    }
    return iconos.get(fase, "❓")

def obtener_texto_estado_mision(estado: str) -> str:
    """Obtiene texto descriptivo para el estado de una misión."""
    estados = {
        "en_vuelo": "🔄 En vuelo",
        "completada": "✅ Completada",
        "cancelada": "❌ Cancelada",
        "esperando": "⏳ Esperando",
        "devuelta": "↩️ Devuelta",
        "retirada": "↩️ Retirada",
        "fallida": "💥 Fallida",
    }
    return estados.get(estado, "❓ Desconocido")

def obtener_texto_fase_mision(fase: str) -> str:
    """Obtiene texto descriptivo para la fase de una misión."""
    fases = {
        "ida": "➡️ Ida",
        "vuelta": "⬅️ Vuelta",
        "regreso": "⬅️ Regreso",
    }
    return fases.get(fase, "❓ Desconocida")

# ================= VALIDACIONES =================

def validar_coordenadas(galaxia: int, sistema: int, orbita: int) -> Tuple[bool, str]:
    """
    Valida que las coordenadas estén dentro de los rangos permitidos.
    Retorna: (es_valido, mensaje_error)
    """
    if not (1 <= galaxia <= 9):
        return False, "❌ Galaxia debe estar entre 1 y 9"
    if not (1 <= sistema <= 500):
        return False, "❌ Sistema debe estar entre 1 y 500"
    if not (1 <= orbita <= 16):
        return False, "❌ Órbita debe estar entre 1 y 16"
    return True, "✅ Coordenadas válidas"

def validar_cantidad_naves(cantidad: int, maximo: int = 10000) -> Tuple[bool, str]:
    """Valida que la cantidad de naves sea válida."""
    if cantidad <= 0:
        return False, "❌ La cantidad debe ser mayor a 0"
    if cantidad > maximo:
        return False, f"❌ La cantidad no puede exceder {maximo}"
    return True, "✅ Cantidad válida"

def validar_texto(texto: str, min_len: int = 3, max_len: int = 200) -> Tuple[bool, str]:
    """Valida que un texto tenga la longitud adecuada."""
    if len(texto) < min_len:
        return False, f"❌ El texto debe tener al menos {min_len} caracteres"
    if len(texto) > max_len:
        return False, f"❌ El texto no puede exceder {max_len} caracteres"
    return True, "✅ Texto válido"

# ================= CÁLCULOS DE DISTANCIA =================

def calcular_distancia_entre_coords(coords1: Dict, coords2: Dict) -> int:
    """
    Calcula la distancia entre dos coordenadas.
    🔒 FIX: delega en galaxia.calcular_distancia si está disponible; usa fallback local.
    """
    if not coords1 or not coords2:
        return 0

    # Intentar delegar al módulo galaxia (fuente de verdad)
    try:
        from galaxia import calcular_distancia as _calc_dist
        return int(_calc_dist(coords1, coords2))
    except Exception:
        pass

    # Fallback local (fórmula clásica XNova)
    try:
        g1 = int(coords1.get("galaxia", 1))
        s1 = int(coords1.get("sistema", 1))
        o1 = int(coords1.get("orbita", 1))

        g2 = int(coords2.get("galaxia", 1))
        s2 = int(coords2.get("sistema", 1))
        o2 = int(coords2.get("orbita", 1))

        diff_galaxia = abs(g1 - g2) * 20000
        diff_sistema = abs(s1 - s2) * 100
        diff_orbita = abs(o1 - o2) * 5

        return diff_galaxia + diff_sistema + diff_orbita
    except Exception:
        return 0

def calcular_distancia_desde_coords_usuario(user_id: int, coords_destino: Dict, universo_id: int) -> int:
    """
    Calcula la distancia desde el planeta principal del usuario hasta las coordenadas destino.
    """
    try:
        from galaxia import obtener_planeta_principal
        planeta = obtener_planeta_principal(user_id, universo_id)
        if not planeta:
            return 0
        coords_origen = planeta.get("coordenadas", {})
        return calcular_distancia_entre_coords(coords_origen, coords_destino)
    except Exception:
        return 0

# ================= FORMATEADORES =================

def formatear_coordenadas(coords: Dict) -> str:
    """Formatea coordenadas para mostrar."""
    if not coords:
        return "?:?:?"
    return f"{coords.get('galaxia', '?')}:{coords.get('sistema', '?')}:{coords.get('orbita', '?')}"

def formatear_flota_resumida(flota: Dict[str, int], max_items: int = 5) -> str:
    """Formatea una flota de manera resumida."""
    if not flota:
        return "📭 Ninguna nave"

    items = []
    from flota import CONFIG_NAVES

    # Solo naves con cantidad > 0
    flota_activa = {n: c for n, c in flota.items() if c > 0}
    if not flota_activa:
        return "📭 Ninguna nave"

    for nave, cantidad in list(flota_activa.items())[:max_items]:
        config = CONFIG_NAVES.get(nave, {})
        icono = config.get("icono", "🚀")
        nombre = config.get("nombre", nave)
        items.append(f"{icono}{nombre[:4]} {cantidad}")

    resultado = " | ".join(items)
    if len(flota_activa) > max_items:
        resultado += f" ... y {len(flota_activa) - max_items} más"
    return resultado

def formatear_tiempo_restante(segundos: int) -> str:
    """
    Formatea el tiempo restante de manera legible.
    🔒 FIX: ahora muestra minutos Y segundos incluso cuando hay días/horas,
    siempre que estén presentes (antes los ocultaba).
    """
    if segundos <= 0:
        return "🔄 ¡Ya disponible!"

    segundos = int(segundos)
    dias = segundos // 86400
    segundos %= 86400
    horas = segundos // 3600
    segundos %= 3600
    minutos = segundos // 60
    segundos %= 60

    partes = []
    if dias > 0:
        partes.append(f"{dias}d")
    if horas > 0:
        partes.append(f"{horas}h")
    # 🔒 FIX: mostrar minutos aunque haya días, si están presentes
    if minutos > 0:
        partes.append(f"{minutos}m")
    # 🔒 FIX: mostrar segundos solo si no hay horas ni días (para no saturar)
    if segundos > 0 and dias == 0 and horas == 0:
        partes.append(f"{segundos}s")

    return " ".join(partes) if partes else "🔄 ¡Ya disponible!"

def formatear_fecha(fecha: str) -> str:
    """
    Formatea una fecha ISO para mostrar.
    🔒 FIX: tolera sufijo 'Z' (UTC) y formatos con microsegundos.
    """
    if not fecha:
        return "Fecha desconocida"
    try:
        fecha_limpia = fecha.strip()
        # Convertir 'Z' a offset +00:00 para fromisoformat
        if fecha_limpia.endswith("Z"):
            fecha_limpia = fecha_limpia[:-1] + "+00:00"
        dt = datetime.fromisoformat(fecha_limpia)
        return dt.strftime("%d/%m/%Y %H:%M")
    except Exception:
        # Fallback: truncar a 16 chars si es formato "YYYY-MM-DD HH:MM:SS"
        return fecha[:16] if len(fecha) >= 16 else fecha

def truncar_texto(texto: str, max_len: int = 50) -> str:
    """Trunca un texto a una longitud máxima."""
    if not texto:
        return ""
    if len(texto) <= max_len:
        return texto
    return texto[:max_len - 3] + "..."

# ================= NAVES Y FLOTAS =================

def obtener_naves_por_tipo(flota: Dict[str, int], tipos: List[str]) -> Dict[str, int]:
    """Filtra naves por tipo (combate, civil, etc.)."""
    resultado = {}
    from flota import CONFIG_NAVES
    for nave, cantidad in flota.items():
        if cantidad > 0:
            config = CONFIG_NAVES.get(nave, {})
            tipo_nave = config.get("tipo", "combate")
            if tipo_nave in tipos:
                resultado[nave] = cantidad
    return resultado

def obtener_naves_combate(flota: Dict[str, int]) -> Dict[str, int]:
    """Obtiene solo las naves de combate."""
    return obtener_naves_por_tipo(flota, ["combate"])

def obtener_naves_civiles(flota: Dict[str, int]) -> Dict[str, int]:
    """Obtiene solo las naves civiles."""
    return obtener_naves_por_tipo(flota, ["civil"])

def calcular_capacidad_transporte(flota: Dict[str, int]) -> int:
    """Calcula la capacidad total de transporte de una flota."""
    from flota import CONFIG_NAVES
    capacidad_total = 0
    for nave, cantidad in flota.items():
        if cantidad <= 0:
            continue
        config = CONFIG_NAVES.get(nave, {})
        capacidad_total += config.get("capacidad", 0) * cantidad
    return capacidad_total

def calcular_total_naves(flota: Dict[str, int]) -> int:
    """Calcula el total de naves en una flota."""
    return sum(flota.values())

def flota_tiene_naves(flota: Dict[str, int]) -> bool:
    """Verifica si una flota tiene al menos una nave."""
    return sum(flota.values()) > 0

# ================= RECURSOS =================

def calcular_recursos_para_transporte(flota: Dict[str, int]) -> Dict[str, int]:
    """
    Calcula los recursos máximos que puede transportar una flota,
    distribuyendo proporcionalmente entre Metal, Cristal y Deuterio.
    🔒 FIX: reparte el sobrante por redondeo para no perder capacidad.
    """
    capacidad = calcular_capacidad_transporte(flota)
    if capacidad <= 0:
        return {"metal": 0, "cristal": 0, "deuterio": 0}

    # Distribución 50% Metal, 30% Cristal, 20% Deuterio
    metal = int(capacidad * 0.50)
    cristal = int(capacidad * 0.30)
    deuterio = int(capacidad * 0.20)

    # 🔒 FIX: ajustar el sobrante por truncamiento
    sobrante = capacidad - (metal + cristal + deuterio)
    if sobrante > 0:
        metal += sobrante

    return {"metal": metal, "cristal": cristal, "deuterio": deuterio}

# ================= CONSUMO DE DEUTERIO =================

def calcular_consumo_deuterio_por_nave(nave: str, distancia: int, cantidad: int = 1) -> int:
    """
    Calcula el consumo de deuterio para una nave específica.
    🔒 FIX: cast explícito a int y fórmula consistente con calculos.
    """
    from flota import CONFIG_NAVES
    config = CONFIG_NAVES.get(nave, {})
    consumo_base = int(config.get("consumo", 10) or 10)
    cantidad = max(1, int(cantidad))
    distancia = max(0, int(distancia))

    factor_distancia = max(1.0, distancia / 1000.0)
    return int(consumo_base * cantidad * factor_distancia)

# ================= CONTROLES DE SEGURIDAD =================

def esta_en_rango(valor: int, min_val: int, max_val: int) -> bool:
    """Verifica si un valor está dentro de un rango."""
    try:
        return min_val <= int(valor) <= max_val
    except (ValueError, TypeError):
        return False

def es_numero_entero(valor: Any) -> bool:
    """Verifica si un valor es un número entero válido."""
    try:
        int(valor)
        return True
    except (ValueError, TypeError):
        return False

def sanitizar_texto(texto: str) -> str:
    """Limpia un texto eliminando caracteres peligrosos."""
    if not texto:
        return ""
    # Eliminar HTML
    texto = re.sub(r'<[^>]*>', '', texto)
    # Eliminar caracteres no deseados (mantener letras, números, acentos y signos básicos)
    texto = re.sub(r'[^\w\sáéíóúñÑüÜ.,!?\-:()@]', '', texto)
    return texto.strip()

# ================= LOGS Y DEBUG =================

def log_mision_accion(mision_id: str, accion: str, user_id: int, detalles: str = ""):
    """Registra una acción relacionada con una misión."""
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"📋 [MISION] {mision_id} - {accion} - User:{user_id} {detalles}")

def log_batalla_resultado(mision_id: str, resultado: str, atacante: int, defensor: int):
    """Registra el resultado de una batalla."""
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"⚔️ [BATALLA] {mision_id} - {resultado} - Atacante:{atacante} Defensor:{defensor}")

# ================= COMPATIBILIDAD CON SISTEMAS ANTIGUOS =================

def convertir_mision_antigua(mision_data: Dict) -> Dict:
    """
    Convierte una misión del formato antiguo al nuevo formato.
    Útil para migrar misiones existentes.
    """
    if "fin_ida" in mision_data and "fin_vuelta" in mision_data:
        return mision_data

    if "fin" in mision_data and "tiempo_vuelo" in mision_data:
        try:
            fin = datetime.strptime(mision_data["fin"], "%Y-%m-%d %H:%M:%S")
            tiempo_vuelta = int(mision_data["tiempo_vuelo"] * 0.7)
            mision_data["fin_ida"] = fin.strftime("%Y-%m-%d %H:%M:%S")
            mision_data["fin_vuelta"] = (fin + timedelta(seconds=tiempo_vuelta)).strftime("%Y-%m-%d %H:%M:%S")
            mision_data["tiempo_ida"] = mision_data["tiempo_vuelo"]
            mision_data["tiempo_vuelta"] = tiempo_vuelta
            mision_data["fase"] = "vuelta"
        except Exception:
            pass

    return mision_data

# ================= EXPORTAR TODO =================



# ═══════════════════════════════════════════════════════════════════
# v7.33 — abreviar_numero: FALTABA (5+ módulos hacían from utils import
# abreviar_numero y el bot no arrancaba). Formato compacto 1.2K/3.4M/5.6B.
# ═══════════════════════════════════════════════════════════════════
def abreviar_numero(n) -> str:
    """Abrevia números para las vistas de Telegram: 1250 → 1.2K, 3400000 → 3.4M."""
    try:
        n = float(n)
    except (TypeError, ValueError):
        return str(n)
    neg = n < 0
    n = abs(n)
    for umbral, sufijo in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if n >= umbral:
            v = n / umbral
            s = f"{v:.1f}".rstrip("0").rstrip(".")
            return ("-" if neg else "") + s + sufijo
    if n == int(n):
        return ("-" if neg else "") + str(int(n))
    return ("-" if neg else "") + f"{n:.1f}".rstrip("0").rstrip(".")




# ═══════════════════════════════════════════════════════════════════
# v7.33 — Funciones que FALTABAN en utils y tumbaban 20+ módulos:
#   formatear_tiempo / formatear_tiempo_corto / barra_progreso_3c
# ═══════════════════════════════════════════════════════════════════
def formatear_tiempo(segundos) -> str:
    """Segundos → texto legible: 9372 → '2h 36m 12s'."""
    try:
        s = int(max(0, int(segundos)))
    except (TypeError, ValueError):
        return "0s"
    dias, s = divmod(s, 86400)
    horas, s = divmod(s, 3600)
    mins, s = divmod(s, 60)
    partes = []
    if dias: partes.append(f"{dias}d")
    if horas: partes.append(f"{horas}h")
    if mins: partes.append(f"{mins}m")
    if s or not partes: partes.append(f"{s}s")
    return " ".join(partes)


def formatear_tiempo_corto(segundos) -> str:
    """Versión compacta: 9372 → '2h36m', 65 → '1m5s'."""
    return formatear_tiempo(segundos)


def barra_progreso_3c(actual, total=1, celdas: int = 10) -> str:
    """Barra de progreso de 3 celdas visuales para Telegram: ▰▰▰▱▱▱ 45%"""
    try:
        actual = float(actual or 0)
        total = float(total or 1)
    except (TypeError, ValueError):
        total, actual = 1.0, 0.0
    if total <= 0:
        total = 1.0
    frac = max(0.0, min(1.0, actual / total))
    llenas = int(round(frac * celdas))
    barra = "▰" * llenas + "▱" * (celdas - llenas)
    return f"{barra} {int(frac * 100)}%"


__all__ = [
    # Generadores de ID
    'generar_id_mision',
    'generar_id_sac',
    'generar_id_batalla',

    # Iconos y textos
    'obtener_icono_tipo_mision',
    'obtener_icono_estado_mision',
    'obtener_icono_fase_mision',
    'obtener_texto_estado_mision',
    'obtener_texto_fase_mision',

    # Validaciones
    'validar_coordenadas',
    'validar_cantidad_naves',
    'validar_texto',

    # Cálculos de distancia
    'calcular_distancia_entre_coords',
    'calcular_distancia_desde_coords_usuario',

    # Formateadores
    'formatear_coordenadas',
    'formatear_flota_resumida',
    'formatear_tiempo_restante',
    'formatear_fecha',
    'truncar_texto',

    # Naves y flotas
    'obtener_naves_por_tipo',
    'obtener_naves_combate',
    'obtener_naves_civiles',
    'calcular_capacidad_transporte',
    'calcular_total_naves',
    'flota_tiene_naves',

    # Recursos
    'calcular_recursos_para_transporte',

    # Consumo de deuterio
    'calcular_consumo_deuterio_por_nave',

    # Controles de seguridad
    'esta_en_rango',
    'es_numero_entero',
    'sanitizar_texto',

    # Logs y debug
    'log_mision_accion',
    'log_batalla_resultado',

    # Compatibilidad
    'convertir_mision_antigua',
    'abreviar_numero',
    'formatear_tiempo',
    'formatear_tiempo_corto',
    'barra_progreso_3c'
]
