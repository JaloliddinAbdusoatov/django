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
