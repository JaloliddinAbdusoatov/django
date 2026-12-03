# 9-Hafta Uy Vazifasi: Django Middleware
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Middleware nima
* **Middleware nima ekanini va so'rov/javob jarayonida qanday ishlashini o'z so'zingiz bilan tushuntiring (2–3 gap):**  
  **Middleware** — bu Django'da har bir HTTP so'rov (`request`) va javob (`response`) o'tadigan oraliq dasturiy qatlam (ilgak tizimi) bo'lib, so'rov view'ga yetib borishidan oldin va view javob qaytargandan keyin qo'shimcha ishlov berish imkonini beradi. Foydalanuvchidan so'rov kelganda, middleware'lar `settings.py` dagi `MIDDLEWARE` ro'yxati bo'yicha yuqoridan pastga qarab ketma-ket ishlaydi va so'rovni tekshiradi yoki boyitadi. View bajarilib javob qaytargach esa, ular teskari tartibda (pastdan yuqoriga) ishlab, `response` ni qayta ishlaydi va foydalanuvchiga yuboradi.

---

### 2-topshiriq — Built-in middleware
* **`AuthenticationMiddleware` yoki `CsrfViewMiddleware`'dan birini tanlab, uning vazifasini tushuntiring (2–3 gap):**  
  Men **`django.contrib.auth.middleware.AuthenticationMiddleware`** ni tanladim. Ushbu middleware `SessionMiddleware` tomonidan yuklangan sessiya ma'lumotlari asosida har bir kelgan HTTP so'rovga `request.user` atributini biriktirib beradi. Natijada view va shablonlarda foydalanuvchi tizimga kirgan-kirmaganligini (`request.user.is_authenticated`), uning ismini va ruxsatlarini qulay tarzda tekshirish mumkin bo'ladi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — `MIDDLEWARE` ro'yxatini o'rganish (`restaurant_app/settings.py`)
`restaurant_app/restaurant_app/settings.py` faylidagi `MIDDLEWARE` ro'yxatidagi har bir qatorning vazifasi o'rganildi va faylning o'ziga ham izohlar qo'shildi:

