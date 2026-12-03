from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView
from rest_framework import viewsets
from restaurant.models import MenuItem, ClientProfile, Wishlist, Order, OrderItem
from restaurant.forms import ClientProfileForm, OrderCreateForm
from restaurant.serializers import MenuItemSerializer


def _get_client_profile(user):
    """Foydalanuvchi uchun ClientProfile ob'ektini olish yoki yaratish."""
    profile, _ = ClientProfile.objects.get_or_create(user=user)
    return profile


# ==============================================================================
# 8-Hafta 3-topshiriq: Ro'yxatdan o'tish sahifasi (UserCreationForm)
# ==============================================================================
def register_view(request):
    """
    UserCreationForm yordamida yangi klientni ro'yxatdan o'tkazuvchi view.
    Muvaffaqiyatli ro'yxatdan o'tgandan so'ng, klient avtomatik login qilinadi
    va menyu ro'yxatiga yo'naltiriladi (ClientProfile signal orqali yaratiladi).
    """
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

    context = {
        'form': form,
        'title': "Ro'yxatdan o'tish",
    }
    return render(request, 'registration/register.html', context)


def _get_unique_categories(menu_items):
    """Kategoriyalarni takrorlanmas qilib ajratish."""
    seen = set()
    unique = []
    for item in menu_items:
        cat_name = item.category.name.strip()
        key = cat_name.lower()
        if key not in seen:
            seen.add(key)
            unique.append(cat_name)
    return unique


# ==============================================================================
# Klientlar uchun menyu ko'rish (FBV va CBV)
# ==============================================================================
@login_required
def menu_item_list_fbv(request):
    menu_items = MenuItem.objects.select_related('category').all()
    wishlist_item_ids = set(
        Wishlist.objects.filter(user=request.user).values_list('menu_item_id', flat=True)
    )
    context = {
        'menu_items': menu_items,
        'unique_categories': _get_unique_categories(menu_items),
        'wishlist_item_ids': wishlist_item_ids,
        'view_type': 'Function-Based View (FBV) - select_related() optimizatsiyasi bilan',
        'description': "Ushbu sahifada MenuItem.objects.select_related('category').all() orqali bog'liq Category nomi birga chiqarilmoqda.",
    }
    return render(request, 'restaurant/menu_list.html', context)


@method_decorator(login_required, name='dispatch')
class MenuItemListView(ListView):
    model = MenuItem
    template_name = 'restaurant/menu_list.html'
    context_object_name = 'menu_items'
    queryset = MenuItem.objects.select_related('category').all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['unique_categories'] = _get_unique_categories(context['menu_items'])
        context['wishlist_item_ids'] = set(
            Wishlist.objects.filter(user=self.request.user).values_list('menu_item_id', flat=True)
        )
        context['view_type'] = 'Class-Based View (CBV - ListView) - select_related() bilan'
        context['description'] = "Ushbu sahifa generic ListView va select_related('category') orqali optimallashtirildi."
        return context


def _build_detail_context(request, item, view_type):
    in_wishlist = False
    order_form = None
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, menu_item=item).exists()
        profile = _get_client_profile(request.user)
        order_form = OrderCreateForm(initial={
            'quantity': 1,
            'phone': profile.phone,
            'delivery_address': profile.address,
        })
    return {
        'item': item,
        'in_wishlist': in_wishlist,
        'order_form': order_form,
        'view_type': view_type,
    }


def menu_item_detail(request, id):
    """
    Bitta taom (MenuItem) ob'ektini id orqali topib, uning batafsil ma'lumotlarini qaytaruvchi view.
    """
    item = get_object_or_404(MenuItem.objects.select_related('category'), id=id)
    context = _build_detail_context(
        request,
        item,
        'Function-Based View (FBV - Detail) - select_related() bilan'
    )
    return render(request, 'restaurant/menu_detail.html', context)


class MenuItemDetailView(DetailView):
    """
    Bitta ob'ektni generic DetailView yordamida qaytaruvchi Class-Based View.
    """
    model = MenuItem
    template_name = 'restaurant/menu_detail.html'
    context_object_name = 'item'
    pk_url_kwarg = 'id'
    queryset = MenuItem.objects.select_related('category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        extra = _build_detail_context(
            self.request,
            self.object,
            'Class-Based View (CBV - DetailView) - select_related() bilan'
        )
        context.update(extra)
        return context


