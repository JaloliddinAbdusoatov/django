# 10-Hafta Uy Vazifasi: Django Static Files
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Static fayllar
* **Static fayllar nima ekanini va ular nima uchun kerakligini o'z so'zingiz bilan tushuntiring (2–3 gap):**  
  **Static fayllar (Static Files)** — bu sayt ishlashi davomida o'zgarmaydigan va ma'lumotlar bazasiga bog'liq bo'lmagan tayyor yordamchi fayllar (CSS stillar, JavaScript skriptlar, rasmlar, logotiplar, shriftlar va videolar)dir. Ular veb-sahifalarga chiroyli ko'rinish (dizayn) berish, interaktivlikni ta'minlash hamda multimedia kontentni brauzerda to'g'ri namoyish etish uchun kerak bo'ladi. Django shablonlarida ularni xavfsiz va to'g'ri manzil bilan ulash uchun `{% load static %}` hamda `{% static '...' %}` teglaridan foydalaniladi.

---

### 2-topshiriq — `STATICFILES_DIRS`
* **`STATICFILES_DIRS` sozlamasi nima uchun kerakligini tushuntiring (2–3 gap):**  
  **`STATICFILES_DIRS`** — bu `settings.py` faylida Django'ga standart ilova papkalaridan (`app/static/`) tashqarida joylashgan umumiy loyiha darajasidagi static fayllar papkalarini (masalan, `BASE_DIR / 'static'`) ko'rsatish uchun kerak bo'ladigan ro'yxatdir. Odatiy holatda Django static fayllarni faqat `INSTALLED_APPS` dagi ilovalar ichidan qidiradi, shuning uchun asosiy loyiha ildizida yaratilgan `static/` papkasini tanitish uchun `STATICFILES_DIRS` sozlanadi. Natijada ishlab chiqish (`runserver`) va yig'ish (`collectstatic`) jarayonlarida ushbu papkadagi CSS, rasm va video fayllar ham bemalol topiladi va brauzerga uzatiladi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Static papkani sozlash (`restaurant_app/settings.py`)
`restaurant_app/restaurant_app/settings.py` faylida `STATIC_URL` va `STATICFILES_DIRS` sozlandi hamda loyiha ildizida `restaurant_app/static/` papkasi yaratildi:

```python
# restaurant_app/settings.py
STATIC_URL = '/static/'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
```

Yaratilgan `static/` papka tuzilmasi:
```text
restaurant_app/
└── static/
    ├── css/
    │   └── style.css          # Loyiha uchun maxsus CSS bezak fayli
    ├── images/
    │   ├── profile.png        # Talabaning shaxsiy surati
    │   └── jdu_logo.svg       # Japan Digital University (JDU) rasmiy logotipi
    └── videos/
        └── intro.mp4          # Qisqa video fayl
```

---

### 4-topshiriq — Rasm va videoni ko'rsatish (`<img>` va `<video>`)
`static/` papkaga shaxsiy surat (`images/profile.png`), qisqa video (`videos/intro.mp4`) va JDU logotipi (`images/jdu_logo.svg`) joylashtirildi hamda `restaurant/templates/restaurant/menu_list.html` sahifasida `{% static %}` tegi yordamida chiqarildi:

```html
{% load static %}

<!-- JDU logotipi (Header va Muallif kartochkasida) -->
<img src="{% static 'images/jdu_logo.svg' %}" alt="Japan Digital University (JDU) logotipi" class="jdu-logo-img">

<!-- Shaxsiy surat -->
<img src="{% static 'images/profile.png' %}" alt="Talabaning shaxsiy surati" class="profile-avatar-img">

<!-- Qisqa video -->
<video class="showcase-video" controls preload="metadata" playsinline>
    <source src="{% static 'videos/intro.mp4' %}" type="video/mp4">
    Brauzeringiz HTML5 video tegini qo'llab-quvvatlamaydi.
</video>
```

---

### 5-topshiriq — CSS bilan bezash (`static/css/style.css`)
Barcha shablonlar (`menu_list.html`, `menu_detail.html`, `menu_form.html`, `login.html`, `register.html`) yuqorisiga `{% load static %}` qo'shilib, tashqi CSS fayl ulandi:

```html
{% load static %}
...
<link rel="stylesheet" href="{% static 'css/style.css' %}">
```

`static/css/style.css` faylida quyidagi bezaklar yozildi:
* Zamonaviy rang palitrasi (`:root` CSS o'zgaruvchilari), gradient sarlavha banneri (`.hero-banner`) va shaffof navigatsiya tugmalari (`.nav-glass-wrap`);
* JDU logotipi uchun oq bezakli kapsula (`.jdu-logo-pill`), shaxsiy surat uchun gradient ramka (`.profile-avatar-frame`) va video pleyer konteyneri (`.video-container`, `.showcase-video`);
* Menyu kartochkalari (`.card-menu:hover`), jadval (`.menu-table-card`), forma va login/registratsiya sahifalari stillari.

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. Ko'rsatish qadamlari:
1. **`settings.py` va `static/` papkasini ko'rsatish (3-topshiriq):**  
   `restaurant_app/settings.py` dagi `STATIC_URL = '/static/'` va `STATICFILES_DIRS = [BASE_DIR / 'static']` sozlamalarini hamda `static/` papka ichidagi `css/`, `images/`, `videos/` fayllarini ko'rsating.
2. **Brauzerda sahifalarni ochib ko'rsatish (4 va 5-topshiriq):**
   - [http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/) — login sahifasida ham `style.css` va JDU logotipi ulanganini ko'rsating va tizimga kiring.
   - [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/) — asosiy menyu sahifasi tepasida JDU logotipi, shaxsiy suratingiz (`<img>`), qisqa video pleyer (`<video controls>` — *Play* bosib ijro etib ko'rsating) va `static/css/style.css` orqali bezatilgan menyu kartochkalari ko'rinadi.
3. **HTML kodda `{% load static %}` va `{% static %}` ni ko'rsatish:**  
   `restaurant/templates/restaurant/menu_list.html` faylini ochib `{% load static %}`, `{% static 'css/style.css' %}`, `{% static 'images/profile.png' %}`, `{% static 'images/jdu_logo.svg' %}` va `{% static 'videos/intro.mp4' %}` qatorlarini ko'rsating.

---

## 🧪 Avtomatlashtirilgan testlar (37 ta test)

```powershell
python manage.py test restaurant
```
Barcha 37 ta test (4, 5, 6, 7, 8, 9 va 10-haftalar uchun) muvaffaqiyatli o'tadi (`OK`):
- `test_week10_static_settings_configured`
- `test_week10_static_files_exist_via_finders`
- `test_week10_menu_list_renders_static_assets`
- `test_week10_other_templates_load_static_css`