| № | Middleware qatori | Vazifasi |
|---|---|---|
| 1 | `django.middleware.security.SecurityMiddleware` | Xavfsizlikka oid HTTP sarlavhalarini (`X-Content-Type-Options`, `HSTS`, HTTPS yo'naltirish va b.) qo'shib, ilovani tarmoq hujumlaridan himoyalaydi. |
| 2 | `django.contrib.sessions.middleware.SessionMiddleware` | Foydalanuvchi sessiyalarini (`request.session`) boshqaradi: `sessionid` cookie orqali sessiyani o'qiydi va o'zgarishlarni saqlaydi. |
| 3 | `django.middleware.common.CommonMiddleware` | Umumiy HTTP qoidalarini ta'minlaydi: masalan, `APPEND_SLASH` yordamida URL oxiriga avtomatik `/` qo'shadi va `DISALLOWED_USER_AGENTS` ni tekshiradi. |
| 4 | `django.middleware.csrf.CsrfViewMiddleware` | `POST`, `PUT`, `DELETE` kabi so'rovlarda `csrfmiddlewaretoken` ni tekshirib, saytlararo so'rovlarni soxtalashtirish (CSRF) hujumlarining oldini oladi. |
| 5 | `django.contrib.auth.middleware.AuthenticationMiddleware` | Sessiya asosida har bir so'rovga `request.user` ob'ektini (tizimga kirgan foydalanuvchi yoki `AnonymousUser`) biriktiradi. |
| 6 | `django.contrib.messages.middleware.MessageMiddleware` | Bir martalik bildirishnomalarni (`messages.success`, `messages.error`) sessiya yoki cookie orqali keyingi sahifaga uzatishni ta'minlaydi. |
| 7 | `django.middleware.clickjacking.XFrameOptionsMiddleware` | Javobga `X-Frame-Options` sarlavhasini qo'shib, sahifalarning begona saytlar ichida `<iframe>` orqali ochilishini (Clickjacking hujumini) taqiqlaydi. |

---

### 4-topshiriq — Custom middleware yozish (`restaurant/middleware.py`)
Har bir so'rovning manzili (`request.path`) va bajarilish vaqtini `time.perf_counter()` yordamida aniq o'lchab konsolga chiqaruvchi `RequestTimingMiddleware` klassi yaratildi:

```python
# restaurant/middleware.py
import time


class RequestTimingMiddleware:
    """
    9-Hafta 4-topshiriq:
    Har bir HTTP so'rovning manzili (request.path) va
    bajarilish vaqtini konsolga chiqaruvchi custom middleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. So'rov view'ga yetib borishidan oldin boshlang'ich vaqtni olamiz
        start_time = time.perf_counter()

        # 2. So'rovni keyingi middleware yoki view'ga uzatamiz
        response = self.get_response(request)

        # 3. Javob qaytgandan keyin ketgan vaqtni hisoblaymiz
        duration = time.perf_counter() - start_time
        duration_ms = duration * 1000

        # 4. So'rov manzili va bajarilish vaqtini terminal (konsol)ga chiqaramiz
        print(
            f"[Middleware] {request.method} {request.path} | "
            f"Status: {response.status_code} | "
            f"Bajarilish vaqti: {duration:.4f} s ({duration_ms:.2f} ms)",
            flush=True,
        )

        return response
```

---

### 5-topshiriq — Middleware'ni ulash va terminalda tekshirish

1. **`restaurant_app/settings.py` faylidagi `MIDDLEWARE` ro'yxatiga qo'shildi:**
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',             
    'django.contrib.sessions.middleware.SessionMiddleware',        
    'django.middleware.common.CommonMiddleware',                  
    'django.middleware.csrf.CsrfViewMiddleware',                  
    'django.contrib.auth.middleware.AuthenticationMiddleware',    
    'django.contrib.messages.middleware.MessageMiddleware',        
    'django.middleware.clickjacking.XFrameOptionsMiddleware',      
    'restaurant.middleware.RequestTimingMiddleware', 
]
```

2. **Bir necha sahifalar ochilganda terminalda chiqqan real natija (`runserver`):**
```text
[Middleware] GET /accounts/login/ | Status: 200 | Bajarilish vaqti: 0.0016 s (1.60 ms)
[12/Nov/2026 11:17:07] "GET /accounts/login/ HTTP/1.1" 200 5176
[Middleware] GET /register/ | Status: 200 | Bajarilish vaqti: 0.0183 s (18.29 ms)
[12/Nov/2026 11:17:07] "GET /register/ HTTP/1.1" 200 6582
[Middleware] GET /menu/ | Status: 302 | Bajarilish vaqti: 0.0003 s (0.28 ms)
[12/Nov/2026 11:17:07] "GET /menu/ HTTP/1.1" 302 0
[Middleware] GET /accounts/login/ | Status: 200 | Bajarilish vaqti: 0.0009 s (0.86 ms)
[12/Nov/2026 11:17:07] "GET /accounts/login/?next=/menu/ HTTP/1.1" 200 5262
[Middleware] GET /menu/1/ | Status: 200 | Bajarilish vaqti: 0.0073 s (7.31 ms)
[12/Nov/2026 11:17:07] "GET /menu/1/ HTTP/1.1" 200 8192
[Middleware] GET /menu/2/ | Status: 200 | Bajarilish vaqti: 0.0018 s (1.84 ms)
[12/Nov/2026 11:17:07] "GET /menu/2/ HTTP/1.1" 200 8285
[Middleware] GET /menu/add/ | Status: 200 | Bajarilish vaqti: 0.0098 s (9.85 ms)
[12/Nov/2026 11:17:07] "GET /menu/add/ HTTP/1.1" 200 15917
```

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. Ko'rsatish qadamlari:
1. **`settings.py` ni ko'rsatish (3 va 5-topshiriq):** `restaurant_app/settings.py` dagi `MIDDLEWARE` ro'yxatini ochib, har bir standart middleware vazifasini va oxiriga qo'shilgan `'restaurant.middleware.RequestTimingMiddleware'` qatorini ko'rsating.
2. **`middleware.py` ni ko'rsatish (4-topshiriq):** `restaurant/middleware.py` da `RequestTimingMiddleware` klassi qanday yozilganini ko'rsating.
3. **Brauzerda sahifalarni ochib, terminalni kuzatish (5-topshiriq):**
   - [http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/) (tizimga kiring)
   - [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/)
   - [http://127.0.0.1:8000/menu/1/](http://127.0.0.1:8000/menu/1/)
   - [http://127.0.0.1:8000/cbv/](http://127.0.0.1:8000/cbv/)
   - [http://127.0.0.1:8000/menu/add/](http://127.0.0.1:8000/menu/add/)
   Har bir sahifa ochilganda terminalda `[Middleware] GET <path> | Status: ... | Bajarilish vaqti: ... s (... ms)` ko'rinishida yozuv chiqadi.

---

## 🧪 Avtomatlashtirilgan testlar (33 ta test)

```powershell 
python manage.py test restaurant
```
Barcha 33 ta test (4, 5, 6, 7, 8 va 9-haftalar uchun) muvaffaqiyatli o'tadi (`OK`).

