from django.contrib import admin
from django.utils.html import format_html
from restaurant.models import Category, MenuItem, ClientProfile, Wishlist, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')  # type: ignore
    search_fields = ('name',)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'image_tag', 'name', 'price', 'category')  # type: ignore
    search_fields = ('name', 'category__name')
    list_filter = ('category',)

    @admin.display(description="Taom rasmi")
    def image_tag(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 45px; height: 45px; object-fit: cover; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.2);" />',
                obj.image.url
            )
        return format_html('<span style="color: #94a3b8; font-size: 0.85rem;">{}</span>', "Rasm yo'q")


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'address', 'created_at')  # type: ignore
    search_fields = ('user__username', 'phone', 'address')


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'menu_item', 'added_at')  # type: ignore
    search_fields = ('user__username', 'menu_item__name')
    list_filter = ('added_at',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'total_price', 'phone', 'created_at')  # type: ignore
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'phone', 'delivery_address')
    inlines = [OrderItemInline]