# ==============================================================================
# Klient profili (OneToOne ClientProfile), Wishlist va Buyurtmalar
# ==============================================================================
@login_required
def client_profile_view(request):
    """
    Klientning shaxsiy profili: telefon/manzilni tahrirlash,
    sevimlilar (wishlist) va buyurtmalar tarixini ko'rish.
    """
    profile = _get_client_profile(request.user)

    if request.method == 'POST':
        form = ClientProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profilingiz ma'lumotlari muvaffaqiyatli yangilandi!")
            return redirect('restaurant:client_profile')
        messages.error(request, "Ma'lumotlarni saqlashda xatolik yuz berdi.")
    else:
        form = ClientProfileForm(instance=profile)

    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('menu_item__category')
    orders = Order.objects.filter(user=request.user).prefetch_related('items__menu_item')

    context = {
        'profile': profile,
        'form': form,
        'wishlist_items': wishlist_items,
        'orders': orders,
    }
    return render(request, 'restaurant/profile.html', context)


@login_required
def wishlist_list_view(request):
    """Klientning sevimli taomlari (Wishlist) sahifasi."""
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('menu_item__category')
    return render(request, 'restaurant/wishlist.html', {'wishlist_items': wishlist_items})


@login_required
def wishlist_toggle_view(request, id):
    """Taomni klientning wishlistiga qo'shish yoki undan olib tashlash."""
    item = get_object_or_404(MenuItem, id=id)
    if request.method == 'POST':
        existing = Wishlist.objects.filter(user=request.user, menu_item=item).first()
        if existing:
            existing.delete()
            messages.info(request, f"\"{item.name}\" sevimlilardan (Wishlist) olib tashlandi.")
        else:
            Wishlist.objects.create(user=request.user, menu_item=item)
            messages.success(request, f"\"{item.name}\" sevimlilarga (Wishlist) qo'shildi!")

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('restaurant:menu_list')


@login_required
def order_create_view(request, id):
    """Klient tomonidan tanlangan taomga buyurtma berish."""
    item = get_object_or_404(MenuItem.objects.select_related('category'), id=id)
    profile = _get_client_profile(request.user)

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            phone = form.cleaned_data['phone']
            delivery_address = form.cleaned_data['delivery_address']
            note = form.cleaned_data['note']

            total_price = item.price * quantity
            order = Order.objects.create(
                user=request.user,
                phone=phone,
                delivery_address=delivery_address,
                note=note,
                total_price=total_price,
            )
            OrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=quantity,
                price=item.price,
            )

            # Klient profilidagi bo'sh maydonlarni avtomatik to'ldirib qo'yamiz
            updated = False
            if not profile.phone:
                profile.phone = phone
                updated = True
            if not profile.address:
                profile.address = delivery_address
                updated = True
            if updated:
                profile.save()

            messages.success(
                request,
                f"Buyurtmangiz (#{order.id}) qabul qilindi! Umumiy summa: {total_price} so'm."
            )
            return redirect('restaurant:order_list')
        else:
            messages.error(request, "Buyurtma formasida xatoliklar mavjud! Iltimos, tekshiring.")
            in_wishlist = Wishlist.objects.filter(user=request.user, menu_item=item).exists()
            return render(request, 'restaurant/menu_detail.html', {
                'item': item,
                'in_wishlist': in_wishlist,
                'order_form': form,
                'view_type': 'Buyurtma berish',
            })

    return redirect('restaurant:menu_detail', id=item.id)


@login_required
def order_list_view(request):
    """Klientning o'z buyurtmalari ro'yxati."""
    orders = Order.objects.filter(user=request.user).prefetch_related('items__menu_item')
    return render(request, 'restaurant/order_list.html', {'orders': orders})


# ==============================================================================
# 12-Hafta 4-topshiriq: ReadOnlyModelViewSet (Klientlar uchun faqat ko'rish API)
# ==============================================================================
class MenuItemViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Klientlar uchun faqat o'qish (GET ro'yxat va GET bitta ob'ekt)
    imkonini beruvchi ReadOnlyModelViewSet.
    """
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = MenuItemSerializer
