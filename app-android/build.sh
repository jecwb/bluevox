#!/bin/sh
# Monta o APK do Controle BlueVox sem Android Studio (Ubuntu 24.04):
#   sudo apt install aapt apksigner android-sdk-platform-23 dalvik-exchange zipalign openjdk-17-jdk-headless
# Uso: sh build.sh CHAVE.keystore   (senha da chave em BLUEVOX_KS_PASS)
set -e
cd "$(dirname "$0")"
VERSAO_NOME="2.15.0"
VERSAO_CODIGO=1
JAR=/usr/lib/android-sdk/platforms/android-23/android.jar
CHAVE="$1"
[ -n "$CHAVE" ] || { echo "Uso: sh build.sh CHAVE.keystore"; exit 1; }
rm -rf build && mkdir -p build/gen build/classes
aapt package -f -M AndroidManifest.xml -S res -I "$JAR" -J build/gen -F build/base.apk \
  --min-sdk-version 16 --target-sdk-version 23 --version-code "$VERSAO_CODIGO" --version-name "$VERSAO_NOME"
javac -encoding UTF-8 --release 8 -nowarn -Xlint:-options -cp "$JAR" -d build/classes $(find src build/gen -name '*.java')
dalvik-exchange --dex --min-sdk-version=16 --output=build/classes.dex build/classes
cp build/base.apk build/sem-assinatura.apk
(cd build && aapt add sem-assinatura.apk classes.dex >/dev/null)
zipalign -f 4 build/sem-assinatura.apk build/alinhado.apk
apksigner sign --ks "$CHAVE" --ks-pass env:BLUEVOX_KS_PASS --out build/controle-bluevox.apk build/alinhado.apk
apksigner verify build/controle-bluevox.apk
echo "Pronto: $(pwd)/build/controle-bluevox.apk"
