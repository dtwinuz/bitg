# bitg yangiliklari

Foydalanuvchi uchun qisqa: har versiyada nima o'zgardi. Texnik tafsilot — [CHANGELOG.md](CHANGELOG.md).
Bu fayldan ilovadagi «Yangiliklar» sahifasi va yangilanish oynasidagi qaydlar yig'iladi.

## 0.7.3 — 2026-12-29

### Yangi
- **Mac paketi yana bor.** Oxirgisi 0.5.0 edi. Kirilldan o'girish imlosining 0.6 va 0.7 dagi tuzatishlari endi Mac'da ham ishlaydi.

### Yaxshilandi
- **bitg.uz soddalashdi.** Matn kam, ikonka va rasm ko'p, yuklab olishda tizimingizni tanlaysiz.

## 0.7.2 — 2026-12-29

### Yangi
- **Kirill matn ikki tugma bilan.** Windows'da matnni belgilang: Ctrl+Shift+Y yangi lotinga, Ctrl+Shift+O eski lotinga o'tkazadi.
- **«Belgilab o'girish» sahifasi.** Ikkala tugma rasm bilan ko'rsatilgan. O'zingizga qulay tugmani tanlab, shu yerda sinaysiz.

### Yaxshilandi
- **Sozlamalar oynasi tushunarli.** Matn kam, har qatorda ikonka va namuna bor. Batafsil izoh ⓘ tugmasida.
- **Parol va PIN maydonlari.** Windows'da maydon turi Enter bosilganda ham tekshiriladi, bunday maydonda harflar yig'ilmaydi.
- **Masofaviy ish stoli va virtual mashinalar.** Bu oynalarda bitg endi standart holatda o'chiq, kerak bo'lsa sozlamalarda yoqasiz.

### Tuzatildi
- **Birdaniga eng oxirgi versiyaga.** Ilova oraliq versiyalarni birma-bir o'rnatmaydi. Istasangiz, versiyani o'zingiz tanlaysiz.
- **Belgilangan kirill matn doim o'giriladi.** Yozayotganda kirillni o'girish o'chirilgan bo'lsa ham tugma ishlaydi.
- **Linux, Fcitx5: so'zlar yana o'giriladi.** 0.2.0 dan beri yozayotganda o'girish ishlamay qolgan edi.

## 0.7.0 — 2026-12-25

### Yangi
- **Kirill matn bir qadamda yangi alifboga.** Kirillcha matnni belgilab Ctrl+Shift+Y bosing: avval boshqa saytda lotinga o'girish shart emas.
- **Kirilldan eski lotinga ham.** Qoidalar → «Eski lotinga o'girish tugmasi» ni yoqing (masalan, Ctrl+Shift+O) yoki «Matnni o'girish» sahifasida «Eski lotinga» ni tanlang.

### Tuzatildi
- **Kirilldan o'girish imlosi aniqroq.** объект → obyekt, мўъжиза → möjiza, сентябрь → sentabr, бюджет → budjet, павильон → pavilyon.
- **PDF'dan olingan kirill matn.** й, ў, ё harflari buzilmay o'giriladi.

## 0.6.0 — 2026-12-24

### Yangi
- **Eski matnni belgilab, probel yoki Enter bosing.** Windows'da matn o'chmaydi, o'rnida yangi alifboga o'tadi. Hech narsani yoqish kerak emas, sozlamalarda o'chirsa bo'ladi.
- **Telegram va boshqa dasturlarda — Ctrl+Shift+Y.** Matnni belgilab shu tugmani bosing: hamma dasturda ishlaydi (terminaldan tashqari), nusxa olingan narsangiz joyida qoladi.

### Tuzatildi
- **Birinchi so'z endi tashlab ketilmaydi.** Telegram kabi dasturlarda xabar yuborilgandan yoki matn o'chirilgandan keyingi birinchi so'z o'girilmay qolardi.
- **So'zni tuzatsangiz ham o'giriladi.** Strelka, Home, End, Delete yoki Backspace bilan tuzatib, keyin probel yoki Enter bosing.

## 0.5.2 — 2026-12-24

### Tuzatildi
- **Enter bosilganda ham o'giriladi.** Windows'da oxirgi so'zdan keyin probel shart emas: Telegram'da Enter bossangiz, xabar o'girilib ketadi. Hech narsani yoqish kerak emas.
- **Backspace faqat shu safar qaytaradi.** Qaytarilgan so'z keyingi safar yana odatdagidek o'giriladi.

## 0.5.0 — 2026-11-17

