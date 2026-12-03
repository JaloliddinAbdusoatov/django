# 8-Hafta Uy Vazifasi: Django Authentication
**Variant:** 3 - Restoran (`restaurant`)  
**Model nomi:** `MenuItem` (maydonlar: `name`, `price`, `category`)  
**Kurs:** Introduction to Django • **O'qituvchi:** Erkaboy Qadamboyev  

---

## 📌 Nazariy qism (1–2-topshiriq)

### 1-topshiriq — Autentifikatsiya
* **Autentifikatsiya nima ekanini va session qanday ishlashini o'z so'zingiz bilan tushuntiring:**  
  **Autentifikatsiya** — bu tizimga kirmoqchi bo'lgan foydalanuvchining kimligini (masalan, `username` va `password` orqali) tekshirib, tasdiqlash jarayonidir. Foydalanuvchi muvaffaqiyatli login qilganda, Django server tomonida **session** yaratadi (bazada saqlaydi) va foydalanuvchi brauzeriga `sessionid` cookie faylini yuboradi. Keyingi har bir so'rovda brauzer ushbu cookie'ni serverga qaytarib yuboradi va server foydalanuvchini tanib oladi, shuning uchun har safar qaytadan login qilishga hojat qolmaydi.

---

### 2-topshiriq — `login_required`
* **`@login_required` dekoratori nima uchun kerakligini tushuntiring:**  
  `@login_required` dekoratori ma'lum bir view funksiyasini himoyalab, unga faqat tizimga kirgan (`is_authenticated == True`) foydalanuvchilar kira olishini ta'minlash uchun kerak. Agar foydalanuvchi tizimga kirmagan holda himoyalangan sahifaga murojaat qilsa, Django uni avtomatik ravishda `LOGIN_URL` sahifasiga (`/accounts/login/?next=...`) yo'naltiradi. Foydalanuvchi login qilgach esa, u dastlab kirmoqchi bo'lgan sahifaga qayta yo'naltiriladi.

---

## 💻 Amaliy qism (3–5-topshiriq)

### 3-topshiriq — Ro'yxatdan o'tish sahifasi (`UserCreationForm`)
`restaurant/views.py` faylida Django'ning tayyor `UserCreationForm` formasi yordamida `register_view` funksiyasi yaratildi:

```python
# restaurant/views.py
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Tabriklaymiz, {user.username}! Siz muvaffaqiyatli ro'yxatdan o'tdingiz!")
            return redirect('restaurant:menu_list')
        else:
            messages.error(request, "Ro'yxatdan o'tishda xatoliklar mavjud. Iltimos, qaytadan urinib ko'ring.")
    else:
        form = UserCreationForm()

    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})

    return render(request, 'registration/register.html', {'form': form, 'title': "Ro'yxatdan o'tish"})
```

- **URL (`restaurant/urls.py`):** `path('register/', register_view, name='register')`
- **Shablon (`restaurant/templates/registration/register.html`):** Foydalanuvchi nomi, parol va parolni tasdiqlash maydonlari hamda xatolik xabarlari chiroyli Bootstrap 5 ko'rinishida chiqarilgan.

---

### 4-topshiriq — Login va Logout (`LoginView` / `LogoutView`)
Django'ning built-in `django.contrib.auth.urls` (`LoginView` va `LogoutView`) mexanizmi orqali sozlandi:

1. **Loyiha URL'lari (`restaurant_app/urls.py`):**
```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('restaurant.urls')),
]
```

2. **Yo'naltirish sozlamalari (`restaurant_app/settings.py`):**
```python
LOGIN_REDIRECT_URL = '/menu/'
LOGOUT_REDIRECT_URL = '/accounts/login/'
LOGIN_URL = '/accounts/login/'
```

3. **Login shabloni (`restaurant/templates/registration/login.html`):**
   `{% url 'login' %}` ga `POST` so'rovi yuboruvchi forma, `{% csrf_token %}`, `next` yashirin maydoni va xato xabarlari joylashtirildi.

4. **Logout tugmasi (`restaurant/templates/restaurant/menu_list.html`):**
   Django 6.1 da `LogoutView` xavfsizlik sababli faqat `POST` so'rovini qabul qilgani uchun, navigatsiyada `{% csrf_token %}` bilan `POST` forma sifatida joylashtirildi:
```html
<form method="post" action="{% url 'logout' %}" class="d-inline m-0">
    {% csrf_token %}
    <button type="submit" class="nav-link rounded-pill px-3 bg-danger text-white fw-bold shadow-sm border-0">
        <i class="bi bi-box-arrow-right me-1"></i> Chiqish (Logout)
    </button>
</form>
```

---

### 5-topshiriq — Sahifani himoyalash (`@login_required`)
4-haftada yaratilgan menyu ro'yxat sahifalari (FBV va CBV) himoyalandi:

```python
# restaurant/views.py
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

@login_required
def menu_item_list_fbv(request):
    menu_items = MenuItem.objects.select_related('category').all()
    ...

@method_decorator(login_required, name='dispatch')
class MenuItemListView(ListView):
    ...
```

Endi login qilmagan foydalanuvchi `/`, `/menu/`, `/fbv/` yoki `/cbv/` sahifalariga kirmoqchi bo'lsa, avtomatik ravishda `/accounts/login/?next=...` manziliga yo'naltiriladi.

---

## 🎯 Darsda o'qituvchiga sinab ko'rsatish yo'riqnomasi

### 1. Serverni ishga tushirish:
```powershell
cd C:\Users\user\Desktop\django\restaurant_app
..\restaurant_app_venv\Scripts\activate
python manage.py runserver
```

### 2. Tekshirish qadamlari:
1. **Himoyani tekshirish (`@login_required`):**  
   Tizimga kirmasdan **[http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/)** (yoki `/cbv/`) ni oching — darhol `/accounts/login/?next=/menu/` sahifasiga yo'naltiriladi.
2. **Ro'yxatdan o'tish (`UserCreationForm`):**  
   **[http://127.0.0.1:8000/register/](http://127.0.0.1:8000/register/)** sahifasida yangi foydalanuvchi yarating — avtomatik tizimga kirib `/menu/` ga o'tadi.
3. **Chiqish (`LogoutView`):**  
   Yuqoridagi qizil **"Chiqish (Logout)"** tugmasini bosing — session tugaydi va `/accounts/login/` sahifasiga qaytadi.
4. **Kirish (`LoginView`):**  
   **[http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/)** orqali login/parol kiritib kiring — tepada `username — Tizimga kirgansiz` belgisi bilan `/menu/` ochiladi.

---

## 🧪 Avtomatlashtirilgan testlar (30 ta test)

```powershell
python manage.py test restaurant
```
Barcha 30 ta test (4, 5, 6, 7 va 8-haftalar uchun) muvaffaqiyatli o'tadi (`OK`).
