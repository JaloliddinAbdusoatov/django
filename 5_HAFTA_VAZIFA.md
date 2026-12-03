# 5-Hafta Uy Vazifasi: Django URLs va Routing
**Variant:** 3 - Restoran (restaurant)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Path converter
* **Path converter nima va u nima uchun kerak?**  
  **Path converter** — bu Django URL pattern'larida kiritilgan dinamik qismni (masalan, ID yoki slug) tutib oluvchi va uni avtomatik tarzda belgilangan ma'lumot turiga (masalan: `int`, `str`, `slug`, `uuid`, `path`) o'tkazib beruvchi mexanizmdir.  
  U URL orqali kelayotgan qiymatni tekshirish (faqat to'g'ri turdagi ma'lumot qabul qilinishini ta'minlash) hamda View funksiyasiga string o'rniga kerakli Python tipi (masalan, butun son `int`) sifatida yetkazib berish uchun kerak.

---

### 2-topshiriq — Dinamik URL
* **Dinamik URL nima va uni oddiy URL'dan farqi nima?**  
  **Oddiy (statik) URL** har doim bitta o'zgarmas sahifaga olib boradi (masalan: `/menu/` yoki `/about/`).  
  **Dinamik URL** esa manzil tarkibida o'zgaruvchi parametrni saqlaydi (masalan: `/menu/<int:id>/`) va bitta URL pattern orqali ma'lumotlar bazasidagi har bir aniq obyekt uchun alohida sahifani ochishga xizmat qiladi.  
  **Misol:** Oddiy URL barcha taomlar ro'yxatini (`/menu/`) ko'rsatsa, dinamik URL orqali har bir taomning alohida sahifasi ochiladi: `/menu/1/` (Osh), `/menu/2/` (Shashlik), `/menu/3/` (Somsa).

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Ro'yxat sahifasi uchun URL
`restaurant/urls.py` faylida menyu taomlari ro'yxati uchun oddiy URL pattern yaratildi:
```python
# restaurant/urls.py
path('menu/', menu_item_list_fbv, name='menu_list'),
```
Foydalanuvchi `http://127.0.0.1:8000/menu/` manziliga kirganda 4-haftada yozilgan barcha taomlar ro'yxati sahifasi ochiladi.

---

### 4-topshiriq — Dinamik URL yaratish
Bitta ob'ektni (`MenuItem`) ko'rsatuvchi view yozildi va `<int:id>` path converter ishlatilgan dinamik URL ulandi:

**1. View funksiyasi (`restaurant/views.py`):**
```python
from django.shortcuts import render, get_object_or_404
from restaurant.models import MenuItem

def menu_item_detail(request, id):

    item = get_object_or_404(MenuItem, id=id)
    context = {
        'item': item,
        'view_type': 'Function-Based View (FBV - Detail)',
    }
    return render(request, 'restaurant/menu_detail.html', context)
```

**2. Dinamik URL pattern (`restaurant/urls.py`):**
```python
path('menu/<int:id>/', menu_item_detail, name='menu_detail'),
```

**3. Shablon (`restaurant/templates/restaurant/menu_detail.html`):**
Bitta taomning barcha ma'lumotlari (`id`, `name`, `category`, `price`), joriy dinamik URL manzili (`request.path`) va menyuga qaytish tugmasi chiroyli Bootstrap kartochkasi shaklida chiqarildi.

---

### 5-topshiriq — `{% url %}` tegidan foydalanish
`restaurant/templates/restaurant/menu_list.html` ro'yxat sahifasida har bir taom uchun `{% url %}` tegi orqali detail sahifasiga dinamik havola qo'shildi:

**Kartochkalarda:**
```html
<a href="{% url 'restaurant:menu_detail' item.id %}" class="btn btn-outline-primary btn-sm">
    Batafsil ko'rish (/menu/{{ item.id }}/)
</a>
```

**Jadvalda:**
```html
<a href="{% url 'restaurant:menu_detail' item.id %}" class="btn btn-sm btn-primary rounded-pill">
    Ochish (/menu/{{ item.id }}/)
</a>
```

**Detail sahifasidan orqaga qaytishda:**
```html
<a href="{% url 'restaurant:menu_list' %}" class="btn btn-primary">
    Menyuga qaytish
</a>
```

---

## 🚀 Serverni ishga tushirish va o'qituvchiga ko'rsatish

### 1. Serverni yoqish:
Terminalda (PowerShell):
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. O'qituvchiga darsda ko'rsatish ketma-ketligi:
1. Brauzerda [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/) sahifasini oching (**3-topshiriq** isboti).
2. Ro'yxatdagi istalgan taomning (masalan: *Palov*, *Somsa* yoki *Shashlik*) **"Batafsil ko'rish"** tugmasini bosing (**5-topshiriq** isboti).
3. Brauzer manzillar qatoriga e'tibor bering: URL [http://127.0.0.1:8000/menu/1/](http://127.0.0.1:8000/menu/1/) shakliga o'zgaradi va shu taomning ma'lumotlari to'liq ko'rinadi (**4-topshiriq** isboti).
4. Sahifadagi **"Menyuga qaytish"** tugmasini bosib yana umumiy ro'yxatga qaytishingiz mumkin.
5. Xohlasangiz manzilga boshqa raqam yozib ko'rsating: masalan `http://127.0.0.1:8000/menu/2/` yoki `http://127.0.0.1:8000/menu/3/`.

### 3. Avtomatlashtirilgan testlarni tekshirish:
Barcha 7 ta test muvaffaqiyatli o'tishini ko'rsatish uchun:
```powershell
python manage.py test restaurant
```
Natija: `Ran 7 tests in 0.023s ... OK` chiqadi.

