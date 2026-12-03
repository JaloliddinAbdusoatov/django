# 13-Hafta Uy Vazifasi: Django'da testlash (pytest & pytest-django)
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`, `image`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Nima uchun test yozamiz
* **Test yozishning kamida 2 ta afzalligini tushuntiring (2–3 gapda):**  
  1. **Xatoliklarni erta aniqlash va regressiyaning oldini olish:** Yangi kod qo'shilganda yoki mavjud kodni o'zgartirganda (refactoring), dasturning eski ishlayotgan qismlari buzilmaganligini avtomatik kafolatlaydi.  
  2. **Vaqtni tejash va dastur sifatiga ishonch:** Har safar loyihani brauzerda qayta-qayta qo'lda bosib tekshirib chiqish o'rniga, soniyalar ichida yuzlab holatlarni avtomatik tekshirib, kodning barqaror va ishonchli ishlashini ta'minlaydi.

---

### 2-topshiriq — pytest asoslari
* **`@pytest.mark.django_db` va `assert` nima uchun kerakligini tushuntiring (2–3 gapda):**  
  * **`@pytest.mark.django_db`** — pytest-django kutubxonasining maxsus dekoratori bo'lib, test funksiyasiga Django ma'lumotlar bazasiga murojaat qilish (yozish, o'qish, o'chirish) huquqini beradi. U asosiy ishchi bazaga tegmagan holda, testlar uchun alohida vaqtinchalik xavfsiz test bazasini yaratadi.  
  * **`assert`** — Python dasturlash tilining shartlarni tekshirish uchun o'rnatilgan kalit so'zi bo'lib, berilgan ifodaning to'g'riligini (`True`) tasdiqlaydi. Agar ifoda yolg'on (`False`) bo'lsa, test `FAILED` (muvaffaqiyatsiz) holatga tushadi va pytest qaysi qiymat kutilganidan farq qilganini aniq ko'rsatib beradi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — pytest sozlash

1. **`pytest` va `pytest-django` paketlari o'rnatildi:**
   ```powershell
   python -m pip install pytest pytest-django
   ```

2. **Loyiha tagida `pytest.ini` fayli yaratildi:**  
   `restaurant_app/pytest.ini` (hamda loyiha asosiy papkasida `pytest.ini`) quyidagi konfiguratsiya bilan yaratildi:
   ```ini
   [pytest]
   DJANGO_SETTINGS_MODULE = restaurant_app.settings
   python_files = tests.py test_*.py *_test.py
   ```
   * `DJANGO_SETTINGS_MODULE`: Django sozlamalar fayliga (`restaurant_app/settings.py`) yo'l ko'rsatadi.  
   * `python_files`: pytest qaysi fayllardagi testlarni qidirishi va ishga tushirishi kerakligini belgilaydi.

---

### 4-topshiriq — Model uchun test yozish (`test_models.py`)

`restaurant_app/restaurant/test_models.py` faylida asosiy modelimiz bo'lgan `MenuItem` uchun testlar yozildi.  
Unda `@pytest.mark.django_db` dekoratoridan foydalanib ob'ekt yaratildi va `assert` bilan uning maydonlari tekshirildi:

```python
import pytest
from decimal import Decimal
from restaurant.models import Category, MenuItem


@pytest.mark.django_db
def test_menu_item_creation():
    """
    13-Hafta 4-topshiriq:
    Asosiy modelimiz (MenuItem) uchun model testi.
    @pytest.mark.django_db orqali test ma'lumotlar bazasida bitta obyekt yaratiladi
    va assert yordamida uning maydoni tekshiriladi.
    """
    # 1. Bog'liq Category obyektini yaratish
    category = Category.objects.create(
        name="Milliy taomlar",
        description="O'zbek xalqining tansiq taomlari"
    )

    # 2. Asosiy MenuItem obyektini yaratish
    item = MenuItem.objects.create(
        name="Osh (Palov)",
        price=Decimal("45000.00"),
        category=category
    )

    # 3. assert bilan uning maydonlarini tekshirish
    assert item.name == "Osh (Palov)"
    assert item.price == Decimal("45000.00")
    assert item.category.name == "Milliy taomlar"
    assert item.id is not None


@pytest.mark.django_db
def test_menu_item_str_representation():
    """
    MenuItem modelining __str__ metodi to'g'ri matn qaytarishini tekshirish.
    """
    category = Category.objects.create(name="Ichimliklar")
    item = MenuItem.objects.create(
        name="Ko'k choy",
        price=Decimal("5000.00"),
        category=category
    )

    assert str(item) == "Ko'k choy (Ichimliklar) - 5000.00 so'm"
