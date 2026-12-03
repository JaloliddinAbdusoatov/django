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
    # 8-Hafta 4-topshiriq: Django built-in auth URL'lari (login, logout)
    path('accounts/', include('django.contrib.auth.urls')),
    # 12-Hafta 5-topshiriq: DRF API yo'llari (/api/restaurant/ va /api/restaurant/<id>/)
    path('api/', include(router.urls)),
    # DRF Browsable API uchun tizimga kirish/chiqish yo'li
    path('api-auth/', include('rest_framework.urls')),
    path('', include('restaurant.urls')),
]

# 11-Hafta 5-topshiriq: Ishlab chiqish (DEBUG) rejimida yuklangan media fayllarni brauzerda ko'rsatish
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
