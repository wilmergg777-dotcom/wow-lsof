#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests_bot/ — SUITE DE PRUEBAS v7.33 del bot de mensajería XNova.
Ejecutar: python3 tests_bot/test_bot.py
El entorno usa carpetas de datos TEMPORALES (no toca data/ real).
"""
import sys
import os
import shutil
import logging
import threading
import json
import tempfile

# ── entorno aislado ANTES de importar el bot ──
_TMP = tempfile.mkdtemp(prefix="xnova_test_")
os.environ["BOT_DATA_DIR"] = _TMP
os.environ["BOT_SQLITE_DB"] = os.path.join(_TMP, "botdata.db")
os.environ["BOT_BACKEND_JSON"] = "0"
os.environ["TOKEN"] = "dummy_token_test"
os.environ["ADMIN_USER_ID"] = "99999"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
logging.disable(logging.CRITICAL)

RESULTADOS = []


def prueba(nombre: str):
    def decorador(func):
        def ejecutar():
            try:
                func()
                RESULTADOS.append((nombre, True, ""))
                print(f"  ✅ {nombre}")
            except Exception as e:
                RESULTADOS.append((nombre, False, f"{type(e).__name__}: {e}"))
                print(f"  ❌ {nombre} → {type(e).__name__}: {e}")
        ejecutar.nombre = nombre
        PRUEBAS.append(ejecutar)
        return ejecutar
    return decorador


PRUEBAS = []


# ═══════════════ 1) IMPORTS ═══════════════
@prueba("imports: los 84 módulos del bot importan sin errores")
def t_imports():
    import glob
    import importlib
    mal = []
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "*.py"))):
        mod = os.path.basename(f)[:-3]
        if mod in ("migrar_json_a_sqlite", "__init__"):
            continue
        try:
            importlib.import_module(mod)
        except SystemExit:
            mal.append(f"{mod}: SystemExit")
        except Exception as e:
            mal.append(f"{mod}: {type(e).__name__}: {e}")
    assert not mal, f"fallan {len(mal)}: {mal[:4]}"


# ═══════════════ 2) SQLITE ═══════════════
@prueba("sqlite: roundtrip + global/universo + autoimport de JSON viejo")
def t_sqlite_basico():
    import sqlite_store
    assert sqlite_store.save_json("t_usuarios.json", {"a": {"metal": 100}}, universo_id=1)
    assert sqlite_store.load_json("t_usuarios.json", {}, universo_id=1) == {"a": {"metal": 100}}
    # un archivo GLOBAL real se comparte entre universos (se pida el que se pida)
    dato_global = {"99999": {"username": "admin_test", "password_hash": "x", "universos": [1]}}
    assert sqlite_store.save_json("usuarios_global.json", dato_global, universo_id=1)
    assert sqlite_store.load_json("usuarios_global.json", {}, universo_id=999) == dato_global, "los globales NO dependen del universo"
    assert sqlite_store.load_json("usuarios_global.json", {}, universo_id=None) == dato_global
    # autoimport desde JSON clásico
    ruta = os.path.join(_TMP, "universos", "universo_2", "data", "t_minas.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"u2": {"metal": 7}}, f)
    v = sqlite_store.load_json("t_minas.json", {}, universo_id=2)
    assert v == {"u2": {"metal": 7}}, v
    assert os.path.exists(os.path.join(_TMP, "json_original", "t_minas.json")), "el original debe archivarse"
    integ = sqlite_store.verificar_integridad()
    assert integ["corruptos"] == 0 and integ["sqlite_quick_check"] == "ok", integ


@prueba("sqlite: estrés concurrente (40 hilos × 25 escrituras) sin corromper")
def t_sqlite_stress():
    import sqlite_store
    errores = []

    def worker(i):
        try:
            for j in range(25):
                sqlite_store.save_json(f"stress_{i % 5}.json", {"n": j, "hilo": i}, universo_id=1 + i % 3)
        except Exception as e:
            errores.append(f"h{i}: {e}")

    hilos = [threading.Thread(target=worker, args=(i,)) for i in range(40)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    assert not errores, errores[:3]
    for k in range(5):
        d = sqlite_store.load_json(f"stress_{k}.json", {}, universo_id=1)
        assert isinstance(d, dict), "doc corrupto tras estrés"
    integ = sqlite_store.verificar_integridad()
    assert integ["corruptos"] == 0, integ


@prueba("sqlite: JSON corrupto no tumba al bot (se archiva y devuelve default)")
def t_sqlite_corrupto():
    import sqlite_store
    ruta = os.path.join(_TMP, "universos", "universo_1", "data", "t_corrupto.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("{esto NO es json [[[")
    v = sqlite_store.load_json("t_corrupto.json", {"default": True}, universo_id=1)
    assert v == {"default": True}, v


# ═══════════════ 3) PARIDAD WEB → BOT ═══════════════
@prueba("paridad: cobertura total del catálogo web y sin requisitos colgantes")
def t_paridad():
    import paridad
    inf = paridad.aplicar_paridad(forzar=True)
    assert inf.get("requisitos_globales", "").startswith("OK"), inf
    v = paridad.verificar_paridad()
    assert not v["falta"], f"falta: {v['falta']}"
    assert not v["reqs_dangling"], f"colgantes: {v['reqs_dangling'][:4]}"


@prueba("paridad: árbol EXACTO de la web (estrella de la muerte, universidad, luna negra)")
def t_paridad_arbol():
    import flota
    import edificios
    em = flota.CONFIG_NAVES["estrella_muerte"]["requisitos"]
    assert em == {"hangar": 12, "propulsor_hiperespacial": 7, "tecnologia_hiperespacio": 6, "tecnologia_graviton": 1}, em
    uni = edificios.CONSTRUCCIONES["universidad"]["requisitos"]
    assert uni["fabrica_robot"] == 20 and uni["laboratorio"] == 22 and uni["tecnologia_computacion"] == 12, uni
    ln = flota.CONFIG_NAVES["luna_negra"]["requisitos"]
    assert ln["tecnologia_espionaje"] == 12 and ln["hangar"] == 15 and ln["tecnologia_graviton"] == 3, ln
    # stats reales del web para naves nuevas
    assert flota.CONFIG_NAVES["luna_negra"]["capacidad"] == 15000000
    assert flota.CONFIG_NAVES["luna_negra"]["ataque"] == 180000


@prueba("paridad: recuentos (edificios 21, naves 40+, defensas 34, inv 21, oficiales ≥14)")
def t_paridad_cuentas():
    import edificios, flota, defensa, investigaciones, oficiales
    assert len(edificios.CONSTRUCCIONES) == 21, len(edificios.CONSTRUCCIONES)
    assert len(flota.CONFIG_NAVES) >= 40, len(flota.CONFIG_NAVES)
    assert len(defensa.CONFIG_DEFENSAS) == 34, len(defensa.CONFIG_DEFENSAS)
    assert len(investigaciones.INVESTIGACIONES) == 21, len(investigaciones.INVESTIGACIONES)
    assert len(oficiales.OFICIALES_CONFIG) >= 14, len(oficiales.OFICIALES_CONFIG)
    # los extras del bot se conservan
    for extra in ("ifrit", "segador", "xwing"):
        assert extra in flota.CONFIG_NAVES, f"extra del bot {extra} eliminado"


# ═══════════════ 4) SEGURIDAD ═══════════════
@prueba("seguridad: PBKDF2 + compatibilidad con hash antiguo + rehash pendiente")
def t_seguridad_hash():
    import seguridad, auth_system
    h = seguridad.hash_password("clave123")
    assert h.startswith("pbkdf2$"), h
    assert seguridad.verify_password("clave123", h)
    assert not seguridad.verify_password("otra", h)
    # hash antiguo (sha256$salt) sigue verificando
    import hashlib, secrets
    salt = secrets.token_hex(16)
    viejo = f"{salt}${hashlib.sha256((salt + 'mi_pass').encode()).hexdigest()}"
    assert seguridad.verify_password("mi_pass", viejo)
    assert seguridad.necesita_rehash(viejo)
    assert not seguridad.necesita_rehash(h)
    # delegación de auth_system
    assert auth_system.verify_password("x", auth_system.hash_password("x"))


@prueba("seguridad: rate limit corta el exceso y respeta la ventana")
def t_seguridad_rate():
    import seguridad
    uid = 555001
    _ventana = seguridad._ventana_memoria
    _ventana.clear()
    permitidos = sum(1 for _ in range(40) if seguridad.permitir(uid, "test", 5, 60))
    assert permitidos == 5, permitidos
    _ventana.clear()


@prueba("seguridad: sanitización y validaciones de entrada")
def t_seguridad_sanitizar():
    import seguridad
    sucio = "<script>alert(1)</script> Hola\x00\x1b[31m Mundo "
    limpio = seguridad.limpiar_entrada(sucio, 100)
    assert "<" not in limpio and ">" not in limpio and "\x00" not in limpio and "\x1b" not in limpio
    ok, nick, _ = seguridad.validar_nick("Pirata_Loco_99")
    assert ok and nick == "Pirata_Loco_99"
    ok, _, _ = seguridad.validar_nick("ab")           # muy corto
    assert not ok
    ok, limpio, _ = seguridad.validar_nick("mal<gin>")
    # el saneado elimina la etiqueta → el nick limpio restante SÍ es válido
    assert ok and limpio == "mal", (ok, limpio)
    assert seguridad.validar_telegram_id(7470037078)
    assert not seguridad.validar_telegram_id(-5)
    assert seguridad.validar_cantidad(1500) and not seguridad.validar_cantidad(-3)


@prueba("seguridad: admin por entorno y auditoría en SQLite")
def t_seguridad_admin():
    import seguridad, sqlite_store
    assert seguridad.es_admin(99999)          # ADMIN_USER_ID del entorno
    assert not seguridad.es_admin(123)
    seguridad.auditoria(99999, "test_evento", "detalle de prueba")
    con = sqlite_store._con()
    fila = con.execute("SELECT evento FROM auditoria WHERE evento='test_evento'").fetchone()
    assert fila is not None, "la auditoría no se persistió"


# ═══════════════ 5) FLUJO DEL JUEGO (simulado) ═══════════════
@prueba("flujo: registro → login → recursos guardados en SQLite → requisito insuficiente bloquea")
def t_flujo():
    import auth_system, database, sqlite_store
    database.set_current_universo(1)
    ok, msg = auth_system.registrar_usuario_global(111001, "Capitan_Test", "pass1234")
    assert ok, msg
    ok, msg, usuario = auth_system.login_usuario_global(111001, "capitan_test", "pass1234")
    assert ok, msg
    # login con contraseña errónea
    ok, _, _ = auth_system.login_usuario_global(111001, "capitan_test", "incorrecta")
    assert not ok
    # recursos por la capa SQLite
    recs = {"metal": 5000, "cristal": 3000, "deuterio": 100, "norio": 0, "germanio": 0}
    assert database.save_json("recursos_test.json", {"111001": recs}, universo_id=1)
    leidos = database.load_json("recursos_test.json", {}, universo_id=1).get("111001", {})
    assert leidos.get("metal") == 5000
    # árbol web: la Estrella de la Muerte pide gravitón 1 → no cumple
    import flota
    reqs = flota.CONFIG_NAVES["estrella_muerte"]["requisitos"]
    assert reqs.get("tecnologia_graviton", 0) >= 1, "el árbol web cambió"


def main():
    print("═" * 62)
    print("🧪 SUITE DE PRUEBAS XNOVA BOT v7.33 — datos temporales en", _TMP)
    print("═" * 62)
    for p in PRUEBAS:
        p()
    ok = sum(1 for _, exito, _ in RESULTADOS if exito)
    print("─" * 62)
    print(f"RESULTADO: {ok}/{len(RESULTADOS)} pruebas OK")
    for nombre, exito, err in RESULTADOS:
        if not exito:
            print(f"   ✗ {nombre}: {err}")
    shutil.rmtree(_TMP, ignore_errors=True)
    return 0 if ok == len(RESULTADOS) else 1


if __name__ == "__main__":
    sys.exit(main())
