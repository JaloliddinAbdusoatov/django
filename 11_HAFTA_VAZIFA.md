# 11-Hafta Uy Vazifasi: Django File Uploads
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`, `image`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — FileField va ImageField
* **`FileField` va `ImageField` orasidagi farqni tushuntiring (2–3 gap):**  
  **`FileField`** — bu ixtiyoriy turdagi fayllarni (masalan: PDF hujjatlar, Word fayllar, arxivlar yoki matnli fayllar) serverga yuklash va ularning fayl tizimidagi yo'lini ma'lumotlar bazasida saqlash uchun ishlatiladigan umumiy maydon turi.  
  **`ImageField`** esa `FileField` dan meros olgan maxsus maydon bo'lib, faqat rasm fayllarini (JPEG, PNG, WebP, GIF) qabul qiladi. U orqa fonda **Pillow** kutubxonasidan foydalanib yuklangan fayl haqiqatan ham haqiqiy rasm ekanligini avtomatik tekshiradi (validatsiya qiladi) hamda rasmning kengligi (`width`) va balandligini (`height`) aniqlash imkonini beradi.

---

### 2-topshiriq — MEDIA sozlamalari
* **`MEDIA_URL` va `MEDIA_ROOT` nima uchun kerakligini tushuntiring (2–3 gap):**  
  **`MEDIA_ROOT`** — bu foydalanuvchilar yoki administratorlar tomonidan saytga yuklangan fayllar (masalan, taom rasmlari) server/kompyuter xotirasidagi aynan qaysi mutlaq papkaga (masalan, `BASE_DIR / 'media'`) jismonan saqlanishini ko'rsatuvchi fayl tizimi yo'lidir.  
  **`MEDIA_URL`** — bu yuklangan fayllarga brauzer orqali murojaat qilish va shablonlarda ko'rsatish uchun xizmat qiladigan ommaviy URL prefiksidir (masalan, `'/media/'`). Django shablonlarida `{{ object.image.url }}` chaqirilganda, aynan shu prefiks asosida brauzer uchun to'g'ri veb-havola (masalan, `/media/menu_images/palov.jpg`) hosil qilinadi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Rasm maydoni qo'shish (`models.py`)
1. **Pillow kutubxonasi o'rnatildi:**
   ```powershell
   python -m pip install pillow
   ```
2. **`restaurant/models.py` dagi `MenuItem` modeliga `image` maydoni qo'shildi:**
   ```python
   class MenuItem(models.Model):
       name = models.CharField(max_length=100, verbose_name="Nomi")
       price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
       category = models.ForeignKey(
           Category,
           on_delete=models.CASCADE, 
           related_name='menu_items',
           verbose_name="Kategoriya"
       )
       # 11-Hafta 3-topshiriq: Rasm maydoni (ImageField)
       image = models.ImageField(
           upload_to='menu_images/',
           blank=True,
           null=True,
           verbose_name="Taom rasmi"
       )
   ```
3. **Migratsiya yaratildi va bazaga tatbiq qilindi:**
   ```powershell
   python manage.py makemigrations
   # Migrations for 'restaurant':
   #   restaurant_app/restaurant/migrations/0003_menuitem_image.py
   #     + Add field image to menuitem

   python manage.py migrate
   # Applying restaurant.0003_menuitem_image... OK
   ```

---

### 4-topshiriq — Yuklash formasi va view (`forms.py`, `views.py`, `menu_form.html`)

1. **`restaurant/forms.py` (ModelForm):**
   Formaning `fields` ro'yxatiga `'image'` qo'shildi va `ClearableFileInput` vidjeti orqali bezatildi:
   ```python
   class MenuItemForm(forms.ModelForm):
       ...
       class Meta:
           model = MenuItem
           fields = ['name', 'price', 'category', 'image']
           labels = {
               'name': "Taom nomi",
               'price': "Narxi",
               'category': "Kategoriya",
               'image': "Taom rasmi",
           }
           widgets = {
               'image': forms.ClearableFileInput(attrs={
                   'class': 'form-control',
                   'accept': 'image/*',
               }),
           }
   ```

2. **`restaurant/views.py` (`request.FILES` bilan qabul qilish):**
   Foydalanuvchi yuklagan rasm fayli `request.FILES` lug'ati orqali formaga uzatiladi:
   ```python
   def menu_item_create(request):
       if request.method == 'POST':
           # 11-Hafta 4-topshiriq: request.FILES orqali faylni qabul qilish
           form = MenuItemForm(request.POST, request.FILES)
           if form.is_valid():
               saved_item = form.save()
               messages.success(request, f"\"{saved_item.name}\" taomi muvaffaqiyatli menyuga qo'shildi!")
               return redirect('restaurant:menu_list')
       else:
           form = MenuItemForm()
       ...
   ```

3. **`restaurant/templates/restaurant/menu_form.html` (`enctype='multipart/form-data'`):**
   HTML `<form>` tegiga `enctype="multipart/form-data"` qo'shildi va rasm yuklash kiritish maydoni joylashtirildi:
   ```html
   <!-- 11-Hafta 4-topshiriq: enctype="multipart/form-data" bo'lishi shart -->
   <form method="post" action="" enctype="multipart/form-data" novalidate>
       {% csrf_token %}
       
       ...
       <!-- Rasm maydoni -->
       <div class="mb-4">
           <label for="{{ form.image.id_for_label }}" class="form-label fw-bold">
               {{ form.image.label }}
           </label>
           {{ form.image }}
       </div>
       ...
   </form>
   ```

---

### 5-topshiriq — MEDIA sozlamalari va faylni sahifada ko'rsatish

1. **`restaurant_app/settings.py`:**
   ```python
   # 11-Hafta 2 va 5-topshiriq: Media fayllar sozlamalari
   MEDIA_URL = '/media/'
   MEDIA_ROOT = BASE_DIR / 'media'
   ```

2. **`restaurant_app/urls.py`:**
   Ishlab chiqish (`DEBUG = True`) davrida yuklangan media fayllarni brauzerda ochish uchun URL marshruti ulandi:
   ```python
   from django.conf import settings
   from django.conf.urls.static import static

   urlpatterns = [
       path('admin/', admin.site.urls),
       path('accounts/', include('django.contrib.auth.urls')),
       path('', include('restaurant.urls')),
   ]

   if settings.DEBUG:
       urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
   ```

3. **Shablonlarda `{{ item.image.url }}` orqali ko'rsatish:**
   * **Menyu kartochkasida (`menu_list.html`):**
     ```html
     {% if item.image %}
         <div class="menu-card-img-wrap">
             <img src="{{ item.image.url }}" alt="{{ item.name }}" class="card-img-top menu-card-img">
         </div>
     {% else %}
         <div class="menu-card-img-wrap menu-card-placeholder">
             <i class="bi bi-image text-muted fs-1"></i>
             <span class="text-muted small mt-1">Rasm yuklanmagan</span>
         </div>
     {% endif %}
     ```
   * **Jadval ko'rinishida (`menu_list.html`):**
     ```html
     <td>
         {% if item.image %}
             <img src="{{ item.image.url }}" alt="{{ item.name }}" class="menu-table-thumb rounded border shadow-sm">
         {% else %}
             <span class="badge bg-light text-muted border">Rasm yo'q</span>
         {% endif %}
     </td>
     ```
   * **Batafsil ma'lumot sahifasida (`menu_detail.html`):**
     ```html
     {% if item.image %}
         <div class="mb-4 text-center">
             <img src="{{ item.image.url }}" alt="{{ item.name }}" class="img-fluid rounded-4 shadow-sm detail-dish-img">
         </div>
     {% endif %}
     ```
   * **Django Admin panelida (`admin.py`):**
     Admin ro'yxatida ham taomning rasmi miniatyura (thumbnail) shaklida ko'rinadigan qilindi (`image_tag`).

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. O'qituvchiga ko'rsatish ketma-ketligi:
1. **Sozlamalar va Modelni ko'rsatish (2 va 3-topshiriq):**
   - `restaurant_app/settings.py` faylida `MEDIA_URL = '/media/'` va `MEDIA_ROOT = BASE_DIR / 'media'` ekanini ko'rsating.
   - `restaurant/models.py` faylida `MenuItem` modeliga `image = models.ImageField(upload_to='menu_images/', ...)` qo'shilganini ko'rsating.
   - `restaurant_app/urls.py` da `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` qatori ulanganini ko'rsating.
2. **Forma va `request.FILES` qabul qilinishini ko'rsatish (4-topshiriq):**
   - `restaurant/forms.py` faylida `fields = ['name', 'price', 'category', 'image']` ni ko'rsating.
   - `restaurant/views.py` dagi `menu_item_create` funksiyasida `MenuItemForm(request.POST, request.FILES)` qabul qilinayotganini ko'rsating.
   - `menu_form.html` faylida `<form ... enctype="multipart/form-data">` borligini ko'rsating.
3. **Brauzerda amaliy sinab ko'rsatish (4 va 5-topshiriq):**
   - [http://127.0.0.1:8000/menu/add/](http://127.0.0.1:8000/menu/add/) sahifasiga kiring (agar login so'rasa, login qiling).
   - Yangi taom nomini (masalan: *"Manti"*), narxini, kategoriyasini kiriting va **Taom rasmi** maydonidan kompyuterdan ixtiyoriy rasm tanlab **"Saqlash"** tugmasini bosing.
   - [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/) sahifasiga qaytganda taom kartochkasida va pastdagi jadvalda yuklangan rasm chiqadi.
   - Taom ustiga yoki *"Batafsil ko'rish"* tugmasiga bosing — batafsil ma'lumot sahifasida (`/menu/<id>/`) ham taom rasmi katta va chiroyli tarzda namoyish etiladi.
   - `restaurant_app/media/menu_images/` papkasini ochib ko'rsating — yuklangan fayl aynan shu yerga kelib tushgan bo'ladi.
4. **Admin panelda tekshirish:**
   - [http://127.0.0.1:8000/admin/restaurant/menuitem/](http://127.0.0.1:8000/admin/restaurant/menuitem/) manziliga kiring — taomlar ro'yxatida har bir taomning rasmi miniatyura (thumbnail) sifatida ko'rinadi.

---

## 🧪 Avtomatlashtirilgan testlar (42 ta test)

```powershell
python manage.py test restaurant
```
Barcha **42 ta test** muvaffaqiyatli o'tadi (`OK`):
* `test_week11_media_settings_configured` — `MEDIA_URL` va `MEDIA_ROOT` sozlamalari to'g'riligi;
* `test_week11_menuitem_model_image_field` — `MenuItem` modelida `ImageField` borligi;
* `test_week11_menuitem_form_has_image_field` — `MenuItemForm` da `image` maydoni borligi;
* `test_week11_form_template_has_multipart_enctype` — formaga `enctype="multipart/form-data"` qo'yilganligi;
* `test_week11_file_upload_handling_via_fbv` — `request.FILES` orqali fayl yuklanishi, diskka saqlanishi va sahifada `{{ item.image.url }}` orqali chiqishi.