```

---

### 5-topshiriq — View uchun test va ishga tushirish (`test_views.py`)

`restaurant_app/restaurant/test_views.py` faylida ro'yxat ko'rsatuvchi view uchun pytest-django'ning `client` fixture'i yordamida test yozildi:

```python
import pytest
from decimal import Decimal
from django.urls import reverse
from django.contrib.auth.models import User
from restaurant.models import Category, MenuItem


@pytest.mark.django_db
def test_menu_item_list_view_status_code(client):
    """
    13-Hafta 5-topshiriq:
    Ro'yxat ko'rsatuvchi view (menu_list) uchun client fixture yordamida test:
    status_code'ning 200 ekanini assert bilan tekshirish.
    """
    # 8-haftadagi @login_required tufayli test foydalanuvchisini login qilamiz
    user = User.objects.create_user(
        username='teststudent',
        password='testpassword123'
    )
    client.force_login(user)

    # Test uchun kategoriya va taom obyektini yaratamiz
    category = Category.objects.create(
        name="Milliy taomlar",
        description="O'zbek milliy taomlari"
    )
    MenuItem.objects.create(
        name="Osh (Palov)",
        price=Decimal("45000.00"),
        category=category
    )

    # Ro'yxat sahifasiga (menu/) GET so'rov yuboramiz
    url = reverse('restaurant:menu_list')
    response = client.get(url)

    # 5-topshiriq talabi: status_code'ning 200 ekanini assert bilan tekshirish
    assert response.status_code == 200

    # Qo'shimcha tekshiruv: javob tarkibida taom nomi borligini tekshirish
    assert "Osh (Palov)" in response.content.decode("utf-8")


@pytest.mark.django_db
def test_menu_item_cbv_list_view_status_code(client):
    """
    Class-Based View ro'yxat sahifasi (menu_cbv) uchun ham client fixture orqali
    status_code'ning 200 ekanini tekshirish.
    """
    user = User.objects.create_user(
        username='teststudent_cbv',
        password='testpassword123'
    )
    client.force_login(user)

    url = reverse('restaurant:menu_cbv')
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.django_db
def test_menu_item_api_list_view_status_code(client):
    """
    12-haftada yaratilgan REST API ro'yxat endpointi (/api/restaurant/) uchun
    status_code'ning 200 ekanini client fixture orqali tekshirish.
    """
    url = reverse('restaurant-list')
    response = client.get(url)

    assert response.status_code == 200
```

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

O'qituvchi **Erkaboy Qadamboyev** oldiga borganda quyidagi amallarni bajaring:

### 1. Terminalda virtual muhitni faollashtiring va loyihaga kiring:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
```

### 2. Faqat yangi yozilgan pytest testlarini ishga tushirish (4 va 5-topshiriq):
```powershell
pytest restaurant/test_models.py restaurant/test_views.py
```
**Terminaldagi natija:**
```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
django: version: 6.1.2, settings: restaurant_app.settings (from ini)
rootdir: C:\Users\user\Desktop\django\restaurant_app
configfile: pytest.ini
plugins: django-4.14.0
collected 5 items

restaurant\test_models.py ..                                             [ 40%]
restaurant\test_views.py ...                                             [100%]

============================== 5 passed in 0.76s ==============================
```

### 3. Umumiy barcha testlarni (54 ta test) ishga tushirish:
```powershell
pytest
```
**Terminaldagi natija:**
```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
django: version: 6.1.2, settings: restaurant_app.settings (from ini)
rootdir: C:\Users\user\Desktop\django\restaurant_app
configfile: pytest.ini
plugins: django-4.14.0
collected 54 items

restaurant\test_models.py ..                                             [  3%]
restaurant\test_views.py ...                                             [  9%]
restaurant\tests.py .................................................    [100%]

============================= 54 passed in 17.37s =============================
```

### 4. O'qituvchiga ko'rsatiladigan asosiy fayllar:
1. **`restaurant_app/pytest.ini`** — `DJANGO_SETTINGS_MODULE` va `python_files` sozlanganini ko'rsatish;
2. **`restaurant/test_models.py`** — `@pytest.mark.django_db`, `MenuItem` ob'ekti yaratilgani va `assert` bilan maydon tekshirilgani;
3. **`restaurant/test_views.py`** — `client` fixture ishlatilgani va `assert response.status_code == 200` tekshirilgani.
