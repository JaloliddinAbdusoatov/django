# 7-Hafta Uy Vazifasi: Django Model Bog'lanishlari va Optimizatsiya
**Variant:** 3 - Restoran (restaurant)  
**Asosiy model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**Bog'liq model nomi:** `Category` (maydonlar: `name`, `description`)  
**O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Model bog'lanishlari
* **One-to-One, One-to-Many va Many-to-Many bog'lanishlari orasidagi farqni misollar bilan tushuntiring:**
  1. **One-to-One (Birga-bir):** Bitta jadvaldagi yozuv ikkinchi jadvaldagi faqat bitta yozuvga mos keladi. Django'da `models.OneToOneField` orqali yaratiladi.  
     *Misol:* Har bir foydalanuvchining (`User`) faqat bitta profili (`Profile`) bo'ladi, yoki bitta avtomobilning faqat bitta texnik pasporti bo'ladi.
  2. **One-to-Many (Birga-ko'p):** Bitta model yozuviga ikkinchi modelning bir nechta yozuvlari bog'lanadi, ammo ikkinchi model yozuvi faqat bitta birinchi modelga tegishli bo'ladi. Django'da `models.ForeignKey` orqali amalga oshiriladi.  
     *Misol:* Bitta kategoriyaga (`Category` — "Milliy taomlar") ko'plab taomlar (`MenuItem` — Osh, Somsa, Manti) tegishli bo'ladi, lekin har bir taom faqat bitta kategoriyaga tegishli bo'ladi (yoki bitta muallifning ko'plab kitoblari).
  3. **Many-to-Many (Ko'pga-ko'p):** Har ikkala modelning yozuvlari bir-biriga bir nechtalab o'zaro bog'lanishi mumkin. Django'da `models.ManyToManyField` orqali qo'shimcha oraliq bog'lovchi jadval yordamida yaratiladi.  
     *Misol:* Bitta talaba ko'plab fanlarga (`Course`) qatnashishi mumkin va bitta fanda ko'plab talabalar o'qishi mumkin; yoki taomlarga teglar (`Tag`: #achchiq, #parhezbop, #issiq).

---

### 2-topshiriq — Query optimizatsiya
* **`select_related` nima uchun kerakligini va u qanday muammoni hal qilishini tushuntiring:**  
  `select_related()` — bu Django ORM'da **SQL JOIN (INNER/LEFT JOIN)** mexanizmi orqali asosiy model bilan birga unga bog'langan `ForeignKey` yoki `OneToOneField` ob'ektlarini **bitta SQL so'rovida** birdaniga yuklab olish uchun ishlatiladi.  
  U ma'lumotlar bazasidagi mashhur **"N+1 muammosi"ni (N+1 query problem)** hal qiladi: agar `select_related()` ishlatilmasa, 100 ta taom ro'yxatini chiqarganda taomlar uchun 1 ta so'rov, so'ngra har bir taomning kategoriyasini olish uchun alohida 100 ta so'rov (jami 1 + 100 = 101 ta so'rov) yuboriladi. `select_related('category')` esa bitta SQL `JOIN` so'rovi bilan barcha ma'lumotlarni birdaniga olib, ma'lumotlar bazasi yuklamasini keskin kamaytiradi va sahifa ishlashini sezilarli darajada tezlashtiradi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Bog'liq model qo'shish (`restaurant/models.py`)
Asosiy `MenuItem` modeliga bog'langan yangi `Category` modeli yaratildi va `ForeignKey` orqali bog'landi:

```python
# restaurant/models.py
from django.db import models


class Category(models.Model):
    """
    7-Hafta 3-topshiriq: Bog'liq model (Category).
    Har bir taom ma'lum bir kategoriyaga tegishli bo'ladi.
    """
    name = models.CharField(max_length=100, verbose_name="Kategoriya nomi")
    description = models.TextField(blank=True, verbose_name="Tavsif")

    objects = models.Manager()

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """
    7-Hafta 3-topshiriq: Asosiy model (MenuItem).
    Kategoriya maydoni ForeignKey orqali Category modeliga bog'langan.
    """
    name = models.CharField(max_length=100, verbose_name="Nomi")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='menu_items',
        verbose_name="Kategoriya"
    )

    objects = models.Manager()

    def __str__(self):
        category_name = self.category.name if self.category else "Kategoriyasiz"
        return f"{self.name} ({category_name}) - {self.price} so'm"

    class Meta:
        verbose_name = "Menyu taomi"
        verbose_name_plural = "Menyu taomlari"
```

**Bajarilgan migratsiyalar:**
```powershell
python manage.py makemigrations
python manage.py migrate
```
Mavjud barcha menyu taomlari avtomatik tarzda tegishli `Category` ob'ektlariga xavfsiz bog'landi va ma'lumotlar saqlab qolindi.

---

### 4-topshiriq — Model metodini yozish va Admin panelda tekshirish (`restaurant/admin.py`)

1. **`__str__` metodlari:**
   - `Category.__str__(self)`: Kategoriyaning nomini (`self.name`) qaytaradi.
   - `MenuItem.__str__(self)`: Taom nomi, qavs ichida kategoriyasi va narxini chiqaradi:
     `"Palov (Osh) (Milliy taomlar) - 45000.00 so'm"`

