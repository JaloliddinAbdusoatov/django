from rest_framework import serializers
from .models import MenuItem, Category


class CategorySerializer(serializers.ModelSerializer):
    """
    Kategoriya modeli uchun serializer.
    """
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class MenuItemSerializer(serializers.ModelSerializer):
    """
    12-Hafta 4-topshiriq:
    Asosiy modelimiz (MenuItem) uchun ModelSerializer.
    Maydonlar: name, price, category (va id, image, category_name).
    """
    # Kategoriya nomini qulay o'qish uchun read_only maydon
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = MenuItem
        fields = ['id', 'name', 'price', 'category', 'category_name', 'image']
