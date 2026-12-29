#!/bin/sh

# SPDX-FileCopyrightText: 2026 dtwinuz and bitg contributors
#
# SPDX-License-Identifier: MIT OR Apache-2.0

# bitg macOS o'rnatuvchisi:  curl -fsSL https://bitg.uz/mac.sh | sh
#
# Nega Terminal orqali: bitg .pkg hozircha Apple Developer ID bilan imzolanmagan (u pullik, $99/yil).
# Brauzer yuklagan faylga macOS "karantin" belgisini qo'yadi va Finder uni Gatekeeper'da to'xtatadi
# ("Open Anyway" kerak bo'ladi). curl karantin belgisini qo'ymaydi, `installer` esa Finder tekshiruvidan
# o'tmaydi — shuning uchun ogohlantirishsiz o'rnatiladi. Xavfsizlik SHA-256 bilan: fayl bitg.uz va GitHub
# Releases'dagi bilan bir xil bo'lmasa, o'rnatilmaydi.
# Bu fayl tools/site/build.py da shablondan yig'iladi (versiya va SHA-256 relizdan).
set -eu

NAME="{{macName}}"
SHA="{{macSha}}"
URL="https://bitg.uz/download/$NAME"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "bitg: bu skript faqat macOS uchun. Boshqa tizimlar: https://bitg.uz/yuklab-olish/" >&2
  exit 1
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT INT TERM

echo "bitg: $NAME yuklanmoqda..."
curl -fL --proto '=https' --tlsv1.2 --progress-bar -o "$TMP/$NAME" "$URL"

GOT="$(shasum -a 256 "$TMP/$NAME" | cut -d' ' -f1)"
if [ "$GOT" != "$SHA" ]; then
  echo "bitg: SHA-256 mos emas (kutilgan $SHA, kelgan $GOT) — o'rnatilmadi." >&2
  exit 1
fi
echo "bitg: SHA-256 to'g'ri."

echo "bitg: o'rnatilmoqda — Mac parolingiz so'raladi (yozganda ko'rinmaydi)."
sudo installer -pkg "$TMP/$NAME" -target /

echo
echo "bitg o'rnatildi: /Library/Input Methods/bitg.app"
echo "Control + Probel (yoki 🌐) bilan «bitg» ni tanlang. Ro'yxatda bo'lmasa: tizimdan chiqib qayta kiring."
