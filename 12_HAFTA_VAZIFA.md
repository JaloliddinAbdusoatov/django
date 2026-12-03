# 12-Hafta Uy Vazifasi: Django REST Framework (DRF)
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`, `image`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — API nima
* **API nima ekanini va u nima uchun kerakligini o'z so'zingiz bilan tushuntiring (2–3 gap):**  
  **API** (*Application Programming Interface* — dasturiy ilovalararo interfeys) — bu turli xil dasturlar, tizimlar yoki texnologiyalarning bir-biri bilan standart qoidalar asosida xavfsiz va qulay ma'lumot almashishini ta'minlovchi ko'prikdir.  
  U bitta tizimdagi (masalan, bizning Django backendimizdagi restoran menyusi ma'lumotlarini) boshqa platformalar — mobil ilovalar (Flutter/React Native), alohida frontend saytlar (React, Vue) yoki tashqi xizmatlar uchun tushunarli formatda (odatda JSON) taqdim etish va ulardan so'rovlarni qabul qilish uchun kerak.

---

### 2-topshiriq — Serializer
* **Serializer nima vazifani bajarishini tushuntiring (2–3 gap):**  
  Django REST Framework'da **Serializer** ikki tomonlama ma'lumotlarni o'giruvchi (konvertor) va tekshiruvchi (validator) vazifasini bajaradi: u murakkab Django Model ob'ektlari va QuerySet'larni tarmoq orqali uzatishga qulay bo'lgan Python ma'lumotlar tuzilmalariga va undan **JSON** formatiga o'tkazadi (*serializatsiya*).  
  Shuningdek, u teskari jarayonni ham bajaradi — tashqaridan (mijozdan) kelgan JSON ma'lumotlarini qabul qilib, ularning to'g'riligini va xavfsizligini tekshiradi (*validatsiya*), so'ngra ularni ma'lumotlar bazasiga saqlanadigan Django model ob'ektlariga aylantiradi (*deserializatsiya*).

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — DRF o'rnatish
1. **`djangorestframework` kutubxonasi o'rnatildi:**
   ```powershell
   python -m pip install djangorestframework
   ```
2. **`restaurant_app/settings.py` faylidagi `INSTALLED_APPS` ro'yxatiga `'rest_framework'` qo'shildi:**
   ```python
   INSTALLED_APPS = [
       'django.contrib.admin',
       'django.contrib.auth',
       'django.contrib.contenttypes',
       'django.contrib.sessions',
       'django.contrib.messages',
       'django.contrib.staticfiles',
       # 12-Hafta 3-topshiriq: Django REST Framework kutubxonasi
       'rest_framework',
       'restaurant',
   ]
   ```

---

### 4-topshiriq — Serializer va ViewSet yaratish

1. **`restaurant/serializers.py` faylida `MenuItemSerializer` yaratildi:**  
   Asosiy modelimiz `MenuItem` uchun `ModelSerializer` dan meros olgan serializer yozildi:
   ```python
   from rest_framework import serializers
   from .models import MenuItem, Category


   class CategorySerializer(serializers.ModelSerializer):
       """Kategoriya modeli uchun yordamchi serializer"""
       class Meta:
           model = Category
           fields = ['id', 'name', 'description']


   class MenuItemSerializer(serializers.ModelSerializer):
       """
       12-Hafta 4-topshiriq:
       Asosiy modelimiz (MenuItem) uchun ModelSerializer.
       Maydonlar: name, price, category (va id, category_name, image).
       """
       category_name = serializers.CharField(source='category.name', read_only=True)

       class Meta:
           model = MenuItem
           fields = ['id', 'name', 'price', 'category', 'category_name', 'image']
   ```

2. **`restaurant/views.py` faylida `MenuItemViewSet` yaratildi:**  
   `ModelViewSet` to'liq CRUD amallarini (ro'yxatni olish, bitta ob'ektni olish, yangi qo'shish, tahrirlash va o'chirish) avtomatik ta'minlaydi:
   ```python
   from rest_framework import viewsets
   from restaurant.models import MenuItem
   from restaurant.serializers import MenuItemSerializer


   # ==============================================================================
   # 12-Hafta 4-topshiriq: ModelViewSet yaratish (MenuItemViewSet)
   # ==============================================================================
   class MenuItemViewSet(viewsets.ModelViewSet):
       """
       12-Hafta 4-topshiriq:
       MenuItem modeli uchun to'liq REST API amallarini
       (GET ro'yxat, GET bitta ob'ekt, POST yaratish, PUT/PATCH yangilash, DELETE o'chirish)
       avtomatik ta'minlovchi ModelViewSet.
       """
       queryset = MenuItem.objects.select_related('category').all()
       serializer_class = MenuItemSerializer
   ```

---

### 5-topshiriq — API'ni sozlash va sinash (Router)

1. **`restaurant_app/urls.py` faylida Router orqali `restaurant` endpointini ulash:**  
   Variantlar jadvalidagi qoidaga asosan: ilova nomi inglizcha `restaurant` bo'lgani sababli, endpoint nomi `restaurant` qilib belgilandi:
   ```python
   from django.contrib import admin
   from django.urls import path, include
   from django.conf import settings
   from django.conf.urls.static import static
   from rest_framework.routers import DefaultRouter
   from restaurant.views import MenuItemViewSet

   # 12-Hafta 5-topshiriq: Router yordamida 'restaurant' endpointini ro'yxatdan o'tkazish
   router = DefaultRouter()
   router.register('restaurant', MenuItemViewSet, basename='restaurant')

   urlpatterns = [
       path('admin/', admin.site.urls),
       path('accounts/', include('django.contrib.auth.urls')),
       # 12-Hafta 5-topshiriq: DRF API yo'llari (/api/restaurant/ va /api/restaurant/<id>/)
       path('api/', include(router.urls)),
       # DRF Browsable API uchun kirish/chiqish tugmasi
       path('api-auth/', include('rest_framework.urls')),
       path('', include('restaurant.urls')),
   ]

   if settings.DEBUG:
       urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
   ```

2. **API Endpointlari:**
   * **API Bosh sahifasi:**  
     [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/) — DRF DefaultRouter barcha mavjud API resurslari ro'yxatini ko'rsatadi.
   * **Barcha taomlar ro'yxati (List) va yangi qo'shish (Create):**  
     [http://127.0.0.1:8000/api/restaurant/](http://127.0.0.1:8000/api/restaurant/)  
     - `GET`: Menyu taomlarining to'liq JSON ro'yxati;  
     - `POST`: Yangi taom qo'shish (pastdagi HTML form yoki JSON orqali).
   * **Bitta taom obyekti (Retrieve, Update, Delete):**  
     [http://127.0.0.1:8000/api/restaurant/1/](http://127.0.0.1:8000/api/restaurant/1/)  
     - `GET`: ID=1 bo'lgan taomning barcha ma'lumotlari;  
     - `PUT / PATCH`: Taom ma'lumotlarini (nomi, narxi, kategoriyasi) o'zgartirish;  
     - `DELETE`: Taomni o'chirish.

3. **API'dan qaytadigan JSON namunasi:**
   ```json
   {
       "id": 1,
       "name": "Palov (Osh)",
       "price": "45000.00",
       "category": 1,
       "category_name": "Milliy taomlar",
       "image": "http://127.0.0.1:8000/media/menu_images/palov.jpg"
   }
   ```

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. O'qituvchiga ko'rsatish ketma-ketligi:
1. **DRF sozlamalari va Serializer/ViewSet kodlarini ko'rsatish (3 va 4-topshiriq):**
   - `restaurant_app/settings.py` faylida `'rest_framework'` qo'shilganini ko'rsating.
   - `restaurant/serializers.py` faylida `MenuItemSerializer` yozilganini ko'rsating (`name`, `price`, `category`, `category_name`, `image`).
   - `restaurant/views.py` faylida `MenuItemViewSet(viewsets.ModelViewSet)` yozilganini ko'rsating.
   - `restaurant_app/urls.py` faylida `router.register('restaurant', MenuItemViewSet)` va `path('api/', include(router.urls))` ulanganini ko'rsating.

2. **Brauzerda API ro'yxatini ochish (5-topshiriq):**
   - Brauzeringizda **[http://127.0.0.1:8000/api/restaurant/](http://127.0.0.1:8000/api/restaurant/)** manzilini oching.
   - Django REST Framework'ning chiroyli **Browsable API** sahifasi ochiladi.
   - Barcha menyu taomlari JSON formatida ro'yxat bo'lib chiqadi.
   - Sahifaning eng pastida yangi taom qo'shish uchun qulay HTML forma borligini ko'rsating.

3. **Brauzerda bitta ob'ektni ko'rish (5-topshiriq):**
   - Brauzeringizda **[http://127.0.0.1:8000/api/restaurant/1/](http://127.0.0.1:8000/api/restaurant/1/)** manzilini oching.
   - Aynan ID=1 bo'lgan taom (masalan, *Palov (Osh)*) ma'lumotlari alohida ko'rinadi.
   - Sahifada uni tahrirlash uchun **HTML form / Raw data** (PUT/PATCH) va o'chirish uchun qizil **"DELETE"** tugmasi borligini ko'rsating.

4. **API orqali yangi taom qo'shishni ko'rsatish:**
   - `/api/restaurant/` sahifasining pastki qismidagi formadan `name: "Manti"`, `price: "35000"`, `category: 1` tanlab **POST** tugmasini bosing.
   - Status: `201 Created` qaytib, yangi taom ro'yxatga qo'shilganini ko'rsating.

---

## 🧪 Avtomatlashtirilgan testlar (49 ta test)

Barcha 1-haftadan 12-haftagacha bo'lgan topshiriqlar uchun testlar yozilgan:
```powershell
python manage.py test restaurant
```
**Natija:** Barcha **49 ta test** muvaffaqiyatli o'tadi (`OK`):
* `test_week12_drf_installed_in_settings` — `INSTALLED_APPS` ro'yxatida `rest_framework` borligi;
* `test_week12_menuitem_serializer_fields` — `MenuItemSerializer` barcha maydonlarni to'g'ri serializatsiya qilishi;
* `test_week12_api_list_menu_items` — `GET /api/restaurant/` ro'yxat endpointi `200 OK` qaytarishi;
* `test_week12_api_detail_menu_item` — `GET /api/restaurant/<id>/` bitta taomni `200 OK` bilan qaytarishi;
* `test_week12_api_create_menu_item` — `POST /api/restaurant/` orqali yangi taom yaratilishi (`201 Created`);
* `test_week12_api_update_menu_item` — `PATCH /api/restaurant/<id>/` orqali taom narxini yangilanishi (`200 OK`);
* `test_week12_api_delete_menu_item` — `DELETE /api/restaurant/<id>/` orqali taomning o'chirilishi (`204 No Content`).
