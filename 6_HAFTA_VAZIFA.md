# 6-Hafta Uy Vazifasi: Django Formalar (Django Forms)
**Variant:** 3 - Restoran (restaurant)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Forms moduli
* **Django forms moduli nima uchun kerakligini o'z so'zingiz bilan tushuntiring:**  
  Django `forms` moduli veb-formalarni HTML shaklida yaratish, foydalanuvchi kiritgan ma'lumotlarni qabul qilish hamda ularni avtomatik tarzda tozalash va tekshirish (validatsiya) uchun xizmat qiladi. U xavfsizlikni ta'minlaydi (CSRF hujumlaridan himoya va ma'lumotlarni sanitizatsiya qilish) va ma'lumot noto'g'ri kiritilganda aniq xatolik xabarlarini avtomatik chiqarib beradi. Ayniqsa `ModelForm` klassi yordamida ma'lumotlar bazasi modeli bilan formani to'g'ridan-to'g'ri bog'lab, bazaga ma'lumot saqlashni bir necha qator kod bilan oson amalga oshirish mumkin.

---

### 2-topshiriq — GET va POST
* **GET va POST so'rovlari orasidagi farqni forma misolida tushuntiring:**  
  **GET** so'rovi asosan ma'lumotlarni serverdan olish yoki qidirish uchun ishlatiladi; unda formaga kiritilgan barcha parametrlar brauzer URL manzilida ochiq ko'rinadi (masalan, `?qidiruv=lagmon`), shuning uchun maxfiy ma'lumotlar va bazaga yangi ma'lumot yozish uchun yaroqsiz hisoblanadi.  
  **POST** so'rovi esa serverga yangi ma'lumot yuborish, bazada yangi yozuv yaratish yoki mavjudini o'zgartirish uchun ishlatiladi; ma'lumotlar HTTP so'rovining tanasida (body) yashirin jo'natiladi, hajmi cheklanmagan va Django'ning maxsus CSRF tokeni orqali xavfsiz himoyalangan bo'ladi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Forma yaratish (`restaurant/forms.py`)
`MenuItem` modeli maydonlariga mos keluvchi `MenuItemForm` klassi yaratildi. Unda Bootstrap 5 dizayn widget'lari, tushunarli xatolik xabarlari hamda qo'shimcha maxsus validatsiya (`clean_name` va `clean_price`) metodlari yozildi:

```python
# restaurant/forms.py
from django import forms
from restaurant.models import MenuItem


class MenuItemForm(forms.ModelForm):
    """
    6-Hafta 3-topshiriq: MenuItem modeliga mos forma klassi.
    ModelForm yordamida modeldagi 'name', 'price', va 'category'
    maydonlari avtomatik tarzda formaga aylantirilgan.
    """
    class Meta:
        model = MenuItem
        fields = ['name', 'price', 'category']
        labels = {
            'name': "Taom nomi (name)",
            'price': "Narxi (price)",
            'category': "Kategoriya (category)",
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: Osh (Palov), Manti, Shashlik...',
                'autocomplete': 'off',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: 45000.00',
                'step': '500',
            }),
            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: Milliy taomlar, Ichimliklar, Shirinliklar...',
                'autocomplete': 'off',
            }),
        }
        error_messages = {
            'name': {
                'required': "Taom nomini kiritish majburiy!",
                'max_length': "Taom nomi 100 ta belgidan oshmasligi kerak!",
            },
            'price': {
                'required': "Taom narxini kiritish majburiy!",
                'invalid': "Narx uchun to'g'ri raqam kiriting!",
            },
            'category': {
                'required': "Kategoriyani kiritish majburiy!",
                'max_length': "Kategoriya 100 ta belgidan oshmasligi kerak!",
            },
        }

    def clean_name(self):
        """Taom nomi kamida 2 ta harfdan iborat bo'lishi kerak"""
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 2:
            raise forms.ValidationError("Taom nomi kamida 2 ta belgidan iborat bo'lishi kerak!")
        return name

    def clean_price(self):
        """Narx 0 dan katta (musbat son) bo'lishi shart"""
        price = self.cleaned_data.get('price')
        if price is not None and price <= 0:
            raise forms.ValidationError("Taom narxi 0 dan katta (musbat) bo'lishi kerak!")
        return price
```

---

### 4-topshiriq — View'da qayta ishlash (`restaurant/views.py`)
Formani GET orqali ko'rsatuvchi va POST so'rovi orqali qabul qilib, `form.is_valid()` yordamida tekshiruvchi hamda saqlovchi view yozildi:

**1. Function-Based View (`menu_item_create`):**
```python
# restaurant/views.py
def menu_item_create(request):
    """
    Formani ko'rsatuvchi va POST orqali qabul qiluvchi view:
    - GET so'rovida: Bo'sh formani foydalanuvchiga taqdim etadi.
    - POST so'rovida: Foydalanuvchi yuborgan ma'lumotlarni MenuItemForm ga bog'laydi.
      is_valid() metodi orqali barcha maydonlar va clean_* validatsiyalarini tekshiradi.
      Agar valid bo'lsa -> form.save() orqali bazaga saqlaydi va ro'yxatga yo'naltiradi (redirect).
      Agar noto'g'ri bo'lsa -> xatoliklar bilan birga formani qayta ko'rsatadi (5-topshiriq).
    """
    if request.method == 'POST':
        form = MenuItemForm(request.POST)
        if form.is_valid():
            saved_item = form.save()
            messages.success(request, f"\"{saved_item.name}\" taomi muvaffaqiyatli menyuga qo'shildi!")
            return redirect('restaurant:menu_list')
        else:
            messages.error(request, "Formada xatoliklar mavjud! Iltimos, xatoliklarni to'g'rilab qaytadan yuboring.")
    else:
        form = MenuItemForm()

    context = {
        'form': form,
        'view_type': 'Function-Based View (FBV - Form Processing)',
        'description': "Ushbu sahifada GET va POST so'rovlari qayta ishlanadi va is_valid() orqali tekshiriladi.",
        'title': "Yangi taom qo'shish (FBV)",
    }
    return render(request, 'restaurant/menu_form.html', context)
```

**2. Qo'shimcha Class-Based View (`MenuItemCreateView`):**
```python
# restaurant/views.py
class MenuItemCreateView(CreateView):
    model = MenuItem
    form_class = MenuItemForm
    template_name = 'restaurant/menu_form.html'
    success_url = reverse_lazy('restaurant:menu_list')
    # ...
```

**3. URL yo'naltirish (`restaurant/urls.py`):**
```python
path('menu/add/', menu_item_create, name='menu_create'),
path('menu/add/cbv/', MenuItemCreateView.as_view(), name='menu_create_cbv'),
```

---

### 5-topshiriq — Xatolikni ko'rsatish (`restaurant/templates/restaurant/menu_form.html`)
Shablonda formani xavfsiz chiqarish uchun quyidagilar joriy qilindi:
1. `{% csrf_token %}` — POST so'rovi xavfsizligi ta'minlandi.
2. `novalidate` atributi qo'shildi — brauzerning standart oynalari emas, Django server-side validatsiyasi (`is_valid()`) xatolari to'g'ridan-to'g'ri ekranda qizil ogohlantirish sifatida ko'rinishi uchun.
3. Har bir maydon xatosi `form.<field>.errors` orqali alohida chiroyli xatolik blokida chiqarildi:
```html
{% if form.name.errors %}
    {% for error in form.name.errors %}
        <div class="error-badge d-flex align-items-center">
            <i class="bi bi-exclamation-circle-fill me-2"></i>
            <span>{{ error }}</span>
        </div>
    {% endfor %}
{% endif %}
```

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish (Test Ssenariylari)

O'qituvchi oldiga borganda quyidagi amallarni bajaring:

### 1. Serverni yoqish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

Brauzerda forma manzilini oching:  
👉 **[http://127.0.0.1:8000/menu/add/](http://127.0.0.1:8000/menu/add/)**  
*(yoki asosiy [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/) sahifasidagi yashil **"+ Yangi taom qo'shish"** tugmasini bosing)*.
-
---

### 2. O'qituvchiga to'g'ri va noto'g'ri ma'lumotlar bilan sinab ko'rsatish:

#### ❌ NOTO'G'RI MA'LUMOTLARNI SINAB KO'RSATISH (5-topshiriq isboti):

* **1-holat (Barcha maydonlarni bo'sh qoldirish):**  
  Hech narsa yozmasdan to'g'ridan-to'g'ri **"Saqlash (POST so'rovi)"** tugmasini bosing.  
  **Natija:** Barcha maydonlar ostida qizil fonda xatoliklar chiqadi:
  - *"Taom nomini kiritish majburiy!"*
  - *"Taom narxini kiritish majburiy!"*
  - *"Kategoriyani kiritish majburiy!"*

* **2-holat (Manfiy yoki 0 narx kiritish — `clean_price` tekshiruvi):**  
  - Nomi: `Lag'mon`  
  - Narxi: `-5000` yoki `0`  
  - Kategoriya: `Milliy taomlar`  
  **Natija:** Narx maydoni ostida:  
  *"Taom narxi 0 dan katta (musbat) bo'lishi kerak!"* degan xatolik chiqadi va bazaga yozilmaydi.

* **3-holat (Juda qisqa nom kiritish — `clean_name` tekshiruvi):**  
  - Nomi: `A` (faqat 1 ta harf)  
  - Narxi: `20000`  
  - Kategoriya: `Salatlar`  
  **Natija:** Nom maydoni ostida:  
  *"Taom nomi kamida 2 ta belgidan iborat bo'lishi kerak!"* xabari chiqadi.

---

#### ✅ TO'G'RI MA'LUMOTNI SINAB KO'RSATISH (4-topshiriq isboti):

* **4-holat (Muvaffaqiyatli saqlash):**  
  Formaga quyidagicha to'g'ri ma'lumot kiriting:
  - **Taom nomi:** `Qozon kabob`
  - **Narxi:** `55000`
  - **Kategoriya:** `Milliy taomlar`
  
  **"Saqlash (POST so'rovi)"** tugmasini bosing.  
  **Natija:**  
  1. `form.is_valid()` tekshiruvidan muvaffaqiyatli o'tadi.  
  2. Yangi taom ma'lumotlar bazasiga saqlanadi (`form.save()`).  
  3. Sahifa avtomatik ravishda `/menu/` ro'yxatiga yo'naltiriladi (`redirect`).  
  4. Tepada yashil bildirishnoma chiqadi:  
     *"Qozon kabob" taomi muvaffaqiyatli menyuga qo'shildi!*  
  5. Yangi taom ro'yxatda va jadvalda paydo bo'ladi.

---

## 🧪 Avtomatlashtirilgan testlar (15 ta test)

Barcha 15 ta test (4, 5 va 6-haftalar uchun) yozilgan va 100% muvaffaqiyatli o'tgan.

Terminalda tekshirish buyrug'i:
```powershell
python manage.py test restaurant
```

Natija:
```text
Creating test database for alias 'default'...
...............
----------------------------------------------------------------------
Ran 15 tests in 0.060s

OK
Destroying test database for alias 'default'...
```

---
**Xulosa:** 6-haftaning barcha nazariy savollari (1–2) va amaliy topshiriqlari (3–5) to'liq bajarildi, forms.py, views.py, urls.py, shablonlar va testlar tayyor holatda.

