from decimal import Decimal
from typing import cast
from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Kategoriya nomi")
    description = models.TextField(blank=True, verbose_name="Tavsif")

    objects = models.Manager()

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nomi")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE, 
        related_name='menu_items',
        verbose_name="Kategoriya"
    )
    # 11-Hafta 3-topshiriq: Asosiy modelga ImageField (nomi: image) qo'shish
    image = models.ImageField(
        upload_to='menu_images/',
        blank=True,
        null=True,
        verbose_name="Taom rasmi"
    )

    objects = models.Manager()

    def __str__(self):
        category_name = self.category.name if self.category else "Kategoriyasiz"
        return f"{self.name} ({category_name}) - {self.price} so'm"

    class Meta:
        verbose_name = "Menyu taomi"
        verbose_name_plural = "Menyu taomlari"


class ClientProfile(models.Model):
    """Klient profili (User bilan OneToOne bog'lanish)"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="Foydalanuvchi"
    )
    phone = models.CharField(max_length=30, blank=True, verbose_name="Telefon raqam")
    address = models.CharField(max_length=255, blank=True, verbose_name="Manzil")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")

    objects = models.Manager()

    class Meta:
        verbose_name = "Klient profili"
        verbose_name_plural = "Klient profillari"

    def __str__(self):
        return f"{self.user.username} profili"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_client_profile(sender, instance, created, **kwargs):
    """Yangi foydalanuvchi yaratilganda avtomatik ClientProfile ochish"""
    if created:
        ClientProfile.objects.get_or_create(user=instance)


class Wishlist(models.Model):
    """Klientning sevimli taomlari (Wishlist)"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wishlist_items',
        verbose_name="Klient"
    )
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE,
        related_name='wishlisted_by',
        verbose_name="Taom"
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqti")

    objects = models.Manager()

    class Meta:
        verbose_name = "Sevimli taom (Wishlist)"
        verbose_name_plural = "Sevimli taomlar (Wishlist)"
        constraints = [
            models.UniqueConstraint(fields=['user', 'menu_item'], name='unique_user_wishlist_item')
        ]

    def __str__(self):
        return f"{self.user.username} - {self.menu_item.name}"


class Order(models.Model):
    """Klient buyurtmasi"""
    STATUS_PENDING = 'pending'
    STATUS_PREPARING = 'preparing'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, "Kutilmoqda"),
        (STATUS_PREPARING, "Tayyorlanmoqda"),
        (STATUS_DELIVERED, "Yetkazildi"),
        (STATUS_CANCELLED, "Bekor qilindi"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="Klient"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="Holati"
    )
    phone = models.CharField(max_length=30, blank=True, verbose_name="Telefon raqam")
    delivery_address = models.CharField(max_length=255, blank=True, verbose_name="Yetkazib berish manzili")
    note = models.TextField(blank=True, verbose_name="Izoh")
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Umumiy summa"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Buyurtma vaqti")

    objects = models.Manager()

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ['-created_at']

    def __str__(self):
        return f"Buyurtma #{self.id} - {self.user.username} ({self.get_status_display()})"


class OrderItem(models.Model):
    """Buyurtma tarkibidagi taomlar"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Buyurtma"
    )
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE,
        related_name='order_items',
        verbose_name="Taom"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Miqdori")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")

    objects = models.Manager()

    class Meta:
        verbose_name = "Buyurtma taomi"
        verbose_name_plural = "Buyurtma taomlari"

    def __str__(self):
        return f"{self.menu_item.name} x {self.quantity}"

    @property
    def subtotal(self) -> Decimal:
        return cast(Decimal, self.price) * cast(int, self.quantity)