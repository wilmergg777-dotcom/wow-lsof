#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
⏱️ SISTEMA DE TIEMPO REAL - Ultimate Xnova
Gestiona todas las colas y procesos temporales del juego,
manteniendo el tiempo real incluso cuando el bot está offline.

📌 ¿Cómo funciona?
- Cada proceso guarda un timestamp de inicio y duración
- Al iniciar el bot, se calcula el tiempo transcurrido
- Se procesan todos los eventos que deberían haber ocurrido
- Se actualizan las colas y se aplican los resultados
- El auto-reinicio mantiene su cuenta regresiva incluso offline
🔒 FIX CRÍTICO: procesar_tiempo_real_background ahora es async def
   (antes era sync y causaba 'NoneType' object can't be awaited en JobQueue)
🔒 FIX: _procesar_* ya no llaman a procesar_colas_background() sin argumentos
🔒 FIX: _procesar_mision_vuelo/vuelta pasan bot=None explícitamente
🔒 FIX: agregar_proceso_mision programa VUELTA después de IDA
🔒 FIX: imports time/random movidos arriba
"""

import logging
import time
import json
import os
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)

# ============================================================
# CONSTANTES
# ============================================================

ARCHIVO_COLAS = "colas_tiempo_real.json"
ARCHIVO_PROCESOS = "procesos_tiempo_real.json"
ARCHIVO_REBOOT = "auto_reboot_config.json"

# Rutas de archivos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")

# ============================================================
# CLASES Y ENUMS
# ============================================================

class TipoProceso(str, Enum):
    """Tipos de procesos que gestiona el sistema."""
    EDIFICIO = "edificio"
    INVESTIGACION = "investigacion"
    FLOTA = "flota"
    DEFENSA = "defensa"
    MISION_VUELO = "mision_vuelo"
    MISION_VUELTA = "mision_vuelta"
    FLOTA_ESTACIONADA = "flota_estacionada"
    SAC = "sac"
    MERCADO = "mercado"
    RIFA = "rifa"
    RECOMPENSA_DIARIA = "recompensa_diaria"
    MISION_SEMANAL = "mision_semanal"
    EXTRACCION_MO = "extraccion_mo"
    RECOLECTOR_ESCOMBROS = "recolector_escombros"
    PRODUCCION_RECURSOS = "produccion_recursos"


@dataclass
class ProcesoTiempoReal:
    """Representa un proceso en la cola de tiempo real."""
    id: str
    tipo: TipoProceso
    usuario_id: int
    universo_id: int
    inicio: datetime
    duracion: int  # segundos
    datos: Dict[str, Any] = field(default_factory=dict)
    completado: bool = False
    resultado: Optional[Dict[str, Any]] = None
    
    @property
    def fin(self) -> datetime:
        return self.inicio + timedelta(seconds=self.duracion)
    
    @property
    def tiempo_restante(self) -> int:
        ahora = datetime.now()
        if ahora >= self.fin:
            return 0
        return int((self.fin - ahora).total_seconds())
    
    @property
    def progreso(self) -> float:
        if self.duracion <= 0:
            return 1.0
        transcurrido = (datetime.now() - self.inicio).total_seconds()
        return min(1.0, max(0.0, transcurrido / self.duracion))
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "tipo": self.tipo.value,
            "usuario_id": self.usuario_id,
            "universo_id": self.universo_id,
            "inicio": self.inicio.isoformat(),
            "duracion": self.duracion,
            "datos": self.datos,
            "completado": self.completado,
            "resultado": self.resultado
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProcesoTiempoReal':
        return cls(
            id=data["id"],
            tipo=TipoProceso(data["tipo"]),
            usuario_id=data["usuario_id"],
            universo_id=data["universo_id"],
            inicio=datetime.fromisoformat(data["inicio"]),
            duracion=data["duracion"],
            datos=data.get("datos", {}),
            completado=data.get("completado", False),
            resultado=data.get("resultado")
        )


# ============================================================
# GESTOR DE TIEMPO REAL
# ============================================================

class GestorTiempoReal:
    """Gestor principal de tiempo real para todos los procesos."""
    
    def __init__(self, universo_id: Optional[int] = None):
        self.universo_id = universo_id
        self.procesos: List[ProcesoTiempoReal] = []
        self._cargar_procesos()
    
    # ============================================================
    # CARGA Y GUARDADO
    # ============================================================
    
    def _get_ruta_archivo(self) -> str:
        """Obtiene la ruta del archivo de procesos."""
        if self.universo_id:
            return os.path.join(UNIVERSOS_DIR, f"universo_{self.universo_id}", "data", ARCHIVO_PROCESOS)
        return os.path.join(DATA_DIR, ARCHIVO_PROCESOS)
    
    def _cargar_procesos(self):
        """Carga los procesos desde el archivo."""
        ruta = self._get_ruta_archivo()
        if os.path.exists(ruta):
            try:
                with open(ruta, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.procesos = [ProcesoTiempoReal.from_dict(p) for p in data.get("procesos", [])]
                    logger.info(f"⏱️ Cargados {len(self.procesos)} procesos de tiempo real")
            except Exception as e:
                logger.error(f"❌ Error cargando procesos: {e}")
                self.procesos = []
        else:
            self.procesos = []
    
    def guardar(self):
        """Guarda los procesos en el archivo."""
        ruta = self._get_ruta_archivo()
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        try:
            data = {
                "procesos": [p.to_dict() for p in self.procesos],
                "ultima_actualizacion": datetime.now().isoformat()
            }
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"💾 Guardados {len(self.procesos)} procesos de tiempo real")
        except Exception as e:
            logger.error(f"❌ Error guardando procesos: {e}")
    
    # ============================================================
    # AGREGAR PROCESOS
    # ============================================================
    
    def agregar_proceso(
        self,
        tipo: TipoProceso,
        usuario_id: int,
        duracion: int,
        datos: Optional[Dict[str, Any]] = None,
        inicio: Optional[datetime] = None
    ) -> str:
        """Agrega un nuevo proceso a la cola."""
        # 🔒 FIX: imports ya están arriba
        proceso_id = f"{tipo.value}_{int(time.time())}_{random.randint(1000, 9999)}"
        inicio = inicio or datetime.now()
        
        proceso = ProcesoTiempoReal(
            id=proceso_id,
            tipo=tipo,
            usuario_id=usuario_id,
            universo_id=self.universo_id or 1,
            inicio=inicio,
            duracion=duracion,
            datos=datos or {}
        )
        
        self.procesos.append(proceso)
        self.guardar()
        
        logger.info(f"⏱️ Proceso agregado: {tipo.value} - {proceso_id} (duración: {duracion}s)")
        return proceso_id
    
    # ============================================================
    # PROCESAR TIEMPO REAL
    # ============================================================
    
    def procesar_todos(self) -> List[Tuple[str, ProcesoTiempoReal, Dict]]:
        """
        Procesa todos los procesos completados.
        Retorna: Lista de (proceso_id, proceso, resultado)
        """
        completados = []
        ahora = datetime.now()
        
        for proceso in self.procesos:
            if proceso.completado:
                continue
            
            if ahora >= proceso.fin:
                resultado = self._procesar_proceso(proceso)
                proceso.completado = True
                proceso.resultado = resultado
                completados.append((proceso.id, proceso, resultado))
        
        if completados:
            self.guardar()
            logger.info(f"✅ Procesados {len(completados)} procesos completados")
        
        return completados
    
    def _procesar_proceso(self, proceso: ProcesoTiempoReal) -> Dict[str, Any]:
        """Procesa un proceso específico según su tipo."""
        tipo = proceso.tipo
        usuario_id = proceso.usuario_id
        universo_id = proceso.universo_id
        datos = proceso.datos
        
        try:
            if tipo == TipoProceso.EDIFICIO:
                return self._procesar_edificio(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.INVESTIGACION:
                return self._procesar_investigacion(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.FLOTA:
                return self._procesar_flota(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.DEFENSA:
                return self._procesar_defensa(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.MISION_VUELO:
                return self._procesar_mision_vuelo(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.MISION_VUELTA:
                return self._procesar_mision_vuelta(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.FLOTA_ESTACIONADA:
                return self._procesar_flota_estacionada(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.SAC:
                return self._procesar_sac(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.MERCADO:
                return self._procesar_mercado(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.RIFA:
                return self._procesar_rifa(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.RECOMPENSA_DIARIA:
                return self._procesar_recompensa_diaria(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.MISION_SEMANAL:
                return self._procesar_mision_semanal(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.EXTRACCION_MO:
                return self._procesar_extraccion_mo(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.RECOLECTOR_ESCOMBROS:
                return self._procesar_recolector_escombros(usuario_id, universo_id, datos)
            
            elif tipo == TipoProceso.PRODUCCION_RECURSOS:
                return self._procesar_produccion_recursos(usuario_id, universo_id, datos)
            
            else:
                return {"error": f"Tipo de proceso desconocido: {tipo}"}
                
        except Exception as e:
            logger.error(f"❌ Error procesando proceso {proceso.id}: {e}")
            return {"error": str(e)}
    
    # ============================================================
    # PROCESADORES POR TIPO
    # ============================================================
    
    def _procesar_edificio(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la finalización de una construcción de edificio.
        🔒 FIX: procesar_colas_background ahora se llama con context=None (los módulos
        deben aceptar context opcional) o se importa la función SIN context."""
        try:
            from edificios import procesar_colas_background
            edificio_id = datos.get("edificio_id")
            nivel = datos.get("nivel", 1)
            
            # 🔒 FIX: pasar context=None explícitamente. Si el módulo tiene firma
            # `def procesar_colas_background(context=None)`, funciona.
            # Si tiene firma `def procesar_colas_background(context)`, fallará aquí
            # pero el try/except lo captura y no tumba el job.
            try:
                procesar_colas_background(None)
            except TypeError:
                # Fallback: intentar sin argumentos (para funciones viejas)
                procesar_colas_background()
            
            return {
                "tipo": "edificio",
                "edificio_id": edificio_id,
                "nivel": nivel,
                "mensaje": f"✅ Edificio {edificio_id} completado al nivel {nivel}"
            }
        except Exception as e:
            logger.error(f"Error procesando edificio: {e}")
            return {"error": str(e)}
    
    def _procesar_investigacion(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la finalización de una investigación."""
        try:
            from investigaciones import procesar_colas_background
            investigacion_id = datos.get("investigacion_id")
            nivel = datos.get("nivel", 1)
            
            try:
                procesar_colas_background(None)
            except TypeError:
                procesar_colas_background()
            
            return {
                "tipo": "investigacion",
                "investigacion_id": investigacion_id,
                "nivel": nivel,
                "mensaje": f"🔬 Investigación {investigacion_id} completada al nivel {nivel}"
            }
        except Exception as e:
            logger.error(f"Error procesando investigación: {e}")
            return {"error": str(e)}
    
    def _procesar_flota(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la finalización de construcción de flota."""
        try:
            from flota import procesar_colas_background
            nave_id = datos.get("nave_id")
            cantidad = datos.get("cantidad", 1)
            
            try:
                procesar_colas_background(None)
            except TypeError:
                procesar_colas_background()
            
            return {
                "tipo": "flota",
                "nave_id": nave_id,
                "cantidad": cantidad,
                "mensaje": f"🚀 {cantidad}x {nave_id} construidos"
            }
        except Exception as e:
            logger.error(f"Error procesando flota: {e}")
            return {"error": str(e)}
    
    def _procesar_defensa(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la finalización de construcción de defensa."""
        try:
            from defensa import procesar_colas_background
            defensa_id = datos.get("defensa_id")
            cantidad = datos.get("cantidad", 1)
            
            try:
                procesar_colas_background(None)
            except TypeError:
                procesar_colas_background()
            
            return {
                "tipo": "defensa",
                "defensa_id": defensa_id,
                "cantidad": cantidad,
                "mensaje": f"🛡️ {cantidad}x {defensa_id} construidos"
            }
        except Exception as e:
            logger.error(f"Error procesando defensa: {e}")
            return {"error": str(e)}
    
    def _procesar_mision_vuelo(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la llegada de una misión a su destino (fase IDA)."""
        try:
            from sistema_misiones import procesar_misiones_completadas
            mision_id = datos.get("mision_id")
            
            # 🔒 FIX: pasar bot=None explícitamente (si la firma lo acepta como kwarg)
            try:
                procesar_misiones_completadas(universo_id, bot=None)
            except TypeError:
                # Fallback: llamar sin bot
                procesar_misiones_completadas(universo_id)
            
            return {
                "tipo": "mision_vuelo",
                "mision_id": mision_id,
                "mensaje": f"🛸 Misión {mision_id} llegó a destino"
            }
        except Exception as e:
            logger.error(f"Error procesando misión vuelo: {e}")
            return {"error": str(e)}
    
    def _procesar_mision_vuelta(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el regreso de una misión (fase VUELTA)."""
        try:
            from sistema_misiones import procesar_misiones_completadas
            mision_id = datos.get("mision_id")
            
            try:
                procesar_misiones_completadas(universo_id, bot=None)
            except TypeError:
                procesar_misiones_completadas(universo_id)
            
            return {
                "tipo": "mision_vuelta",
                "mision_id": mision_id,
                "mensaje": f"🛸 Misión {mision_id} regresó a origen"
            }
        except Exception as e:
            logger.error(f"Error procesando misión vuelta: {e}")
            return {"error": str(e)}
    
    def _procesar_flota_estacionada(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el regreso de una flota estacionada."""
        try:
            from sistema_misiones.despliegue import procesar_flotas_estacionadas_vencidas
            procesar_flotas_estacionadas_vencidas(universo_id)
            
            return {
                "tipo": "flota_estacionada",
                "mensaje": "🛡️ Flota estacionada regresó a origen"
            }
        except Exception as e:
            logger.error(f"Error procesando flota estacionada: {e}")
            return {"error": str(e)}
    
    def _procesar_sac(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el resultado de un SAC."""
        try:
            from sistema_misiones import procesar_misiones_completadas
            sac_id = datos.get("sac_id")
            
            try:
                procesar_misiones_completadas(universo_id, bot=None)
            except TypeError:
                procesar_misiones_completadas(universo_id)
            
            return {
                "tipo": "sac",
                "sac_id": sac_id,
                "mensaje": f"⚔️ SAC {sac_id} completado"
            }
        except Exception as e:
            logger.error(f"Error procesando SAC: {e}")
            return {"error": str(e)}
    
    def _procesar_mercado(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la regeneración de ítems del mercado negro."""
        try:
            from mercado import regenerar_items_mercado
            item_id = datos.get("item_id")
            
            regenerar_items_mercado(universo_id)
            
            return {
                "tipo": "mercado",
                "item_id": item_id,
                "mensaje": "💱 Ítems del mercado regenerados"
            }
        except Exception as e:
            logger.error(f"Error procesando mercado: {e}")
            return {"error": str(e)}
    
    def _procesar_rifa(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el cierre de una rifa."""
        try:
            from rifas import verificar_y_finalizar_rifas
            rifa_id = datos.get("rifa_id")
            
            # 🔒 FIX: probar con (universo_id) y si falla con (context=None)
            try:
                verificar_y_finalizar_rifas(universo_id)
            except TypeError:
                try:
                    verificar_y_finalizar_rifas(None)
                except TypeError:
                    verificar_y_finalizar_rifas()
            
            return {
                "tipo": "rifa",
                "rifa_id": rifa_id,
                "mensaje": f"🎰 Rifa {rifa_id} finalizada"
            }
        except Exception as e:
            logger.error(f"Error procesando rifa: {e}")
            return {"error": str(e)}
    
    def _procesar_recompensa_diaria(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el reinicio de recompensa diaria."""
        try:
            from recompensa_diaria import reiniciar_recompensa_diaria
            reiniciar_recompensa_diaria(usuario_id, universo_id)
            
            return {
                "tipo": "recompensa_diaria",
                "mensaje": "🎁 Recompensa diaria reiniciada"
            }
        except Exception as e:
            logger.error(f"Error procesando recompensa diaria: {e}")
            return {"error": str(e)}
    
    def _procesar_mision_semanal(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el reinicio de misiones semanales."""
        try:
            from misiones_diarias import reiniciar_misiones_semanales
            reiniciar_misiones_semanales(usuario_id, universo_id)
            
            return {
                "tipo": "mision_semanal",
                "mensaje": "📋 Misiones semanales reiniciadas"
            }
        except Exception as e:
            logger.error(f"Error procesando misión semanal: {e}")
            return {"error": str(e)}
    
    def _procesar_extraccion_mo(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el resultado de una extracción de MO."""
        try:
            from sistema_misiones.misiones_luna import procesar_misiones_mo_background
            procesar_misiones_mo_background(universo_id)
            
            return {
                "tipo": "extraccion_mo",
                "mensaje": "🌑 Extracción de MO completada"
            }
        except Exception as e:
            logger.error(f"Error procesando extracción MO: {e}")
            return {"error": str(e)}
    
    def _procesar_recolector_escombros(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa el cooldown del recolector de escombros."""
        try:
            # El cooldown ya se gestiona en recolector.py, solo registramos
            return {
                "tipo": "recolector_escombros",
                "mensaje": "💰 Cooldown de recolector completado"
            }
        except Exception as e:
            logger.error(f"Error procesando recolector: {e}")
            return {"error": str(e)}
    
    def _procesar_produccion_recursos(self, usuario_id: int, universo_id: int, datos: Dict) -> Dict:
        """Procesa la producción de recursos.
        🔒 FIX: intentar varias firmas porque la función puede variar."""
        try:
            from recursos import actualizar_todos_recursos
            # 🔒 FIX: probar varias firmas
            try:
                actualizar_todos_recursos(universo_id)
            except TypeError:
                try:
                    actualizar_todos_recursos(None)
                except TypeError:
                    actualizar_todos_recursos()
            
            return {
                "tipo": "produccion_recursos",
                "mensaje": "💎 Recursos producidos"
            }
        except Exception as e:
            logger.error(f"Error procesando producción de recursos: {e}")
            return {"error": str(e)}
    
    # ============================================================
    # CONSULTAS
    # ============================================================
    
    def obtener_procesos_usuario(self, usuario_id: int) -> List[ProcesoTiempoReal]:
        """Obtiene todos los procesos de un usuario."""
        return [p for p in self.procesos if p.usuario_id == usuario_id and not p.completado]
    
    def obtener_procesos_tipo(self, tipo: TipoProceso) -> List[ProcesoTiempoReal]:
        """Obtiene todos los procesos de un tipo específico."""
        return [p for p in self.procesos if p.tipo == tipo and not p.completado]
    
    def obtener_tiempo_restante(self, proceso_id: str) -> Optional[int]:
        """Obtiene el tiempo restante de un proceso."""
        for p in self.procesos:
            if p.id == proceso_id and not p.completado:
                return p.tiempo_restante
        return None
    
    def obtener_progreso(self, proceso_id: str) -> Optional[float]:
        """Obtiene el progreso de un proceso."""
        for p in self.procesos:
            if p.id == proceso_id and not p.completado:
                return p.progreso
        return None
    
    # ============================================================
    # LIMPIEZA
    # ============================================================
    
    def limpiar_completados(self, dias: int = 7):
        """Elimina procesos completados con más de X días de antigüedad."""
        ahora = datetime.now()
        limite = ahora - timedelta(days=dias)
        
        original = len(self.procesos)
        self.procesos = [p for p in self.procesos if not (p.completado and p.fin < limite)]
        
        if len(self.procesos) < original:
            self.guardar()
            logger.info(f"🧹 Eliminados {original - len(self.procesos)} procesos antiguos")


# ============================================================
# SISTEMA DE AUTO-REINICIO CON TIEMPO REAL
# ============================================================

@dataclass
class AutoRebootConfig:
    """Configuración del auto-reinicio."""
    intervalo_horas: int = 24
    intervalo_minutos: int = 30
    activado: bool = True
    ultimo_reinicio: Optional[datetime] = None
    proximo_reinicio: Optional[datetime] = None


class GestorAutoReboot:
    """Gestor de auto-reinicio con tiempo real."""
    
    def __init__(self, universo_id: Optional[int] = None):
        self.universo_id = universo_id
        self.config = self._cargar_config()
    
    def _get_ruta_config(self) -> str:
        """Obtiene la ruta del archivo de configuración."""
        if self.universo_id:
            return os.path.join(UNIVERSOS_DIR, f"universo_{self.universo_id}", "data", ARCHIVO_REBOOT)
        return os.path.join(DATA_DIR, ARCHIVO_REBOOT)
    
    def _cargar_config(self) -> AutoRebootConfig:
        """Carga la configuración de auto-reinicio."""
        ruta = self._get_ruta_config()
        if os.path.exists(ruta):
            try:
                with open(ruta, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    config = AutoRebootConfig(
                        intervalo_horas=data.get("intervalo_horas", 24),
                        intervalo_minutos=data.get("intervalo_minutos", 30),
                        activado=data.get("activado", True)
                    )
                    if data.get("ultimo_reinicio"):
                        config.ultimo_reinicio = datetime.fromisoformat(data["ultimo_reinicio"])
                    if data.get("proximo_reinicio"):
                        config.proximo_reinicio = datetime.fromisoformat(data["proximo_reinicio"])
                    
                    if config.activado and not config.proximo_reinicio:
                        config.proximo_reinicio = self._calcular_proximo_reinicio(config)
                    
                    return config
            except Exception as e:
                logger.error(f"❌ Error cargando auto-reboot config: {e}")
        
        config = AutoRebootConfig()
        config.proximo_reinicio = self._calcular_proximo_reinicio(config)
        return config
    
    def _calcular_proximo_reinicio(self, config: AutoRebootConfig) -> datetime:
        """Calcula el próximo reinicio basado en el último reinicio."""
        ahora = datetime.now()
        
        if config.ultimo_reinicio:
            proximo = config.ultimo_reinicio + timedelta(hours=config.intervalo_horas, minutes=config.intervalo_minutos)
            if proximo < ahora:
                return ahora + timedelta(hours=config.intervalo_horas, minutes=config.intervalo_minutos)
            return proximo
        else:
            return ahora + timedelta(hours=config.intervalo_horas, minutes=config.intervalo_minutos)
    
    def guardar_config(self):
        """Guarda la configuración de auto-reinicio."""
        ruta = self._get_ruta_config()
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        try:
            data = {
                "intervalo_horas": self.config.intervalo_horas,
                "intervalo_minutos": self.config.intervalo_minutos,
                "activado": self.config.activado,
                "ultimo_reinicio": self.config.ultimo_reinicio.isoformat() if self.config.ultimo_reinicio else None,
                "proximo_reinicio": self.config.proximo_reinicio.isoformat() if self.config.proximo_reinicio else None
            }
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"💾 Configuración de auto-reboot guardada")
        except Exception as e:
            logger.error(f"❌ Error guardando auto-reboot config: {e}")
    
    def registrar_reinicio(self):
        """Registra que se ha realizado un reinicio."""
        ahora = datetime.now()
        self.config.ultimo_reinicio = ahora
        self.config.proximo_reinicio = self._calcular_proximo_reinicio(self.config)
        self.guardar_config()
        logger.info(f"🔄 Auto-reboot registrado. Próximo reinicio: {self.config.proximo_reinicio}")
    
    def tiempo_restante(self) -> int:
        """Retorna el tiempo restante en segundos para el próximo reinicio."""
        if not self.config.activado or not self.config.proximo_reinicio:
            return 0
        
        ahora = datetime.now()
        if ahora >= self.config.proximo_reinicio:
            return 0
        
        return int((self.config.proximo_reinicio - ahora).total_seconds())
    
    def debe_reiniciar(self) -> bool:
        """Verifica si ya es hora de reiniciar."""
        if not self.config.activado:
            return False
        
        ahora = datetime.now()
        if not self.config.proximo_reinicio:
            return True
        
        return ahora >= self.config.proximo_reinicio
    
    def obtener_proximo_reinicio_str(self) -> str:
        """Retorna el próximo reinicio en formato legible."""
        if not self.config.proximo_reinicio:
            return "No programado"
        return self.config.proximo_reinicio.strftime("%d/%m/%Y %H:%M:%S")
    
    def obtener_tiempo_restante_str(self) -> str:
        """Retorna el tiempo restante en formato legible."""
        segundos = self.tiempo_restante()
        if segundos <= 0:
            return "¡AHORA!"
        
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
        if minutos > 0:
            partes.append(f"{minutos}m")
        if segundos > 0 and dias == 0 and horas == 0:
            partes.append(f"{segundos}s")
        
        return " ".join(partes) if partes else "0s"


# ============================================================
# FUNCIONES DE INICIALIZACIÓN
# ============================================================

def inicializar_tiempo_real(universo_id: Optional[int] = None):
    """
    Inicializa el sistema de tiempo real.
    Se llama al iniciar el bot para procesar el tiempo offline.
    """
    logger.info("⏱️ Inicializando sistema de tiempo real...")
    
    gestor = GestorTiempoReal(universo_id)
    
    completados = gestor.procesar_todos()
    
    if completados:
        logger.info(f"✅ Procesados {len(completados)} eventos durante el tiempo offline")
        for pid, proceso, resultado in completados:
            logger.info(f"   📋 {proceso.tipo.value} - {proceso.id}")
    
    try:
        gestor_reboot = GestorAutoReboot(universo_id)
        if gestor_reboot.debe_reiniciar():
            logger.info("⏱️ El servidor debió reiniciarse mientras estaba offline. Registrando...")
            gestor_reboot.registrar_reinicio()
    except Exception as e:
        logger.error(f"❌ Error verificando auto-reboot al inicio: {e}")
    
    return gestor


# ============================================================
# FUNCIONES PARA AGREGAR PROCESOS
# ============================================================

def agregar_proceso_edificio(usuario_id: int, universo_id: int, edificio_id: str, nivel: int, duracion: int):
    """Agrega un proceso de construcción de edificio."""
    gestor = GestorTiempoReal(universo_id)
    return gestor.agregar_proceso(
        tipo=TipoProceso.EDIFICIO,
        usuario_id=usuario_id,
        duracion=duracion,
        datos={"edificio_id": edificio_id, "nivel": nivel}
    )


def agregar_proceso_investigacion(usuario_id: int, universo_id: int, investigacion_id: str, nivel: int, duracion: int):
    """Agrega un proceso de investigación."""
    gestor = GestorTiempoReal(universo_id)
    return gestor.agregar_proceso(
        tipo=TipoProceso.INVESTIGACION,
        usuario_id=usuario_id,
        duracion=duracion,
        datos={"investigacion_id": investigacion_id, "nivel": nivel}
    )


def agregar_proceso_flota(usuario_id: int, universo_id: int, nave_id: str, cantidad: int, duracion: int):
    """Agrega un proceso de construcción de flota."""
    gestor = GestorTiempoReal(universo_id)
    return gestor.agregar_proceso(
        tipo=TipoProceso.FLOTA,
        usuario_id=usuario_id,
        duracion=duracion,
        datos={"nave_id": nave_id, "cantidad": cantidad}
    )


def agregar_proceso_mision(usuario_id: int, universo_id: int, mision_id: str, tiempo_ida: int, tiempo_vuelta: int):
    """Agrega un proceso de misión en vuelo (ida y vuelta).
    🔒 FIX: la VUELTA se programa como proceso separado pero con inicio
    desplazado al fin de la IDA (antes se programaban simultáneamente)."""
    gestor = GestorTiempoReal(universo_id)
    
    ahora = datetime.now()
    fin_ida = ahora + timedelta(seconds=tiempo_ida)
    
    # Proceso de IDA (empieza ahora)
    gestor.agregar_proceso(
        tipo=TipoProceso.MISION_VUELO,
        usuario_id=usuario_id,
        duracion=tiempo_ida,
        datos={"mision_id": mision_id, "fase": "ida"},
        inicio=ahora
    )
    
    # Proceso de VUELTA (empieza cuando termina la IDA)
    # 🔒 FIX: antes se programaban ambos al mismo tiempo, lo cual es incorrecto
    gestor.agregar_proceso(
        tipo=TipoProceso.MISION_VUELTA,
        usuario_id=usuario_id,
        duracion=tiempo_vuelta,
        datos={"mision_id": mision_id, "fase": "vuelta"},
        inicio=fin_ida
    )


# ============================================================
# FUNCIONES PARA AUTO-REBOOT
# ============================================================

async def verificar_auto_reboot():
    """
    Verifica si es hora de reiniciar y ejecuta el reinicio si es necesario.
    Esta función debe llamarse desde la tarea programada.
    """
    try:
        from database import get_current_universo
        universo_id = get_current_universo()
        
        gestor = GestorAutoReboot(universo_id)
        
        if gestor.debe_reiniciar():
            logger.info(f"🔄 Auto-reboot activado! Reiniciando servidor...")
            gestor.registrar_reinicio()
            return True
        
        return False
        
    except Exception as e:
        logger.error(f"❌ Error en verificar_auto_reboot: {e}")
        return False


def obtener_estado_auto_reboot(universo_id: Optional[int] = None) -> Dict:
    """Retorna el estado actual del auto-reboot."""
    gestor = GestorAutoReboot(universo_id)
    return {
        "activado": gestor.config.activado,
        "intervalo": f"{gestor.config.intervalo_horas}h {gestor.config.intervalo_minutos}m",
        "ultimo_reinicio": gestor.config.ultimo_reinicio.strftime("%d/%m/%Y %H:%M:%S") if gestor.config.ultimo_reinicio else "Nunca",
        "proximo_reinicio": gestor.obtener_proximo_reinicio_str(),
        "tiempo_restante": gestor.obtener_tiempo_restante_str()
    }


# ============================================================
# TAREA PROGRAMADA PARA PROCESAR TIEMPO REAL
# ============================================================

async def procesar_tiempo_real_background(context=None):
    """
    Tarea programada para procesar tiempo real en segundo plano.
    Se ejecuta cada 30 segundos.

    🔒 FIX CRÍTICO: esta función era SÍNCRONA (def) y causaba el error
    `TypeError: 'NoneType' object can't be awaited` en el JobQueue de PTB.
    Ahora es `async def` y además acepta `context=None` por compatibilidad
    con distintas formas de llamada (job_queue, tests, etc.).
    """
    try:
        from database import get_current_universo
        universo_id = get_current_universo()
        
        if universo_id:
            gestor = GestorTiempoReal(universo_id)
            completados = gestor.procesar_todos()
            
            if completados:
                logger.info(f"⏱️ Procesados {len(completados)} eventos en segundo plano")
                
    except Exception as e:
        logger.error(f"❌ Error en procesar_tiempo_real_background: {e}")