### Yangi
- **Yangi klaviatura tartibi (taklif).** Senatda ko'rsatilgan maket asosida: `[` → Ö, `]` → Ğ, `;` → Ş, `'` → Ç, `\` → ʼ. Rasmiy standart hali chiqmagan, shuning uchun sozlamalarda «Taklif (rasmiy emas)» deb turibdi.
- **Arch Linux ombori.** Arch, Manjaro va EndeavourOS uchun bitg.uz/arch: bir marta ulanadi, keyin `pacman -Syu` bilan yangilanadi.
- **Yangilanishni o'rnatishda tanlash.** O'rnatuvchida «Yangilanishlarni avtomatik tekshirish» belgisi bor; tashkilot administratori uni o'chirib qo'yishi mumkin.
- **Ubuntu paneli: lug'at muharriri.** Yuqori paneldagi bitg menyusidan istisnolar va lug'atni tahrirlaysiz.

### Tuzatildi
- **Yolg'iz xorijiy ism.** «Jordan keldi.» endi «Jördan» bo'lmaydi, «Michael Jordan» ham o'zgarmaydi.
- **Katta harfli so'zlar.** OʻZBEKISTON, GʻALABA kabi ʻ bilan yozilgan katta harfli so'zlar endi o'giriladi.
- **Brendlar.** Marshall, Shokz, Chigo, Shein, Bershka, Shiseido, Chirey, Changhe, Tchibo yozilganidek qoladi.
- **Parol maydonlari.** Matn bermaydigan dasturlarda maydon parolga aylansa, bitg so'zni o'girmaydi va yig'ilgan harflarni darhol unutadi.

## 0.4.0 — 2026-11-13

### Yangi
- **Shaxsiy lug'at.** bitg bilmagan so'zni o'zingiz o'rgating: «shamollash» → «şamollaş». Qo'shimchali shakli ham shunday yoziladi (shamollashdan → şamollaşdan), katta-kichik harf yozganingizdek qoladi.
- **Bitta harfni saqlash.** So'zning har bir harfini bosib, qaysi biri o'girilmasin — tanlaysiz: bog'cha → bog'ça (g' qoladi, ch o'giriladi).
- **Ilova ichidan xabar berish.** Xato, taklif yoki noto'g'ri o'girilgan so'z haqida bir tugma bilan yozing; ekran rasmini ham qo'shish mumkin. Brauzer ochilmaydi.
- **Avtomatik yangilanish.** bitg yangi versiya chiqqanini o'zi aytadi va bir tugma bilan yangilanadi. Fayl GitHub'dan olinadi va SHA-256 bilan tekshiriladi.
- **Yangiliklar sahifasi.** Yangilangandan keyin nima o'zgargani bir marta ko'rsatiladi. Sozlamalarda o'chirsa bo'ladi.
- **Lug'atni ko'chirish.** «Nusxalash» bilan ro'yxatni oling, boshqa kompyuterda «Fayldan qo'shish» bilan yuklang.
- **Aqlli tuzatishlar uchun tayyor holat.** «Ehtiyotkor» — faqat yozganingiz o'giriladi, so'zlar tuzatilmaydi; «Tavsiya» — apostrofsiz so'zni ham o'zi tuzatadi.
- **Ubuntu: yuqori paneldagi bitg belgisi.** Ekranning yuqori panelida bitg ikonkasi va menyusi paydo bo'ladi: yoqish/o'chirish, avtomatik o'girish va kirillni o'girishni shu yerdan almashtirasiz, dasturlarni qayta ochish shart emas. bitg ilovalar menyusida ham bor va tizimga kirganda o'zi ishga tushadi.

### Yaxshilandi
- **Aqlli tuzatishni boshqarish.** «Tushib qolgan apostrofni tiklash» lug'at bo'yicha xato yozilgan so'zni ham tuzatadi (Qirgiziston → Qirğiziston). Endi tavsifda aniq yozilgan: yozganingiz aynan qolsin desangiz — o'chiring yoki so'zni lug'atga qo'shing.

### Tuzatildi
- **Ko'proq xorijiy ism.** 2 000 dan ortiq yangi xorijiy ism va familiya (Chesney kabi) yozilganidek qoladi, bitg ularni o'zbekcha deb o'girmaydi.
- **Brend va texnik atamalar.** fintech, edtech, Semrush, Genshin kabi 55 ta so'z endi buzilmaydi.
- **Kod yoki brend yonidagi so'z.** «fetch() chaqiruvi», «Shohjahon McDonald's» kabi qisqa gapda o'zbekcha so'z inglizcha deb qolib ketardi — endi o'giriladi.

## 0.3.1 — 2026-11-13

### Tuzatildi
- **Parol maydonlari.** WPF va boshqa dasturlardagi parol va maxfiy maydonlarda bitg o'zi o'chadi.
- **Ishonchli o'rnatuvchi.** Reliz fayllari imzolangan kelib chiqish ma'lumoti bilan chiqadi.

## 0.3.0 — 2026-11-12

### Yangi
- **macOS (beta).** Mac uchun klaviatura.
- **Ikki ma'noli so'zlar.** «ochmaydi», «otdim» kabi so'zlar taxmin bilan o'zgartirilmaydi, «tekshiring» deb belgilanadi.

### Tuzatildi
- **Xorijiy ismlar.** Michelle, Chicago kabi nomlar o'girilmaydi.

## 0.2.0 — 2026-11-12

### Yangi
- **Linux.** IBus va Fcitx5 uchun klaviatura (.deb).

## 0.1.0 — 2026-11-12

### Yangi
- **Birinchi reliz.** Windows klaviaturasi: probel bosilganda so'z yangi alifboga o'tadi, inglizchaga tegmaydi.
