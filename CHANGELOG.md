# O'zgarishlar tarixi

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versiyalar: [SemVer](https://semver.org/).

## [Unreleased]

## [0.7.3] — 2026-12-29

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md). Windows va Linux dasturida o'zgarish yo'q.

### Qo'shildi
- **Mac paketi** (`bitg-0.7.3-macos.pkg`): 0.5.0 dan keyingi relizlarda u yo'q edi.

### O'zgardi
- **Sayt: kam matn, ko'proq rasm** — ichki sahifalar ikonkali ochiladigan bo'limlarga o'tdi, kirish matni bir gap.
  Yuklab olish sahifasida tizim tanlanadi va uch qadam rasm bilan ko'rsatiladi. Bosh sahifaga «belgilang va bosing» namunasi
  qo'shildi.
- Bog'liqliklar: GitHub Actions, Caddy 2.11.9, Python 3.15.2 (sayt statistikasi), PySide6 6.12.1 (sinov), Ubuntu 26.04 (sinov konteyneri).

## [0.7.2] — 2026-12-29

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md). Mac paketi bu relizda yo'q, oxirgisi — 0.5.0.

### Qo'shildi
- **Windows sozlamalari: «Belgilab o'girish» sahifasi** — belgilangan matn, tugma va natija rasm bilan: biri yangi
  lotinga (Ctrl+Shift+Y), ikkinchisi eski lotinga (Ctrl+Shift+O). «Boshqa…» istalgan birikmani yozib oladi, sahifada
  sinov maydoni bor.

### O'zgardi
- **Windows sozlamalari** — har qatorda ikonka va oldin → keyin namunasi; uzun izohlar ⓘ ortida.
- Eski lotinga o'giradigan tugma yangi o'rnatishda yoqiq (`hotkey_old_keys=ctrl+shift+o`). Faylda bo'sh yozilgan
  bo'lsa, o'chiq qoladi.
- Tanlash uchun tayyor birikmalar: Ctrl+Shift+Y, Alt+Y, F8 va Ctrl+Shift+O, Alt+O, F9. Avvalgi tanlov saqlanadi.

### Tuzatildi
- **Ilova ichida yangilanish**: «Yangilash» bosilganda manifest qayta o'qiladi. Avval ilova oldinroq topilgan versiyani
  o'rnatardi, shuning uchun 0.5 dan 0.7 ga 0.6 orqali o'tish mumkin edi. `stable.json` da `versions` ro'yxati bor:
  versiyani tanlash mumkin (faqat joriydan yangilari).
- **Reliz zanjiri** — `verify` va `publish` faqat reliz artifact'larini oladi, `e2e-logs` reliz fayllariga aralashmaydi.
- Tugma `cyrillic=0` bo'lganda ham belgilangan kirill matnni o'giradi.
- Sekin dasturlarda belgilangan matnning nusxalanishi 300 ms o'rniga 600 ms kutiladi.

## [0.7.1] — 2026-12-29

Teg qo'yilgan, reliz nashr qilinmagan (nashr qadami sinov jurnallarini reliz fayli deb sanagan): o'zgarishlar 0.7.2 da.

### Qo'shildi
- **Windows: Scoop** — `scoop bucket add dtwinuz https://github.com/dtwinuz/scoop-bucket`, keyin
  `scoop install dtwinuz/bitg`. Bucket relizdagi MSI'ni SHA-256 va attestation bilan tekshirib o'zi yangilanadi.
- **Kanallar monitori** (`channels` workflow, `tools/release/channels.py`): har kuni bitg.uz, apt, pacman, Homebrew,
  Scoop, crates.io, Chocolatey, winget va AUR so'nggi relizga yetganini tekshiradi; ortda qolgan kanal uchun issue
  ochadi va hammasi joyiga tushgach yopadi.
- **Linux: Fedora/openSUSE `.rpm` va Nix**: `packaging/rpm/bitg.spec` (`bitg` + `fcitx5-bitg`, vendored crate'lar
  bilan oflayn yig'ish, `make-srpm.sh`) va `flake.nix` + `packaging/nix` (nixpkgs uslubidagi retseptlar). CI'da
  Fedora va Tumbleweed'da yig'iladi, `rpmlint`, o'rnatib-o'chirib sinaladi; `nix flake check`. COPR, OBS va
  nixpkgs'da hali e'lon qilinmagan.

### Tuzatildi
- **Fcitx5 qo'shimchasi so'zlarni o'girmasdi** (v0.2.0 dan beri): har tugmada `set_suspended` chaqirilgani uchun
  dvigatel yig'ilayotgan so'zni har safar tashlab yuborardi. `bitg-ime` da tuzatildi.
- Fcitx5: fokus ketganda preedit'dagi so'z ikki marta yozilmaydi.
- IBus: Super (Mod4) bilan tugma birikmalari endi yutib yuborilmaydi, tizim va dastur tezkor tugmalari ishlaydi.
  Fcitx5'da ham Super/Super2 bilan bosilgan tugma dasturga o'tadi.
- macOS: dvigatel natijasidagi ikkala satr (yoziladigan va preedit) dasturga uzatilishidan oldin nusxalanadi —
  dastur `insertText` ichida kiritish usuliga qayta murojaat qilsa bo'shatilgan xotira o'qilmaydi.
- CLI: stdin'dagi BOM'li UTF-16 (PowerShell quvuri) va UTF-8 BOM to'g'ri o'qiladi; UTF-8 bo'lmagan kirish endi
  jimgina bo'sh natija bermaydi — xato va chiqish kodi 1. `bitg file`/`diff` `.md` faylda kod bloklari, `kod` va
  havola manzillarini o'girmaydi. `old`/`cyr` (va `--old`) yangi alifboga oid sozlamalarni (`--exceptions`,
  `--no-guard`, `--no-cyrillic`, `--tutuq`) jimgina e'tiborsiz qoldirmay, xato beradi.
