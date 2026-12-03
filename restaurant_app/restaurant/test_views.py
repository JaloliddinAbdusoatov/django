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
