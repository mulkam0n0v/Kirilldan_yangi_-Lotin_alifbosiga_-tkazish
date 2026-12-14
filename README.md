# PDF Kirill → Lotin

O‘zbekcha, matnli PDF hujjatlardagi kirill yozuvini lotinga o‘giruvchi Flask web-ilova.

## Lokal ishga tushirish (Windows CMD)

1. Python 3.10 yoki yangiroq versiyasini o‘rnating.
2. CMD orqali loyiha papkasiga kiring.
3. Kutubxonalarni o‘rnating:

```cmd
python -m pip install -r requirements.txt
```

4. Ilovani ishga tushiring:

```cmd
python app.py
```

5. Brauzerda `http://127.0.0.1:5000` manzilini oching.

## Internetga joylash

1. GitHub’da yangi repository yarating.
2. Ushbu papkadagi fayllarni repository’ga yuklang.
3. Render.com’da hisob oching va **New → Web Service** orqali GitHub repository’ni ulang.
4. Render Dockerfile’ni avtomatik aniqlaydi. Deploy qiling.
5. Deploy tugagach, Render bergan `https://...onrender.com` havolasini hammaga ulashishingiz mumkin.

`render.yaml` bepul rejani so‘raydi, lekin hosting provayderining bepul tariflari va cheklovlari o‘zgarishi mumkin.

## Cheklovlar

- Maksimal yuklash hajmi: 25 MB.
- Maksimal sahifalar: 300.
- Hozircha matn qatlamiga ega PDF’lar uchun. Skanerlangan PDF uchun OCR qo‘shish kerak.
- PDF maketi imkon qadar saqlanadi, ammo matn uzunligi va shrift farqi sababli ayrim sahifalarda joylashuv o‘zgarishi yoki matn sig‘masligi mumkin.
- Murakkab jadvallar, ustunlar, vertikal matn, maxsus shriftlar va himoyalangan PDF’lar alohida ishlov talab qilishi mumkin.
- Bu MVP; ommaviy ishga tushirishdan oldin xavfsizlik, tezlik, yuklama va maxfiylik sinovlarini o‘tkazing.


## Maxsus lotin yozuvi

Konvertor quyidagi maxsus o‘girishlardan foydalanadi:
- Ў / ў → Ö / ö
- Ғ / ғ → Ğ / ğ
- Ч / ч → Ç / ç
- Ш / ш → Ş / ş

Shuningdek, oddiy o‘zbek lotin harflari va boshqa kirill harflari transliteratsiya jadvali bo‘yicha o‘giriladi.
