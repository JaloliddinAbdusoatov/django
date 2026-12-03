from django.urls import path
from .views import (
    menu_item_list_fbv,
    MenuItemListView,
    menu_item_detail,
    MenuItemDetailView,
    register_view,
    client_profile_view,
    wishlist_list_view,
    wishlist_toggle_view,
    order_create_view,
    order_list_view,
)

app_name = 'restaurant'

urlpatterns = [
    # Bosh sahifa (Default)
    path('', menu_item_list_fbv, name='menu_home'),

    # Ro'yxat sahifasi
    path('menu/', menu_item_list_fbv, name='menu_list'),

    # Dinamik URL pattern (bitta taom uchun)
    path('menu/<int:id>/', menu_item_detail, name='menu_detail'),

    # FBV va CBV ro'yxat yo'llari
    path('fbv/', menu_item_list_fbv, name='menu_fbv'),
    path('cbv/', MenuItemListView.as_view(), name='menu_cbv'),
    path('cbv/<int:id>/', MenuItemDetailView.as_view(), name='menu_detail_cbv'),

    # Ro'yxatdan o'tish
    path('register/', register_view, name='register'),

    # Klient profili, Wishlist va Buyurtmalar
    path('profile/', client_profile_view, name='client_profile'),
    path('wishlist/', wishlist_list_view, name='wishlist_list'),
    path('wishlist/toggle/<int:id>/', wishlist_toggle_view, name='wishlist_toggle'),
    path('orders/', order_list_view, name='order_list'),
    path('orders/create/<int:id>/', order_create_view, name='order_create'),
]
