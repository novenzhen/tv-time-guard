#!/usr/bin/env bash
# 电视时光卫士 打包脚本（Git Bash）
# 不依赖 Gradle，直接使用 Android SDK 的 aapt2 / javac / d8 / zipalign / apksigner。
# 用法：bash build.sh   （可用环境变量 SDK 指定 SDK 目录，默认 ../tools/sdk）
set -euo pipefail
cd "$(dirname "$0")"

SDK="${SDK:-../tools/sdk}"
BT="$(ls -d "$SDK"/build-tools/*/ | sort -V | tail -1)"; BT="${BT%/}"
PLAT="$(ls -d "$SDK"/platforms/*/ | head -1)"; PLAT="${PLAT%/}"
AJ="$PLAT/android.jar"
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}"
JAVAC="${JAVA}javac"
KEYTOOL="${JAVA}keytool"
BUILD=build
DIST=dist
KEY="${KEYSTORE:-keystore.jks}"
KS_PASS="${KS_PASS:-tvguard2026}"  # 本地自签名默认口令，可用环境变量 KS_PASS 覆盖
VERSION=1.4.0

for f in "$BT/aapt2.exe" "$BT/d8.bat" "$BT/zipalign.exe" "$BT/apksigner.bat" "$AJ"; do
  [ -e "$f" ] || { echo "缺少工具: $f"; exit 1; }
done

rm -rf "$BUILD" "$DIST" >/dev/null 2>&1 || true
mkdir -p "$BUILD/gen" "$BUILD/classes" "$BUILD/dex" "$DIST"

echo "[1/6] 编译资源"
"$BT/aapt2.exe" compile --dir res -o "$BUILD/res.zip"
"$BT/aapt2.exe" link -o "$BUILD/base.apk" -I "$AJ" \
  --manifest AndroidManifest.xml -A assets "$BUILD/res.zip" --java "$BUILD/gen" \
  --min-sdk-version 23 --target-sdk-version 30 \
  --version-code 9 --version-name "$VERSION"

echo "[2/6] 编译 Java"
find src -name '*.java' | sed 's#\\#/#g' > "$BUILD/sources.txt"
echo "$BUILD/gen/com/tvguard/R.java" >> "$BUILD/sources.txt"
"$JAVAC" --release 8 -encoding UTF-8 -Xlint:none -classpath "$AJ" -d "$BUILD/classes" @"$BUILD/sources.txt"

echo "[3/6] 生成 dex"
(cd "$BUILD/classes" && find . -name '*.class' | sed 's#\\#/#g; s#^./##') > "$BUILD/classes.txt"
BTFULL="$(cd "$BT" && pwd)"
AJFULL="$(cd "$PLAT" && pwd)/android.jar"
OUTFULL="$(cd "$BUILD" && pwd)/dex"
(cd "$BUILD/classes" && "$BTFULL/d8.bat" --release --min-api 23 --lib "$AJFULL" --output "$OUTFULL" com/tvguard/*.class)

echo "[4/6] 合并 dex"
python - "$BUILD/base.apk" "$BUILD/dex/classes.dex" <<'PY'
import sys, zipfile
apk, dex = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(apk, 'a', zipfile.ZIP_DEFLATED)
z.write(dex, 'classes.dex')
z.close()
PY

echo "[5/6] 对齐"
"$BT/zipalign.exe" -f -p 4 "$BUILD/base.apk" "$BUILD/aligned.apk"

if [ ! -f "$KEY" ]; then
  echo "[5/6] 生成签名证书（首次构建）"
  "$KEYTOOL" -genkeypair -keystore "$KEY" -alias tvguard -keyalg RSA -keysize 2048 -validity 36500 \
    -storepass "$KS_PASS" -keypass "$KS_PASS" -dname "CN=TV Time Guard, O=Home, C=CN" >/dev/null 2>&1
fi
echo "[6/6] 签名"
"$BT/apksigner.bat" sign --ks "$KEY" --ks-key-alias tvguard --ks-pass "pass:$KS_PASS" \
  --key-pass "pass:$KS_PASS" --out "$DIST/TVTimeGuard-$VERSION.apk" "$BUILD/aligned.apk"
"$BT/apksigner.bat" verify "$DIST/TVTimeGuard-$VERSION.apk" && echo "签名校验通过"

cp "$DIST/TVTimeGuard-$VERSION.apk" "$DIST/电视时光卫士-$VERSION.apk"
ls -la "$DIST"
echo "完成：$DIST/电视时光卫士-$VERSION.apk"