- Yadro: NFD ko'rinishidagi harflar (o + birlashuvchi belgi) oldin birlashtiriladi; eski lotinga qaytarish so'zma-so'z
  ishlaydi (so'z ichidagi aralash yozuv buzilmaydi); uzun matnda kontekst bir marta hisoblanadi (katta faylda tezroq).
  Baholash to'plamida to'g'ri so'zlar: uz 2966 → 2971, apostrofsiz 2436 → 2438, en 2992 (o'zgarmadi).
  `bitg-core` crate'i litsenziya matnlari va `NOTICE` bilan chiqadi.
- Linux panel belgisi: `settings.ini`/`exceptions.txt` o'qib bo'lmasa (buzuq UTF-8, ruxsat) muharrir bo'sh
  ochilib, saqlashda fayl ustidan yozilmaydi; runtime papkasi va qulf fayli egasi/ruxsati tekshiriladi (symlink yo'q).
- Brauzer kengaytmasi: yozayotganda o'girish login, email, URL, telefon, bir martalik kod va karta maydonlariga
  tegmaydi (`autocomplete`/`inputmode`).
- Sayt: har sahifaning o'z OG rasmi bor (yo'qlari qo'shildi, build yo'q rasmda to'xtaydi); 404 sahifasida canonical
  yo'q. `llms.txt` yangi sahifalar bilan to'ldirildi.
- Bot va `/mcp`: ulanishlar soni, katta so'rovlar va vaqt chegarasi; Telegram'ga yuborish alohida navbatda, limitlar
  xotirasi tozalanadi; MCP `serverInfo.version` relizdagi bitg versiyasini ko'rsatadi. Caddy: so'rov tanasi uchun
  vaqt va hajm chegarasi.

### Xavfsizlik
- Windows: maxfiy maydonda (parol, PIN, `IS_PRIVATE`) harflar buferlanmaydi, istisno o'rganilmaydi, AltGr/klaviatura
  xaritasi ishlamaydi; maydon turi noma'lum bo'lsa IMM signali ham hisobga olinadi. Standart o'chirilgan dasturlar
  ro'yxatiga masofaviy ish stoli va virtual mashina oynalari qo'shildi (`enabled_apps` bilan foydalanuvchi tanlovi
  saqlanadi).
- Windows yangilovchisi: versiya qat'iy formatda, yuklab olish manzili aynan shu versiya tegiga ishora qilishi
  shart, tizim dasturlari to'liq yo'l bilan chaqiriladi.
- Reliz zanjiri: teg faqat `main` tarixidagi commit'dan reliz chiqaradi (core jamoasidan tashqari teg qo'yib
  bo'lmaydi — ruleset), barcha manifestlardagi versiya va CHANGELOG bo'limi tekshiriladi
  (`tools/release/check_versions.py`), haqiqiy Windows e2e o'tmasa reliz yaratilmaydi. AUR SSH kaliti vaqtinchalik
  papkada, `~/.ssh` ga yozilmaydi; Dependabot yangi versiyalarni 14 kun kutadi.
- **bitg.uz konvertori ishlatadigan wasm yadro ham relizda va attestation bilan**: `build.yml` uni CI'da yig'ib
  sinaydi (`bitg-core-<versiya>.wasm`), provenance va SBOM yozadi; `deploy.sh` brauzerga beriladigan faylni
  relizdan olib tekshiradi, lokal kompilyatsiya qilmaydi (0.7.0 dan keyingi relizlarda; eski relizda yoki `WASM_SOURCE=main` bilan
  ogohlantirish bilan lokal yig'iladi).
- bitg.uz serveri: `bitg-site` konteyneri faqat o'qish rejimida, `NET_BIND_SERVICE` dan boshqa huquqsiz; Caddy va
  Python image'lari digest bilan qotirilgan va Dependabot kuzatadi. Deploy bir vaqtda bitta, yangi reliz
  ko'tarilmasa yoki eski sha'ni qaytarsa symlink, Caddyfile va compose avtomatik oldingisiga qaytadi.
- Telegram e'lon tokeni (`BITG_DEVBOT_TOKEN`) repo darajasidan `announce` environment'iga ko'chdi: faqat `main` va
  `v*` teglardagi workflow oladi.
- Windows: yangilanishdan keyin `%LOCALAPPDATA%\bitg\updates` da qolgan eski MSI ilova keyingi ochilganda
  o'chiriladi.

## [0.7.0] — 2026-12-25

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md).

### Qo'shildi
- Kirill → eski lotin: `to_old` (tugma, «Matnni o'girish», `bitg old`, `bitg file --old`, sayt, kengaytma, MCP) kirill
  matnni ham o'giradi. Aralash matnda eski lotin so'zlar o'zgarmaydi. `cyrillic=0` bo'lsa tugma kirillga tegmaydi.
- Windows, Qoidalar: «Eski lotinga o'girish tugmasi» (`hotkey_old_keys`) endi oynada tanlanadi, standart — o'chiq.
  Tugma boshqa dasturda band bo'lsa, shu yerda yoziladi.

### Tuzatildi
- Kirill → lotin imlosi: объект → obyekt, съезд → syezd, адъютант → adyutant (oldin obʼyekt, sʼyezd); мўъжиза → möjiza
  (ö dan keyin tutuq yozilmaydi); павильон → pavilyon, бульон → bulyon (oldin pavilon, bulon); сентябрь → sentabr,
  октябрь → oktabr, бюджет → budjet. маъюс, масъул kabi so'zlarda tutuq qoladi.
- PDF va macOS'dan nusxalangan kirill matnda й, ў, ё ikki belgidan iborat bo'lsa ham to'g'ri o'giriladi.

## [0.6.0] — 2026-12-24

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md).

### Qo'shildi
- Windows: matn belgilab probel yoki Enter bosilsa, u o'rnida yangi alifboga o'giriladi (taklif #NQ597Y). Faqat o'zgargan harflar
  almashadi, kursor oxiriga qo'yiladi. O'giriladigan so'z bo'lmasa, maydon maxfiy yoki faqat o'qiladigan bo'lsa —
  tugma odatdagidek ishlaydi. Matnini TSF'ga bermaydigan dasturlarda (Telegram Desktop) ishlamaydi: u yerda `Ctrl+Shift+Y`.
  Sozlama: `select_space` (standart 1), «Belgilab, probel yoki Enter bilan o'girish».

### Tuzatildi
- Zaxira yo'l (Telegram Desktop): birinchi so'z o'girilmay qolardi — sichqoncha bilan yuborilgandan, hammasi Backspace
  bilan o'chirilgandan, Ctrl/Alt/Win yoki Esc bosilgandan keyin. Endi so'z boshida dasturdan maydon bo'shligi
  so'raladi (faqat uzunlik, `IMR_RECONVERTSTRING`), Ctrl/Alt/Win'ning o'zi esa so'zni bekor qilmaydi.
- Zaxira yo'l: strelka, Home/End, Delete bilan tuzatilgan so'z ham, probeli o'chirilib davom ettirilgan so'z ham
  probel va Enter'da o'giriladi. Boshi noma'lum bo'lak faqat o'zi butun o'zbekcha so'z bo'lsa o'giriladi.
- Kursor so'z ichida turganda Enter butun so'zni o'giradi va kursor joyida qoladi. Probel va Enter'dan oldin matn
  dasturdan qayta o'qiladi: kursor ko'chganini xabar qilmaydigan dasturda ham so'z topiladi.

## [0.5.2] — 2026-12-24

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md). 0.5.1 tegi qo'yilgan, lekin reliz chiqmagan: GitHub'da macOS runner
topilmadi. Bu relizda Mac paketi yo'q, Mac uchun 0.5.0 qoladi.

### Qo'shildi
- macOS (sinov): Terminal orqali o'rnatish — `curl -fsSL https://bitg.uz/mac.sh | sh`; paket SHA-256 bilan tekshiriladi.

### Xavfsizlik
- Bog'liqliklar yangilandi: `serde_json` 1.0.157 (RUSTSEC-2026-0649, -0650, -0659), `url` 2.5.9
  (RUSTSEC-2026-0592), `cookie` 0.18.3 (GHSA-8wcq-xq25-7fhm).

### Tuzatildi
- Windows: oxirgi so'zdan keyin probelsiz Enter bosilsa ham so'z o'giriladi — Telegram kabi dasturlarda xabar
  o'girilib ketadi. Parol maydonida Enter hech narsani o'zgartirmaydi.
- Backspace bilan qaytarilgan so'z faqat shu safar o'girilmaydi (oldin dastur yopilguncha o'girilmay qolardi).
- Sayt: «Yangi» rejimida eski→yangi harf juftligi namunalari (O‘ → Ö, G‘ → Ğ, Sh → Ş, Ch → Ç va чой → çoy)
  almashtirgich tomonidan o‘zi ham o‘girilmasin — `data-no-conv` bilan himoyalandi (`/savollar/`, `/yangi-alifbo/`,
  `/yangi-alifbo-qonuni/`, `/yangi-alifbo-kompyuter/`); aks holda `O‘ → Ö` ekranda `Ö → Ö` ko‘rinardi.

## [0.5.0] — 2026-11-17

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md).

### Qo'shildi
- **«Taklif» klaviatura tartibi (rasmiy emas)** ([#106](https://github.com/dtwinuz/bitg/pull/106)): Senatda
  (10.09.2026) Davlat tilini rivojlantirish departamenti ko'rsatgan «ma'qul variant» maketi asosida: `[` → Ö, `]` → Ğ,
  `;` → Ş, `'` → Ç, `\` → tutuq (U+02BC). Ko'chgan `[ ] \ ; '` belgilari AltGr / AltGr+Shift'da. Rasmiy texnik
  standart hali chiqmagani uchun sozlamalarda «Taklif (rasmiy emas)» deb belgilangan (`bitg-tsf` keymap, sozlamalar
  oynasi, `/klaviatura/`).
- **Google Docs, Sheets va Slides qo'shimchasi** ([#106](https://github.com/dtwinuz/bitg/pull/106),
  [#108](https://github.com/dtwinuz/bitg/pull/108), `integrations/google-workspace`): o'sha `bitg_core.wasm` Apps
  Script ichida ishlaydi, tarmoq so'rovi yo'q, faqat `*.currentonly` scope'lar. Faqat o'zgargan bo'laklar qayta
  yoziladi (format, havola va izoh saqlanadi); Sheets'da formula, son va sana tegilmaydi. Panel uz/ru/en. Google
  Workspace Marketplace ko'rib chiqishida.
- ChatGPT katalogi uchun plagin paketi (MCP + skill, `integrations/chatgpt`) ([#98](https://github.com/dtwinuz/bitg/pull/98)).
- **MCP serveri 2026-07-28 reviziyasini qo'llaydi**: `server/discover`, so'rovdagi `_meta` versiyasi, `resultType` va
  ro'yxat keshi (`ttlMs`, `cacheScope`), noma'lum metodga 404, qo'llanmagan versiyaga 400/-32022. Eski klientlar
  (`initialize`, 2024-11-05…2025-11-25) avvalgidek ishlaydi. Claude connector'i endi ulanadi.
- **Arch Linux: pacman ombori** (`bitg.uz/arch`). AUR'da yangi ro'yxatdan o'tish vaqtincha yopiq, shuning uchun Arch,
  Manjaro va EndeavourOS uchun o'z omborimiz: bir marta ulanadi, keyin `sudo pacman -Syu` bilan yangilanadi. Relizda
  `build.yml` Arch paketlarini (`bitg`, `fcitx5-bitg`) shu commit manbasidan `check()` bilan yig'adi va attestation
  yozadi; ular GitHub Release'ga ham qo'yiladi. Paket va baza apt ombori kaliti bilan imzolangan
  (`tools/arch/pacman_repo.py`).
- **Linux panel belgisi: istisnolar va lug'at muharriri** ([#84](https://github.com/dtwinuz/bitg/issues/84)): menyudagi
  «Istisnolar va lugʼat…» `exceptions.txt` ni tahrirlaydi (atomik yozuv, IME jonli oladi). «Panel belgisini yopish»
  nomi aniqlashtirildi: kiritish usuli ishlashda davom etadi.
- **CLI `--exceptions FAYL`** ([#39](https://github.com/dtwinuz/bitg/issues/39)): `bitg`, `explain`, `file`, `diff` da
  `exceptions.txt` formatidagi istisnolar va lug'at qatorlari.
- README: «Windows'da muammo bo'lsa» bo'limi ([#51](https://github.com/dtwinuz/bitg/issues/51)).
- **Ochiq MCP server `https://bitg.uz/mcp`** (`bot/src/mcp.rs`): AI yordamchilar (Claude, ChatGPT, Gemini CLI,
  Cursor) uchun `convert_text` vositasi — yangi alifbo, eski lotin, kirill; login yo'q, matn saqlanmaydi, IP
  bo'yicha daqiqasiga 120 so'rov. Ulash fayllari: `server.json` (MCP Registry `uz.bitg/bitg`),
  `gemini-extension.json`, Claude Code plagini va skill (`integrations/claude`), sayt sahifasi `/ai/`.
- C ABI uchun tashqi integratsion test `crates/bitg-core/tests/ffi.rs` ([#38](https://github.com/dtwinuz/bitg/issues/38)).
- **O'rnatuvchida maxfiylik oynasi va `UPDATECHECK`**: litsenziyadan keyin «Maxfiylik» oynasi (https://bitg.uz/maxfiylik/
  havolasi) va «Yangilanishlarni avtomatik tekshirish (bitg.uz)» belgisi. Jim o'rnatishda
  `msiexec /i bitg.msi UPDATECHECK=0`; qiymat `HKLM\SOFTWARE\bitg\UpdateCheck` ga yoziladi va foydalanuvchi hali
  tanlamagan bo'lsa ilova standarti bo'ladi (ilovada o'zgartirish mumkin). Administrator majburlashi:
  `HKLM\SOFTWARE\Policies\bitg\UpdateCheck` (DWORD 0|1) — tugma qulflanadi, 0 da qo'lda tekshirish ham yo'q.
- Windows binarlarida (`bitg-settings.exe`, `bitg.exe`, 64/32-bit `bitg_tsf.dll`) `VERSIONINFO`: ProductName,
  versiya Cargo'dan, CompanyName, LegalCopyright (`tools/winres/versioninfo.rs`) — SignPath imzolash sharti.
- **winget va Homebrew avtomatik yangilanadi.** `stores.yml` (release.yml chaqiradi): Komac (versiya va SHA-256
  qotirilgan) MSI attestation'i tekshirilgach winget-pkgs'ga PR ochadi; token faqat `winget` environment'ida.
  `dtwinuz/homebrew-tap` `autobump`: har 3 soatda yangi relizni topib, sha256 + attestation + macOS'da o'rnatish
  sinovidan keyin cask'ni yangilaydi (repolararo token yo'q). `packaging/` 0.4.0 ga yangilandi.
  Chocolatey (Windows'da o'rnatish sinovi, `CHOCO_API_KEY`) va AUR (Arch'da `check()` bilan yig'ish, alohida SSH
  kalit, server kaliti qotirilgan) ham `stores.yml` da; `packaging/aur` 0.4.0.
  Chocolatey paketi moderatsiya qoidalariga moslandi: title = `bitg`, owners = `dtwin` (community akkaunti),
  ikonka va litsenziya havolasi reliz tegiga qotirildi, tizim talablari va parametrlar tavsifda, o'rnatish logi
  muvaffaqiyatli o'rnatishdan keyin o'chiriladi.
- **Ubuntu sinov matritsasi** ([#75](https://github.com/dtwinuz/bitg/issues/75)): CI'da 22.04 da yig'ilgan paket
  24.04 da ham o'rnatilib, IBus e2e va panel belgisi sinovidan o'tadi. Yangi e2e: lotin va kirill kirish bir xil
  natija beradi (matnli va preedit dasturda), panel belgisi yozgan sozlama va istisno IME'ga jonli yetadi, BOM'li
  `settings.ini` ikkalasida bir xil o'qiladi; panel belgisi Xvfb ostida ishga tushadi va ikkinchi nusxa ochilmaydi.
  README: «Ubuntu'da muammo bo'lsa» va sinov matritsasi.
- `.deb`: `/etc/xdg/autostart/bitg.desktop` conffile — foydalanuvchi o'zgarishi yangilashda saqlanadi, `purge` da o'chadi.

### Tuzatildi
- Yolg'iz xorijiy nom apostrof tiklashda buzilmaydi: «Jordan keldi.» endi «Jördan» bo'lmaydi. Bosh harfli so'z
  faqat qisqa o'zak orqali taxmin qilinsa (jo'r|dan) tiklanmaydi; uzun o'zakli o'zbek nomlari (To'raqulovdan,
  G'iloniyga) avvalgidek tiklanadi. Eval o'zgarmadi (uz 2966, en 2992, uz-noapos 2436)
  ([#110](https://github.com/dtwinuz/bitg/pull/110)).
- Bosh harfli so'z U+02BB/U+02BC bilan (OʻZBEKISTON, GʻALABA, MAʻNO) endi o'giriladi: apostrof bosh harf
  tekshiruvida hisobga olinmaydi, avval O'Brien kabi nom deb qolib ketardi
  ([#106](https://github.com/dtwinuz/bitg/pull/106)).
- Xorijiy nom yonidagi xorijiy nom: «Michael Jordan» endi «Michael Jördan» bo'lmaydi
  ([#106](https://github.com/dtwinuz/bitg/pull/106)).
- Brendlar asl yozuvida qoladi: Marshall, Shokz, Chigo ([#101](https://github.com/dtwinuz/bitg/issues/101),
  [#107](https://github.com/dtwinuz/bitg/pull/107) — @wonmors).
- Brendlar asl yozuvida qoladi: Shein, Bershka, Shiseido ([#66](https://github.com/dtwinuz/bitg/issues/66)),
  Chirey, Changhe, Tchibo ([#65](https://github.com/dtwinuz/bitg/issues/65), [#70](https://github.com/dtwinuz/bitg/pull/70) — @Abdulazim1771).
- Linux indikatori `settings.ini` ni IME bilan bir xil o'qiydi: BOM, katta-kichik harfli kalit, noto'g'ri qiymat
  standartni o'zgartirmaydi ([#84](https://github.com/dtwinuz/bitg/issues/84)).
- `.deb`: indikatorning GTK/Python bog'liqliklari `Depends` dan `Recommends` ga — IBus dvigateli va CLI ularsiz ham
  o'rnatiladi ([#84](https://github.com/dtwinuz/bitg/issues/84)).

### Xavfsizlik
- Windows zaxira yo'li (SendInput, matn bermaydigan dasturlar): dastur IME'ni so'z davomida o'chirsa (parol maydoni),
  har so'z oxirida qayta tekshiriladi va so'z o'girilmaydi; maxfiy maydon belgisi kelishi bilan yig'ilgan harflar
  xotiradan tashlanadi ([#41](https://github.com/dtwinuz/bitg/issues/41)). Shu yo'lda har so'z oxirida maydonning
  input scope'i (parol, PIN) sinxron, faqat o'qish sessiyasida qayta o'qiladi — maydon turini TSF orqali beradigan
  dasturda maydon fokusni o'zgartirmasdan parolga aylansa ham keyingi so'z qayta yozilmaydi. Qt e2e: fokus olgan
  parol maydoni tegilmaydi (oldin va keyin nazorat so'zi bilan). Ma'lum cheklov: Qt (Telegram) maydon turini
  bermaydi, shuning uchun fokus o'zgarmasdan parolga aylangan Qt maydonini zaxira yo'l sezmaydi.

## [0.4.0] — 2026-11-13

Foydalanuvchi uchun qisqasi — [NEWS.md](NEWS.md) (ilovadagi «Yangiliklar» shu fayldan).

### Qo'shildi
- **Shaxsiy lug'at** ([#77](https://github.com/dtwinuz/bitg/issues/77)): `exceptions.txt` da `so'z=yozuv` qatori so'zni
  aynan shunday yozadi (`shamollash=şamollaş`), qo'shimchali shakli ham (`shamollashdan` → `şamollaşdan`), registr
  yozilgandek. Bitta harfni saqlash: `bog'cha=bog'ça`. Uch platformada bitta fayl (`bitg_core::user`). Oynada
  «Istisnolar» o'rniga «Lug'at»: har o'/g'/sh/ch — yoqib-o'chiriladigan chip, fayldan qo'shish va nusxalash.
- **Ilova ichidan xabar berish** ([#78](https://github.com/dtwinuz/bitg/issues/78)): xato, taklif yoki noto'g'ri
  o'girish, ekran parchasi yoki rasm, ixtiyoriy diagnostika. `POST bitg.uz/api/feedback` — bot ichidagi HTTP oqim
  (`bot/src/web.rs`): tekshiruv, IP/o'rnatish/umumiy chegara, adminlarga Telegram orqali, chipta raqami.
- **Yangilanish** ([#79](https://github.com/dtwinuz/bitg/issues/79)): `bitg.uz/update/stable.json`; ilova kuniga bir marta
  tekshiradi, MSI faqat GitHub Releases'dan, hajm va SHA-256 mos kelsa `msiexec /passive`. Tarmoq — WinHTTP.
- **«Yangiliklar» sahifasi** ([#80](https://github.com/dtwinuz/bitg/issues/80)): `NEWS.md` dan versiyalar lentasi,
  yangilangandan keyin bir marta ochiladi (`whats_new`, `last_seen`).
- Qoidalar: «Ehtiyotkor / Tavsiya / Maxsus» tayyor holatlari; apostrof tiklash lug'at so'zini ham tuzatishi yozildi.
- **Ubuntu yuqori paneli** ([#81](https://github.com/dtwinuz/bitg/pull/81), [#75](https://github.com/dtwinuz/bitg/issues/75)):
  `bitg-indicator` (Ayatana AppIndicator) — bitg ikonkasi va menyu: yoqish/o'chirish, avtomatik o'girish, kirillni
  o'girish (`~/.config/bitg/settings.ini` ga yoziladi, IME darhol oladi), o'chiq holat uchun alohida ikonka.
  Ilovalar menyusida «bitg» launcher, GNOME/Unity sessiyasida avtostart. `.deb` bog'liqligi: `python3-gi`,
  `gir1.2-gtk-3.0`, `gir1.2-ayatanaappindicator3-0.1`.
- **Xorijiy ismlar ro'yxati kengaydi** ([#71](https://github.com/dtwinuz/bitg/pull/71)): `foreign_names.txt` 1 394 dan
  3 419 nomga (AQSh aholi ro'yxati familiyalari va NameDatabases, o'zbek kirill korpusida uchramaydiganlari;
  `tools/foreign_names_extra.txt`). `Chesney`, `Sanchez` kabi nomlar o'girilmaydi.
- **Brendlar va texnik atamalar** ([#69](https://github.com/dtwinuz/bitg/pull/69)): `names.txt` ga 55 ta nom
  (`fintech`, `edtech`, `biotech`, `Semrush`, `Hashnode`, `Sketchfab`, `Genshin`, `Launchpad` …) — o'girilmaydi.

- **crates.io:** `bitg-core` kutubxonasi crates.io'da (`cargo add bitg-core`; 0.3.1 v0.3.1 tegidan qo'lda chiqarildi).
  Keyingi relizlarda `release.yml` dagi `crates-io` job uni Trusted Publishing (OIDC, `crates-io` environment) bilan
  chiqaradi: repoda crates.io tokeni saqlanmaydi.
- **Chocolatey paketi** (`packaging/chocolatey`, `tools/release/packaging.py` yaratadi): `choco install bitg`. MSI GitHub
  Release'dan SHA-256 bilan olinadi; `/NoAutostart`, `/NoKeyboard` parametrlari. `packaging` workflow paketni haqiqiy
  Windows'da o'rnatib, parametrni tekshirib, o'chiradi; nashr — qo'lda (`publish`, `CHOCO_API_KEY`).
- Sayt, yuklab olish: «Terminalda bitta buyruq bilan» bo'limi (winget, Chocolatey, Homebrew, apt, AUR; katalogda hali
  yo'q kanal nusxalash tugmasisiz «tez orada» deb ko'rinadi) va har buyruq hamda SHA-256 yonida «Nusxalash» tugmasi.
- CI `coverage` job'i: tarmoq (branch) qamrovi ≥ 90 % va satrlar ≥ 95 % (hozir 94.8 % va 97.2 %) (`cargo llvm-cov --branch`, nightly sanasi
  qotirilgan; fayllar jadvali job summary'da). Yadro, CLI, IME va sozlamalar uchun yangi testlar.
- **Takrorlanadigan MSI va `.pkg`:** `.deb` kabi, bir commit'dan istalgan papkada bayt-mayt bir xil o'rnatuvchi.
  MSI: `/Brepro`, yo'l prefikslari, fayl vaqtlari commit vaqtida, ProductCode/PackageCode versiya va fayllardan
  (UUIDv5). `.pkg`: yo'l prefikslari (Rust, Swift `#file`), fayl vaqtlari, xar TOC vaqtlari
  (`tools/xar_normalize.py`). `macos` va `e2e` workflow'lari ikki marta yig'ib solishtiradi.
- `CONTRIBUTING.md`: birinchi hissa uchun qadamma-qadam yo'riqnoma (fork, branch, `commit -s`, PR).
- Xavfsizlik tekshiruvi 2026-11-13 (`docs/ASSURANCE.md` 8-bo'lim): 11 topilma, kritik va yuqori yo'q.

### Tuzatildi
- Havola, kod, `@user` va brend gap kontekstida inglizcha deb ovoz bermaydi: «fetch() chaqiruvi», «Shohjahon
  McDonald's» endi o'giriladi ([#76](https://github.com/dtwinuz/bitg/issues/76)). Baholash o'zgarmadi.
- TSF: `take_retype()` sharti soddalashtirildi ([#37](https://github.com/dtwinuz/bitg/issues/37)).

- **`bitg file`: zip-bomba himoyasi** ([#27](https://github.com/dtwinuz/bitg/issues/27)). O'giriladigan har XML
  qism ochilganda 256 MiB dan oshsa, o'girish xato bilan to'xtaydi (xotira to'lib qolmaydi). O'girilmaydigan
  qismlar avvalgidek ochilmasdan ko'chiriladi.

### Xavfsizlik
- **SLSA Build L3:** reliz paketlarini reusable `build.yml` yig'adi va imzolaydi. Kod kompilyatsiya qiladigan
  job'larda imzo tokeni (`id-token`) yo'q, attestation'ni alohida `attest` job yozadi. `release.yml` relizni faqat
  har paket uchun `gh attestation verify --signer-workflow build.yml --source-ref <teg>` o'tgandan keyin ochadi.
  Qo'lda ishga tushirilsa (`workflow_dispatch`) reliz zanjiri relizsiz sinaladi. bitg.uz deploy'i yangi imzolovchini
  talab qiladi (v0.3.1 uchun eskisi).
- `SECURITY.md`: qo'llab-quvvatlash muddati aniq yozildi (faqat eng so'nggi minor versiya).
- OpenSSF Baseline: har PR'da DCO (`Signed-off-by`) tekshiruvi (`dco.yml`); `cargo deny` endi crates.io'dan
  tashqari manbani ham rad etadi va relizdan oldin (`release.yml`) qayta yuradi. `SECURITY.md` ga SCA/SAST tuzatish
  muddatlari, VEX (`VEX.openvex.json`) va sirlar siyosati; `GOVERNANCE.md` ga kirish huquqi berish tartibi va loyiha
  repolari ro'yxati; `CONTRIBUTING.md` ga bog'liqlik siyosati. `.github/security-insights.yml`, `CITATION.cff`,
  `.zenodo.json` qo'shildi.

- Reliz job'i: token `.git/config`da qolmaydi, imzo kaliti faqat kompilyatsiya qilmaydigan qadamda, teg nomi
  skriptga `env` orqali beriladi.
- `input.dll` faqat System32 dan yuklanadi; zaxira yo'lda so'z buferi 40 belgidan oshmaydi.
- C ABI (`bitg-core`) va TSF COM eksportlarida panik ushlanadi: ilova yopilib qolmaydi ([#44](https://github.com/dtwinuz/bitg/issues/44)).
- `bitg file`: vaqtinchalik fayl oldindan bilib bo'lmaydigan nom bilan, faqat yangi fayl sifatida ochiladi, fayl
  ruxsatlari saqlanadi; Linux/macOS'da `exceptions.txt` atomik va faqat egasi o'qiydigan (0600) yoziladi ([#43](https://github.com/dtwinuz/bitg/issues/43)).
- bitg.uz deploy: reliz fayllari GitHub Release'dan olinadi va `gh attestation verify` (release.yml, teg) dan o'tmasa deploy to'xtaydi; SECURITY.md: MSI imzosiz, `.pkg` ad-hoc ([#42](https://github.com/dtwinuz/bitg/issues/42)).
- Windows: standart istisnolar ro'yxatiga kirish/UAC oynalari va parol menejerlari (KeePass, KeePassXC, 1Password, Bitwarden, Enpass) qo'shildi ([#41](https://github.com/dtwinuz/bitg/issues/41), qisman).
- Windows: sozlamalar va log papkasi `SHGetKnownFolderPath` dan olinadi, bitg yuklangan ilovaning muhitidagi `%APPDATA%` dan emas ([#45](https://github.com/dtwinuz/bitg/issues/45)).
- IBus va Fcitx5: kursor oldidagi matn faqat kerak bo'lganda va oxirgi 128 belgi olinadi (macOS kabi) ([#46](https://github.com/dtwinuz/bitg/issues/46)).
- CI: `cargo deny check advisories` (RustSec), Python paketlari xesh bilan qotirilgan ([#47](https://github.com/dtwinuz/bitg/issues/47)).

## [0.3.1] — 2026-11-13

Asosiysi: Windows'da bitg o'z-o'zidan inglizcha klaviaturaga o'tib ketmaydi ([#13](https://github.com/dtwinuz/bitg/issues/13)),
parol, PIN va email maydonlariga tegmaydi ([#26](https://github.com/dtwinuz/bitg/issues/26)),
har reliz fayli imzolangan kelib chiqish (provenance) bilan tekshiriladi.

### Qo'shildi
- **Takrorlanadigan `.deb`:** bir commit'dan istalgan papkada bayt-mayt bir xil paket (`SOURCE_DATE_EPOCH`, yo'l
  prefikslari); `linux` workflow har PR'da ikki marta yig'ib solishtiradi.
- **Reliz fayllarini tekshirish:** har MSI, `.deb` va `.pkg` uchun SLSA build provenance va SBOM attestation'i (`gh attestation verify <fayl> -R dtwinuz/bitg`), relizga `bitg-<versiya>.spdx.json` qo'shiladi.
- OpenSSF Scorecard (haftalik, README belgisi), `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1).
- **Fuzzing:** `fuzz/` (cargo-fuzz, libFuzzer) — `convert` va `session` target'lari, boshlang'ich korpus `eval/` dan; `fuzz` workflow haftalik va yadro o'zgargan PR'da.
- **Loyiha hujjatlari:** `GOVERNANCE.md` (ikki maintainer, qarorlar, davomiylik), `ROADMAP.md`, `ARCHITECTURE.md`,
  `docs/ASSURANCE.md` (xavfsizlik talablari, tahdid modeli, ma'lum kamchiliklar); `SECURITY.md` ga javob muddatlari;
  `CONTRIBUTING.md` ga kod standarti, review va DCO. README'da OpenSSF Best Practices belgisi.
- CI: test qamrovi (`cargo llvm-cov`, satrlar ≥ 90 %, hisobot job summary'da).
- **REUSE 3.3:** har kod faylida SPDX litsenziya va copyright sarlavhasi, qolgan fayllar `REUSE.toml` da, litsenziya
  matnlari `LICENSES/` da (Inter — OFL-1.1, SCOWL so'zlari — `LicenseRef-SCOWL`, o'zbekcha chastotalar — CC-BY-4.0);
  CI `reuse lint` bilan tekshiradi.
- Reliz attestation bundle'lari (`bitg-<versiya>.intoto.jsonl`, `.sbom.sigstore.json`) relizga qo'shiladi.
- **Homebrew:** `brew install --cask dtwinuz/tap/bitg` ([dtwinuz/homebrew-tap](https://github.com/dtwinuz/homebrew-tap);
  CI cask'ni haqiqiy macOS'da o'rnatib, o'chirib tekshiradi, har dushanba qayta).
- **winget:** `dtwinuz.bitg` manifesti microsoft/winget-pkgs ga yuborildi. `packaging` workflow uni Windows runner'da
  o'rnatib, `bitg.exe` ni ishlatib, o'chirib tekshiradi. Manifest ProductCode va UpgradeCode bilan, shuning uchun
  `winget upgrade` MSI'dan o'rnatilgan nusxani ham taniydi.
- `tools/release/packaging.py`: ikkala havola ham GitHub Release'ga, ProductCode MSI'ning o'zidan o'qiladi.
- **@bitguzbot: `/fikr` va `/yuklash`.** `/fikr` (yoki saytdagi `t.me/bitguzbot?start=fikr`) dan keyingi xabar,
  skrinshot bilan ham, bitg jamoasiga boradi; jamoa reply qilsa javob foydalanuvchining shu chatiga qaytadi.
  `/yuklash` Windows, Mac (brew), Linux (apt) va telefon yo'llarini beradi. Botga soxta Telegram server bilan
  uchidan-uchiga sinov (`bot/test/e2e.py`) qo'shildi va CI'da yuradi.
- **Reliz e'loni:** yangi versiya chiqqanda @bitguz ga qisqa post, @bitgtech ga CHANGELOG'dagi to'liq ro'yxat
  (`tools/release/announce.py`, `announce` workflow, @bitgdevbot orqali).

- `tools/telegram/setup.py`: kanal va botlar profili kod sifatida (nom, tavsif, rasm, qadalgan post), idempotent;
  har akkauntga logotipning o'z rangli varianti. @bitguz posti bitg'ning o'zi bilan yangi alifboga o'giriladi.
- **@bitgapp** (mobil ilova kanali): "tez kunda" posti, telefonda hozir ishlaydigan yo'llar (@bitguzbot, Tilmoch),
  binafsha logotip; @bitguz tavsifidan havola.
- **@bitguzbot qayta ishga tushsa ham `/fikr` yo'qolmaydi:** kutish holati va admin suhbatlari `STATE_DIR/state.json`
  da saqlanadi. Bot har 30 soniyada tiriklik belgisini yozadi; `bitg-stats` u 5 daqiqadan eskirsa @bitgdevbot orqali
  ogohlantiradi (kuzatuv jadvalida ham ko'rinadi).
- **@bitguz rejali postlari:** `deploy/stats/posts/YYYY-MM-DD-nom.html` o'sha kuni 10:00 dan keyin bir marta chiqadi
  (`bitg-stats`, @bitgdevbot). Birinchi seriya — sayt sahifalaridagi manbali faktlardan 8 ta post (alifbo, qonun
  sanalari, hujjatlar, kompyuter va telefonda yozish, tutuq belgisi, maktab, inglizcha so'zlar).

### O'zgardi
- Saytdagi "Telegram'da yozing" havolalari kanal (@bitguz, u yerga yozib bo'lmaydi) o'rniga @bitguzbot `/fikr` ga
  olib boradi. @bitguz faqat yangiliklar uchun qoldi, texnik kanal @bitgtech "Biz haqimizda" va `llms.txt` da.
- Statistika xulosasi va uptime ogohlantirishlari ommaviy bot emas, ishchi @bitgdevbot orqali boradi
  (`set-stats-env.sh` tokenni so'raydi; bir nechta admin chat — vergul bilan).

### Tuzatildi
- **Windows maxfiy maydonlar ([#26](https://github.com/dtwinuz/bitg/issues/26)):** bitg maydon turini (`InputScope`) o'zi o'qiydi va parol, PIN, email maydonlarida, shuningdek dastur klaviatura kiritishini o'chirganda so'zlarni o'zgartirmaydi.
- Docker image'lari digest bilan, `rustup-init` versiya va SHA-256 bilan qotirildi; Dependabot Docker'ni ham kuzatadi. `osv-scanner.toml`: Linux'da hech qachon yig'ilmaydigan glib zanjiri uchun asoslangan istisno.
- `bot/Cargo.lock` bitg-core 0.3.0 ga yangilandi: eskisi bilan bot Docker'da (`--locked`) yig'ilmas edi.
- `SECURITY.md`: qo'llab-quvvatlanadigan versiya 0.3.x; `release.yml` umumiy ruxsati `contents: read` ga tushirildi.
- **Windows: bitg ishga tushishda xato bersa ham tanlangan klaviatura o'zgarmaydi** ([#13](https://github.com/dtwinuz/bitg/issues/13)).
  Avval `ActivateEx` ichidagi xato yoki panic TSF'ga qaytardi, shunda Windows o'z-o'zidan oldingi klaviaturaga
  o'tib ketardi. Endi xato `tsf.log` ga `activate failed hr=…` deb yoziladi va bitg tanlangan holda qoladi.
- Sayt: CodeQL ogohlantirishlari tuzatildi (`web/app.js` — `innerHTML` DOM atributidan olinmaydi; `tools/site/og.cjs` —
  teglar to'liq olinadi, `&amp;` ikki marta ochilmaydi).

## [0.3.0] — 2026-11-12

### Tuzatildi
- **Ikki ma'noli so'zlar jim o'girilmaydi** ([#5](https://github.com/dtwinuz/bitg/issues/5)). Apostrofsiz yozilgan
  so'z ikki haqiqiy o'zakdan yasalgan bo'lsa (`ochmaydi` / `o'chmaydi`, `otdim` / `o'tdim`) va chastota hal qila
  olmasa, yozilganicha qoladi: `eşikni oçmaydi`, `telefonimni otdim`.
- **Xorijiy imlodagi nomlar saqlanadi** ([#6](https://github.com/dtwinuz/bitg/issues/6)): `Michelle`, `Chicago`,
  `Charlie Chaplin`, `Richard va Michelle` — `Miçelle`, `Çicago` emas. O'zbek imlosidagi nomlar avvalgidek
  o'giriladi (`Riçard Gir`, `Puşkin`, `Şohruh`). Xorijiy nom gap tilini belgilamaydi: `Chicagoda yaşaydi`.

### Qo'shildi
- **macOS 11+ (Apple M va Intel) — sinov.** InputMethodKit kiritish usuli, bitta universal `bitg-0.3.0-macos.pkg`
  (Apple imzosiz). Terminallarda o'chiq; menyudan yoqish/o'chirish, dasturda o'chirish va istisnolar.
  CI: arm64 va Intel Mac'da sinov va o'rnatish; haqiqiy IMK orqali `macos/test/e2e.swift` (qo'lda, real Mac'da).
- Saytdagi konvertor ikki ma'noli so'zni sariq belgilaydi; bosilsa boshqa o'qilishiga almashadi.
  `bitg explain` ham ko'rsatadi, yadroda — `convert_words` / `Word::alt`.
- `foreign_names.txt` (SCOWL proper names, 1 394 nom) va `tools/build_foreign_names.py`.
- **Sayt tizimni aniqlaydi** (`web/dl.js`): Mac'dan kirganga Mac `.pkg`, Linux'dan kirganga `.deb`, telefondan
  kirganga Tilmoch klaviaturasi va "havolani kompyuterga yuborish" birinchi chiqadi. iPad (o'zini Mac deb ataydi)
  telefon sifatida, Windows ARM ogohlantirish bilan. JS'siz sahifa avvalgidek ishlaydi.
- **Yuklab olgandan keyingi sahifa** `/yuklab-olish/rahmat/`: fayl shu yerdan yuklanadi, tanlangan tizim uchun
  3 qadam, SmartScreen/Gatekeeper oynasi chiqsa nima qilish. **Fikr sahifasi** `/fikr/` va Windows tray
  menyusida "Xato haqida xabar berish" (versiya GitHub shakliga o'zi yoziladi).
- **apt ombori** `https://bitg.uz/apt` (imzolangan, `sudo apt upgrade` bilan yangilanadi): `tools/apt/apt_repo.py`,
  kalit `deploy/apt/bitg.asc`. Ubuntu 24.04 va Debian 12 konteynerlarida o'rnatib sinaldi.
- **Statistika** (`deploy/stats/stats.py`, `bitg-stats` konteyneri): Caddy jurnalidan (IP /24 ga qisqartirilgan,
  30 kun) kunlik tashrif, tizim bo'yicha yuklab olish, apt faol qurilmalar, manbalar va 404; GitHub Releases soni;
  har kuni 9:00 da Telegram xulosa, dushanba — HTML hisobot; bitg.uz, www va TLS sertifikat kuzatuvi.
  Bosh sahifada ochiq hisoblagich 500 dan oshganda ko'rinadi.
- winget manifesti va Homebrew cask (`tools/release/packaging.py` -> `packaging/`), hali yuborilmagan.

### Sifat
- `eval/uz_noapos.tsv`: 81.30% → 81.20% (2439 → 2436). Uchta gap to'g'rilandi (`otdim`, `oçmaydi`, `otlikka`),
  10 ta haqiqatan ikki ma'noli so'z (`otmoqchi`, `oqdan`) endi taxmin qilinmaydi. `uz` 98.87%, `en` 99.73% —
  o'zgarmadi; tezlik o'zgarmadi.

## [0.2.0] — 2026-11-12

### Qo'shildi
- **Linux (Ubuntu 22.04+, Debian 12+).** IBus kiritish usuli `bitg_0.2.0_amd64.deb` paketida (`bitg` CLI ham shu paketda).
  Dastur kursor oldidagi matnni bersa, so'z joyida almashtiriladi. Bermasa, so'z tagi chizilgan holda (preedit)
  yoziladi. Backspace bilan qaytarish va istisno o'rganish Windows'dagidek ishlaydi. Parol, PIN va email
  maydonlarida hamda terminallarda bitg o'chiq.
- **Fcitx5 qo'shimchasi** (`fcitx5-bitg_0.2.0_amd64.deb`) — sinov bosqichida.
- `bitg-ime` crate: platformadan mustaqil yozish mantiqi va C ABI.
- `~/.config/bitg/settings.ini` va `exceptions.txt`: Windows bilan bir xil format, o'zgarish ~1 soniyada qo'llanadi.
- CI: haqiqiy `ibus-daemon` bilan uchidan-uchiga sinov (8 holat), `lintian`, paketni o'rnatish va o'chirish.
- Release: MSI bilan birga Linux paketlari va `.sha256` fayllari.

### O'zgarmadi
- Windows IME, sozlamalar ilovasi va o'rnatuvchi — v0.1.0 bilan bir xil kod.

## [0.1.0] — 2026-11-12

Birinchi ommaviy beta (Windows 10/11, x64).

### Qo'shildi
- `bitg-core`: 2026-yilgi alifbo qoidalari, inglizcha himoya (lug'at + kontekst), kirill → yangi lotin, teskari
  o'girish, brendlar ro'yxati, yozish sessiyasi, C ABI va WebAssembly.
- `bitg` CLI: `convert`, `old`, `cyr`, `explain`, `eval`, `file` (.docx, .xlsx, .txt, .md), `diff`, `--dry-run`.
- Windows TSF IME: matn o'zgarishini kuzatib so'zni joyida almashtiradi; matnni bermaydigan Qt dasturlari
  (Telegram) uchun zaxira yo'l; Backspace bilan qaytarish; klaviatura tartiblari (Tilmoch, Turkcha Q, AltGr, maxsus).
- Sozlamalar ilovasi (tray, jonli namuna) va belgilangan matnni o'girish (`Ctrl+Shift+Y`).
- MSI o'rnatuvchi (WiX 5): barcha foydalanuvchilar uchun, jim o'rnatish, `AUTOSTART` / `ADDKEYBOARD` xossalari.
- O'lchov: o'zbekcha gaplar 98,87 %, inglizcha gaplar o'zgarmay qolishi 99,73 % (har biri 3 000 gap).

[Unreleased]: https://github.com/dtwinuz/bitg/compare/v0.7.3...HEAD
[0.7.3]: https://github.com/dtwinuz/bitg/compare/v0.7.2...v0.7.3
[0.7.2]: https://github.com/dtwinuz/bitg/compare/v0.7.1...v0.7.2
[0.7.1]: https://github.com/dtwinuz/bitg/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/dtwinuz/bitg/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/dtwinuz/bitg/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/dtwinuz/bitg/compare/v0.5.0...v0.5.2
[0.5.0]: https://github.com/dtwinuz/bitg/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/dtwinuz/bitg/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/dtwinuz/bitg/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/dtwinuz/bitg/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/dtwinuz/bitg/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/dtwinuz/bitg/releases/tag/v0.1.0
