from django import forms
from restaurant.models import MenuItem, Category, ClientProfile, Order


class MenuItemForm(forms.ModelForm):
    """
    6-Hafta 3-topshiriq & 7-Hafta:
    MenuItem modeliga mos forma klassi.
    Category endi alohida Category modeliga ForeignKey bo'lgani uchun,
    forma uni ModelChoiceField (dropdown <select>) ko'rinishida taqdim etadi.
    """
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        empty_label="-- Kategoriyani tanlang --",
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
        error_messages={
            'required': "Kategoriyani tanlash majburiy!",
        },
        label="Kategoriya"
    )

    class Meta:
        model = MenuItem
        fields = ['name', 'price', 'category', 'image']
        labels = {
            'name': "Taom nomi",
            'price': "Narxi",
            'category': "Kategoriya",
            'image': "Taom rasmi",
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: Osh (Palov), Manti, Shashlik...',
                'autocomplete': 'off',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: 45000.00',
                'step': '500',
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }
        error_messages = {
            'name': {
                'required': "Taom nomini kiritish majburiy!",
                'max_length': "Taom nomi 100 ta belgidan oshmasligi kerak!",
            },
            'price': {
                'required': "Taom narxini kiritish majburiy!",
                'invalid': "Narx uchun to'g'ri raqam kiriting!",
            },
            'category': {
                'required': "Kategoriyani tanlash majburiy!",
            },
        }

    def clean_name(self):
        """
        Taom nomini maxsus tekshirish (validatsiya).
        Nom kamida 2 ta harfdan iborat bo'lishi kerak.
        """
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 2:
            raise forms.ValidationError("Taom nomi kamida 2 ta belgidan iborat bo'lishi kerak!")
        return name

    def clean_price(self):
        """
        Narxni maxsus tekshirish (validatsiya).
        Narx 0 dan katta (musbat son) bo'lishi shart.
        """
        price = self.cleaned_data.get('price')
        if price is not None and price <= 0:
            raise forms.ValidationError("Taom narxi 0 dan katta (musbat) bo'lishi kerak!")
        return price


class ClientProfileForm(forms.ModelForm):
    """Klient o'z profil ma'lumotlarini tahrirlash formasi"""
    class Meta:
        model = ClientProfile
        fields = ['phone', 'address']
        labels = {
            'phone': "Telefon raqamingiz",
            'address': "Yetkazib berish manzilingiz",
        }
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+998 90 123 45 67',
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Shahar, tuman, ko\'cha, uy...',
            }),
        }


class OrderCreateForm(forms.Form):
    """Klient buyurtma berish formasi"""
    quantity = forms.IntegerField(
        min_value=1,
        max_value=50,
        initial=1,
        label="Miqdori",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
            'max': 50,
        }),
    )
    phone = forms.CharField(
        max_length=30,
        required=True,
        label="Telefon raqamingiz",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+998 90 123 45 67',
        }),
        error_messages={
            'required': "Buyurtma uchun telefon raqamini kiritish majburiy!",
        },
    )
    delivery_address = forms.CharField(
        max_length=255,
        required=True,
        label="Yetkazib berish manzili",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Shahar, tuman, ko\'cha, uy...',
        }),
        error_messages={
            'required': "Yetkazib berish manzilini kiritish majburiy!",
        },
    )
    note = forms.CharField(
        required=False,
        label="Qo'shimcha izoh",
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Masalan: achchiq bo\'lmasin, 18:00 da yetkazing...',
        }),
    )