2. **Admin panelga ro'yxatdan o'tkazish (`restaurant/admin.py`):**
```python
# restaurant/admin.py
from django.contrib import admin
from restaurant.models import Category, MenuItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'category')
    search_fields = ('name', 'category__name')
    list_filter = ('category',)
```

**Natija:** Admin panelda (`http://127.0.0.1:8000/admin/`) kategoriyalar va menyu taomlari qulay boshqaruv, qidiruv va filtrlar bilan ko'rinadi. Taom qo'shish/tahrirlash oynasida kategoriya avtomatik dropdown ro'yxat bo'lib chiqadi.

---

### 5-topshiriq — `select_related()` qo'llash (`restaurant/views.py`)

Ro'yxat ko'rsatuvchi view'larda bog'liq modelning nomini bitta SQL so'rovida olish uchun `select_related('category')` qo'llanildi:

**1. Function-Based View (`menu_item_list_fbv`):**
```python
# restaurant/views.py
def menu_item_list_fbv(request):
    """
    7-Hafta 5-topshiriq:
    select_related('category') orqali MenuItem ga bog'liq Category
    modelini bitta SQL JOIN so'rovi bilan yuklab olamiz.
    Bu N+1 muammosining oldini oladi va so'rovni optimallashtiradi.
    """
    menu_items = MenuItem.objects.select_related('category').all()
    context = {
        'menu_items': menu_items,
        'view_type': 'Function-Based View (FBV) - select_related() optimizatsiyasi bilan',
        'description': "Ushbu sahifada MenuItem.objects.select_related('category').all() orqali bog'liq Category nomi birga chiqarilmoqda.",
    }
    return render(request, 'restaurant/menu_list.html', context)
```

**2. Class-Based View (`MenuItemListView`):**
```python
# restaurant/views.py
class MenuItemListView(ListView):
    """
    7-Hafta 5-topshiriq:
    Barcha menyu taomlarini ListView va select_related('category')
    yordamida bitta SQL so'rovida qaytaruvchi Class-Based View.
    """
    model = MenuItem
    template_name = 'restaurant/menu_list.html'
    context_object_name = 'menu_items'
    queryset = MenuItem.objects.select_related('category').all()
    # ...
```

**3. Shablonlarda bog'liq model nomini chiqarish (`menu_list.html`):**
Shablonda har bir taomning bog'liq kategoriya nomi quyidagicha ko'rsatilgan:
```html
<span class="category-badge">
    <i class="bi bi-tag-fill me-1"></i>{{ item.category.name }}
</span>
```

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

O'qituvchi oldida tekshiruvdan o'tkazish uchun quyidagi qadamlarni bajaring:

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

---

### 2. Tekshirish manzillari:

1. 👉 **Asosiy menyu ro'yxati (select_related isboti):**  
   **[http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/)**  
   *Har bir taom yonida uning bog'liq `Category` modeli nomi (masalan: `Milliy taomlar`, `Pishiriqlar`, `Ichimliklar`) chiqadi.*

2. 👉 **Admin panel (ForeignKey va __str__ isboti):**  
   **[http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)**  
   *Login:* `admin` | *Parol:* `1` *(yoki siz o'rnatgan parol)*  
   - **Kategoriyalar:** `Category` modeli qo'shilgan, yangi kategoriya qo'shish mumkin.  
   - **Menyu taomlari:** `__str__` metodi orqali taom nomi, uning kategoriyasi va narxi ko'rinadi.

3. 👉 **Yangi taom qo'shish formasi (ModelChoiceField):**  
   **[http://127.0.0.1:8000/menu/add/](http://127.0.0.1:8000/menu/add/)**  
   *Kategoriya maydoni avtomatik tarzda `Category` modelidan olingan dropdown (`<select>`) bo'lib chiqadi.*

4. 👉 **Batafsil ko'rish sahifasi (Detail):**  
   **[http://127.0.0.1:8000/menu/1/](http://127.0.0.1:8000/menu/1/)**  
   *Taom va uning ForeignKey orqali bog'langan Category ma'lumotlari to'liq ko'rinadi.*

---

## 🧪 Avtomatlashtirilgan testlar (20 ta test)

Barcha 20 ta test (4, 5, 6 va 7-haftalar uchun) to'liq yozilgan va 100% muvaffaqiyatli o'tgan:
- `test_week7_category_model_and_str`
- `test_week7_menu_item_model_and_str`
- `test_week7_foreign_key_relationship`
- `test_week7_select_related_fbv_optimization` (1 ta SQL so'rov `assertNumQueries(1)`)
- `test_week7_select_related_cbv_optimization`
- `test_week7_admin_registration`
- oldingi haftalardagi barcha testlar (FBV, CBV, URLs, Forms, Validatsiyalar).

**Terminalda testlarni ishga tushirish buyrug'i:**
```powershell
python manage.py test restaurant
```

**Natija:**
```text
Creating test database for alias 'default'...
....................
----------------------------------------------------------------------
Ran 20 tests in 0.059s

OK
Destroying test database for alias 'default'...
```

---
**Xulosa:** 7-hafta vazifasining barcha 1–2 nazariy savollari va 3–5 amaliy topshiriqlari to'liq, sifatli va standartlarga mos ravishda bajarildi.

