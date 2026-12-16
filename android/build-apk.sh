#!/bin/bash
# Compila la APK oficial de KlikCuba (WebView de la tienda) SIN Gradle:
# aapt2 -> javac -> d8 -> zip -> zipalign -> apksigner (firma v1+v2+v3).
set -e
SDK=/home/z/my-project/tools/android-sdk
BT=$SDK/android-14
PLAT=$SDK/android-34/android.jar
SRC=/home/z/my-project/scripts/apk-src
OUT=/home/z/my-project/download/klikcuba-tienda.apk
BUILD=$SRC/build

rm -rf "$BUILD"
mkdir -p "$BUILD/obj" "$BUILD/dex"

echo "== 1) Iconos (regenerar) =="
python3 /home/z/my-project/scripts/apk-icon.py

echo "== 2) aapt2 compile =="
"$BT/aapt2" compile --dir "$SRC/res" -o "$BUILD/res.zip"

echo "== 3) aapt2 link =="
"$BT/aapt2" link -o "$BUILD/base.apk" -I "$PLAT" \
  --manifest "$SRC/AndroidManifest.xml" \
  --min-sdk-version 21 --target-sdk-version 34 \
  --java "$BUILD/gen" \
  --auto-add-overlay -R "$BUILD/res.zip"

echo "== 4) Compilar Java (ecj) =="
java -jar "$SDK/ecj.jar" -source 1.8 -target 1.8 -bootclasspath "$PLAT" -classpath "$PLAT" \
  -d "$BUILD/obj" -nowarn -proceedOnError $(find "$SRC/src" "$BUILD/gen" -name "*.java"); true
[ "$(find "$BUILD/obj" -name '*.class' | wc -l)" -gt 0 ] || { echo "ERROR: no se produjeron clases"; exit 1; }
# CRÍTICO: MainActivity y KlikApp DEBEN estar compiladas (si falta alguna,
# la APK instala pero "se abre y se cierra sola": ClassNotFoundException al
# arrancar; con KlikApp faltando falla el propio arranque de la aplicación).
for CLASE in MainActivity KlikApp R$string R$mipmap; do
  [ -f "$BUILD/obj/cu/klikcuba/tienda/$CLASE.class" ] || { echo "ERROR: falta compilar $CLASE.class"; exit 1; }
done

echo "== 5) d8 (dex) =="
"$BT/d8" --release --lib "$PLAT" --min-api 21 --output "$BUILD/dex" $(find "$BUILD/obj" -name "*.class")
[ -f "$BUILD/dex/classes.dex" ] || { echo "ERROR: sin classes.dex"; exit 1; }

echo "== 6) Empaquetar classes.dex =="
(cd "$BUILD/dex" && zip -q -j "$BUILD/base.apk" classes.dex)

echo "== 7) zipalign =="
"$BT/zipalign" -f 4 "$BUILD/base.apk" "$BUILD/aligned.apk"

echo "== 8) Keystore (crear si falta) =="
KS="$SRC/klikcuba.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias klikcuba -keyalg RSA -keysize 2048 \
    -validity 36500 -storepass klikcuba2026 -keypass klikcuba2026 \
    -dname "CN=KlikCuba, OU=KlikCuba, O=KlikCuba, L=La Habana, ST=La Habana, C=CU"
  echo "keystore nuevo creado (validez 100 años)"
fi

echo "== 9) Firmar (v1+v2+v3) =="
"$BT/apksigner" sign --ks "$KS" --ks-key-alias klikcuba \
  --ks-pass pass:klikcuba2026 --key-pass pass:klikcuba2026 \
  --out "$OUT" "$BUILD/aligned.apk"

echo "== 10) Verificar =="
"$BT/apksigner" verify --print-certs "$OUT" | head -4
"$BT/aapt" dump badging "$OUT" | grep -E "^package|application-label|sdkVersion|targetSdkVersion|uses-permission" | head -8
ls -la "$OUT"
echo "APK LISTA: $OUT"
