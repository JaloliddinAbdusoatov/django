# 4-Hafta Uy Vazifasi: Django Views va Templates
**Variant:** 3 - Restoran (restaurant)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — View va Template
* **View (Ko'rinish):** Foydalanuvchi so'rovini (`HttpRequest`) qabul qiladi, ma'lumotlar bazasidan kerakli yozuvlarni oladi, barcha mantiqiy jarayonlarni bajaradi va tayyor ma'lumotni shablonga uzatib, foydalanuvchiga javob (`HttpResponse`) qaytaradi.
* **Template (Shablon):** Foydalanuvchiga ko'rinadigan vizual interfeys (HTML) bo'lib, View'dan kelgan ma'lumotlarni dinamik teglash (`{% for %}`, `{{ variable }}`) orqali chiroyli va tartibli shaklda brauzerda namoyish etadi.

---

### 2-topshiriq — FBV va CBV
* **Function-Based View (FBV):** Oddiy Python funksiyasi orqali yoziladi. Uni tushunish va o'qish juda oson, kichik va maxsus mantiqlar uchun qulay, biroq katta loyihalarda kod takrorlanishiga olib kelishi mumkin.
* **Class-Based View (CBV):** Python klasslari va Obyektga Yo'naltirilgan Dasturlash (OOP) tamoyillariga asoslanadi. Django'ning tayyor generic view'lari (masalan, `ListView`) yordamida standart vazifalar juda kam kod bilan, meros olish va kodni qayta ishlatish imkoniyati bilan tez amalga oshiriladi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Function-Based View (FBV)
`restaurant/views.py` faylida yaratildi:
```python
def menu_item_list_fbv(request):
    menu_items = MenuItem.objects.all()
    context = {
        'menu_items': menu_items,
        'view_type': 'Function-Based View (FBV)',
        'description': "Ushbu sahifa Python funksiyasi orqali MenuItem.objects.all() yordamida chiqarildi.",
    }
    return render(request, 'restaurant/menu_list.html', context)
```

### 4-topshiriq — Template yaratish
`restaurant/templates/restaurant/menu_list.html` faylida yaratildi. Unda `{% for item in menu_items %}` sikli orqali:
* `{{ item.name }}` — Taom nomi
* `{{ item.category }}` — Kategoriyasi
* `{{ item.price }} so'm` — Narxi
kartochkalar va jadval ko'rinishida joylashtirildi.

### 5-topshiriq — Class-Based View (ListView)
`restaurant/views.py` faylida generic `ListView` yordamida yozildi:
```python
from django.views.generic import ListView

class MenuItemListView(ListView):
    model = MenuItem
    template_name = 'restaurant/menu_list.html'
    context_object_name = 'menu_items'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['view_type'] = 'Class-Based View (CBV - ListView)'
        context['description'] = "Ushbu sahifa generic ListView klassi orqali avtomatik chiqarildi."
        return context
```

---

## 🚀 Serverni ishga tushirish va tekshirish

1. Terminalda virtual muhitni faollashtiring va serverni yoqing:
```bash
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

2. Brauzerda o'qituvchiga ko'rsatish uchun havolalar:
* **FBV usulida:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/) yoki [http://127.0.0.1:8000/fbv/](http://127.0.0.1:8000/fbv/)
* **CBV (ListView) usulida:** [http://127.0.0.1:8000/cbv/](http://127.0.0.1:8000/cbv/)
* **Admin panel:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

Sahifaning yuqori qismida maxsus tugmalar (tablar) joylashtirilgan bo'lib, o'qituvchi oldida bir tugmani bosish orqali FBV va CBV o'rtasida darhol almashib ko'rsatishingiz mumkin!

