import io
import shutil
import tempfile
from contextlib import redirect_stdout
from decimal import Decimal
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import models
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.contrib import admin
from django.contrib.auth.models import User
from restaurant.models import Category, MenuItem, ClientProfile, Wishlist, Order, OrderItem
from restaurant.forms import MenuItemForm
from restaurant.serializers import MenuItemSerializer
from restaurant.views import MenuItemViewSet
from restaurant.middleware import RequestTimingMiddleware


class MenuItemViewTests(TestCase):
    def setUp(self):
        # 8-Hafta: Test foydalanuvchisini yaratish
        self.user = User.objects.create_user(
            username='testuser',
            password='testparol123'
        )

        # 7-Hafta: Bog'liq Category model ob'ektlarini yaratamiz
        self.cat_milliy = Category.objects.create(
            name="Milliy taomlar",
            description="O'zbek milliy tansiq taomlari"
        )
        self.cat_pishiriq = Category.objects.create(
            name="Pishiriqlar",
            description="Tandir somsa va tandir nonlari"
        )

        # Asosiy modelimiz MenuItem ForeignKey orqali Category ga bog'lanadi
        self.item1 = MenuItem.objects.create(
            name="Osh (Palov)",
            price=Decimal('45000.00'),
            category=self.cat_milliy
        )
        self.item2 = MenuItem.objects.create(
            name="Tandir Somsa",
            price=Decimal('12000.00'),
            category=self.cat_pishiriq
        )

    # ==============================================================================
    # 7-Hafta testlari: Model bog'lanishlari, __str__ metodlari va select_related()
    # ==============================================================================
    def test_week7_category_model_and_str(self):
        """7-Hafta 3 va 4-topshiriq: Category modeli va uning __str__ metodini tekshirish"""
        self.assertEqual(str(self.cat_milliy), "Milliy taomlar")
        self.assertEqual(str(self.cat_pishiriq), "Pishiriqlar")

    def test_week7_menu_item_model_and_str(self):
        """7-Hafta 4-topshiriq: MenuItem modelining __str__ metodini tekshirish"""
        expected_str = f"Osh (Palov) (Milliy taomlar) - {self.item1.price} so'm"
        self.assertEqual(str(self.item1), expected_str)

    def test_week7_foreign_key_relationship(self):
        """7-Hafta 3-topshiriq: ForeignKey bog'lanishi va related_name='menu_items' ishlashi"""
        self.assertEqual(self.item1.category, self.cat_milliy)
        self.assertIn(self.item1, self.cat_milliy.menu_items.all())
        self.assertIn(self.item2, self.cat_pishiriq.menu_items.all())

    def test_week7_select_related_fbv_optimization(self):
        """
        7-Hafta 5-topshiriq: select_related('category') orqali FBV da
        N+1 muammosi bo'lmasdan 1 ta SQL query orqali kategoriya nomini yuklash
        """
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')
        # Bog'liq model nomlari shablonda ko'ringanini tekshirish
        self.assertContains(response, "Milliy taomlar")
        self.assertContains(response, "Pishiriqlar")

        # N+1 muammosini tekshirish: select_related bo'lsa barcha taomlar va ularning
        # kategoriyalari faqat 1 ta SQL JOIN so'rovi bilan olinadi!
        with self.assertNumQueries(1):
            items = list(MenuItem.objects.select_related('category').all())
            for item in items:
                _ = item.category.name  # Qo'shimcha SQL so'rov bo'lmasligi kerak

    def test_week7_select_related_cbv_optimization(self):
        """7-Hafta 5-topshiriq: Class-Based View da select_related('category') ishlashi"""
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_cbv'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')
        self.assertContains(response, "Milliy taomlar")
        self.assertContains(response, "Pishiriqlar")

    def test_week7_admin_registration(self):
        """Admin panelda modellar ro'yxatdan o'tganligini tekshirish"""
        self.assertIn('django.contrib.admin', settings.INSTALLED_APPS)
        self.assertTrue(admin.site.is_registered(Category))
        self.assertTrue(admin.site.is_registered(MenuItem))
        self.assertTrue(admin.site.is_registered(ClientProfile))
        self.assertTrue(admin.site.is_registered(Wishlist))
        self.assertTrue(admin.site.is_registered(Order))

        # Rasmsiz taom uchun image_tag() xato bermasligini tekshirish
        menu_admin = admin.site._registry[MenuItem]
        self.assertIn("Rasm yo&#x27;q", str(menu_admin.image_tag(self.item1)))

    # ==============================================================================
    # 4-Hafta testlari
    # ==============================================================================
    def test_fbv_view(self):
        """4-Hafta: Function-Based View tekshiruvi"""
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_fbv'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')
        self.assertContains(response, "Osh (Palov)")
        self.assertContains(response, "Tandir Somsa")

    def test_cbv_view(self):
        """4-Hafta: Class-Based View (ListView) tekshiruvi"""
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_cbv'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')
        self.assertContains(response, "Osh (Palov)")
        self.assertContains(response, "Tandir Somsa")

    # ==============================================================================
    # 5-Hafta testlari
    # ==============================================================================
    def test_week5_menu_list_url(self):
        """5-Hafta 3-topshiriq: Ro'yxat sahifasi uchun oddiy URL pattern (/menu/)"""
        self.client.login(username='testuser', password='testparol123')
        url = reverse('restaurant:menu_list')
        self.assertEqual(url, '/menu/')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')

    def test_week5_menu_detail_dynamic_url(self):
        """5-Hafta 4-topshiriq: <int:id> path converter ishlatilgan dinamik URL"""
        detail_url = reverse('restaurant:menu_detail', kwargs={'id': self.item1.id})
        self.assertEqual(detail_url, f'/menu/{self.item1.id}/')
        
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_detail.html')
        self.assertContains(response, "Osh (Palov)")
        self.assertContains(response, "Milliy taomlar")
        self.assertContains(response, "45000")

    def test_week5_url_tag_in_list_template(self):
        """5-Hafta 5-topshiriq: Ro'yxat shablonida {% url %} orqali detail sahifasiga havola"""
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_list'))
        expected_link_1 = reverse('restaurant:menu_detail', kwargs={'id': self.item1.id})
        expected_link_2 = reverse('restaurant:menu_detail', kwargs={'id': self.item2.id})
        self.assertContains(response, expected_link_1)
        self.assertContains(response, expected_link_2)

    def test_week5_detail_404_for_nonexistent_item(self):
        """Mavjud bo'lmagan id berilganda get_object_or_404 ishlashi"""
        response = self.client.get('/menu/99999/')
        self.assertEqual(response.status_code, 404)

    # ==============================================================================
    # 6-Hafta testlari (Django Formalar)
    # ==============================================================================
    def test_week6_form_valid_data(self):
        """6-Hafta 3-topshiriq: To'g'ri ma'lumotlar bilan forma is_valid() True qaytarishi"""
        form_data = {
            'name': 'Manti',
            'price': '35000.00',
            'category': self.cat_milliy.id
        }
        form = MenuItemForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_week6_form_blank_data_invalid(self):
        """6-Hafta 3-topshiriq: Bo'sh yuborilganda forma xatolik qaytarishi"""
        form = MenuItemForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
        self.assertIn('price', form.errors)
        self.assertIn('category', form.errors)

    def test_week6_form_negative_price_validation(self):
        """6-Hafta 3-topshiriq: clean_price narx 0 yoki manfiy bo'lganda ValidationError berishi"""
        form_data = {
            'name': 'Lag\'mon',
            'price': '-5000',
            'category': self.cat_milliy.id
        }
        form = MenuItemForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('price', form.errors)
        self.assertIn("0 dan katta", form.errors['price'][0])

    def test_week6_form_short_name_validation(self):
        """6-Hafta 3-topshiriq: clean_name kamida 2 ta belgi talab qilishi"""
        form_data = {
            'name': 'A',
            'price': '25000',
            'category': self.cat_milliy.id
        }
        form = MenuItemForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
        self.assertIn("kamida 2 ta", form.errors['name'][0])

    def test_client_cannot_access_menu_create_routes(self):
        """Klientlar taom qo'shish sahifalariga kira olmasligini tekshirish"""
        self.client.login(username='testuser', password='testparol123')
        self.assertEqual(self.client.get('/menu/add/').status_code, 404)
        self.assertEqual(self.client.get('/menu/add/cbv/').status_code, 404)

    # ==============================================================================
    # 8-Hafta testlari: Django Authentication (Autentifikatsiya)
    # ==============================================================================

    # --- 8-Hafta 3-topshiriq: Ro'yxatdan o'tish (UserCreationForm) ---
    def test_week8_register_page_loads(self):
        """8-Hafta 3-topshiriq: Ro'yxatdan o'tish sahifasi GET orqali ochilishi"""
        url = reverse('restaurant:register')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/register.html')
        self.assertContains(response, "Ro'yxatdan")

    def test_week8_register_valid_user(self):
        """8-Hafta 3-topshiriq: To'g'ri ma'lumot bilan yangi foydalanuvchi ro'yxatdan o'tishi"""
        url = reverse('restaurant:register')
        post_data = {
            'username': 'yangi_user',
            'password1': 'kuchliParol123!',
            'password2': 'kuchliParol123!',
        }
        response = self.client.post(url, data=post_data, follow=True)
        # Yangi foydalanuvchi yaratilganini tekshirish
        self.assertTrue(User.objects.filter(username='yangi_user').exists())
        # Muvaffaqiyatli ro'yxatdan so'ng menu sahifasiga yo'naltirilganini tekshirish
        self.assertRedirects(response, reverse('restaurant:menu_list'))

    def test_week8_register_invalid_password_mismatch(self):
        """8-Hafta 3-topshiriq: Parollar mos kelmasa ro'yxatdan o'tmaydi"""
        url = reverse('restaurant:register')
        post_data = {
            'username': 'xato_user',
            'password1': 'parol123!',
            'password2': 'boshqa_parol!',
        }
        response = self.client.post(url, data=post_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='xato_user').exists())

    # --- 8-Hafta 4-topshiriq: Login va Logout ---
    def test_week8_login_page_loads(self):
        """8-Hafta 4-topshiriq: Login sahifasi GET orqali ochilishi"""
        url = reverse('login')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/login.html')
        self.assertContains(response, "Tizimga")

    def test_week8_login_valid_credentials(self):
        """8-Hafta 4-topshiriq: To'g'ri login/parol bilan tizimga kirish"""
        url = reverse('login')
        post_data = {
            'username': 'testuser',
            'password': 'testparol123',
        }
        response = self.client.post(url, data=post_data, follow=True)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertRedirects(response, '/menu/')

    def test_week8_login_invalid_credentials(self):
        """8-Hafta 4-topshiriq: Noto'g'ri parol bilan tizimga kira olmaslik"""
        url = reverse('login')
        post_data = {
            'username': 'testuser',
            'password': 'xato_parol',
        }
        response = self.client.post(url, data=post_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_week8_logout(self):
        """8-Hafta 4-topshiriq: Tizimdan chiqish (Logout) POST orqali ishlashi"""
        self.client.login(username='testuser', password='testparol123')
        url = reverse('logout')
        response = self.client.post(url, follow=True)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertRedirects(response, '/accounts/login/')

    # --- 8-Hafta 5-topshiriq: @login_required bilan sahifani himoyalash ---
    def test_week8_menu_list_requires_login(self):
        """8-Hafta 5-topshiriq: Login qilmagan foydalanuvchi /menu/ sahifasini ko'ra olmasligi"""
        self.client.logout()
        url = reverse('restaurant:menu_list')
        response = self.client.get(url)
        # Login qilmagan foydalanuvchi login sahifasiga yo'naltirilishi kerak
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_week8_menu_cbv_requires_login(self):
        """8-Hafta 5-topshiriq: Login qilmagan foydalanuvchi /cbv/ ro'yxat sahifasini ham ko'ra olmasligi"""
        self.client.logout()
        url = reverse('restaurant:menu_cbv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_week8_menu_list_accessible_after_login(self):
        """8-Hafta 5-topshiriq: Login qilgan foydalanuvchi /menu/ sahifasini ko'ra olishi"""
        self.client.login(username='testuser', password='testparol123')
        url = reverse('restaurant:menu_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'restaurant/menu_list.html')
        self.assertContains(response, "Osh (Palov)")
        # Foydalanuvchi nomi va POST logout formasi sahifada ko'rinishi
        self.assertContains(response, "testuser")
        self.assertContains(response, f'action="{reverse("logout")}"')

    # ==============================================================================
    # 9-Hafta testlari: Django Middleware
    # ==============================================================================
    def test_week9_custom_middleware_registered(self):
        """9-Hafta 5-topshiriq: RequestTimingMiddleware settings.MIDDLEWARE ga ulanganligi"""
        self.assertIn(
            'restaurant.middleware.RequestTimingMiddleware',
            settings.MIDDLEWARE,
        )

    def test_week9_middleware_unit_prints_path_and_time(self):
        """9-Hafta 4-topshiriq: Middleware request.path va bajarilish vaqtini konsolga chiqarishi"""
        factory = RequestFactory()
        request = factory.get('/menu/')

        def dummy_get_response(req):
            return HttpResponse("OK", status=200)

        middleware = RequestTimingMiddleware(dummy_get_response)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            response = middleware(request)

        output = buffer.getvalue()
        self.assertEqual(response.status_code, 200)
        self.assertIn('/menu/', output)
        self.assertIn('Bajarilish vaqti:', output)
        self.assertIn('ms', output)

    def test_week9_middleware_integration_multiple_pages(self):
        """9-Hafta 5-topshiriq: Bir necha sahifalar ochilganda terminalga log chiqishi"""
        self.client.login(username='testuser', password='testparol123')
        paths = [
            reverse('restaurant:menu_list'),
            reverse('restaurant:menu_cbv'),
            reverse('restaurant:menu_detail', kwargs={'id': self.item1.id}),
            reverse('restaurant:register'),
            reverse('login'),
        ]

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            for path in paths:
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

        output = buffer.getvalue()
        for path in paths:
            self.assertIn(path, output)
        self.assertEqual(output.count('Bajarilish vaqti:'), len(paths))

    # ==============================================================================
    # 10-Hafta testlari: Django Static Files
    # ==============================================================================
    def test_week10_static_settings_configured(self):
        """10-Hafta 3-topshiriq: settings.py da STATIC_URL va STATICFILES_DIRS sozlanganligi"""
        self.assertEqual(settings.STATIC_URL, '/static/')
        expected_static_dir = settings.BASE_DIR / 'static'
        self.assertIn(expected_static_dir, settings.STATICFILES_DIRS)
        self.assertTrue(expected_static_dir.is_dir())

    def test_week10_static_files_exist_via_finders(self):
        """10-Hafta 4 va 5-topshiriq: static/ papkadagi rasm, video, logo va CSS fayllar topilishi"""
        required_files = [
            'css/style.css',
            'images/profile.png',
            'images/jdu_logo.svg',
            'videos/intro.mp4',
        ]
        for rel_path in required_files:
            found = finders.find(rel_path)
            self.assertIsNotNone(found, f"Static fayl topilmadi: {rel_path}")

    def test_week10_menu_list_renders_static_assets(self):
        """10-Hafta 4 va 5-topshiriq: menu_list sahifasida CSS, <img> va <video> chiqishi"""
        self.client.login(username='testuser', password='testparol123')
        response = self.client.get(reverse('restaurant:menu_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/css/style.css')
        self.assertContains(response, '/static/images/profile.png')
        self.assertContains(response, '/static/images/jdu_logo.svg')
        self.assertContains(response, '<video')
        self.assertContains(response, '/static/videos/intro.mp4')

    def test_week10_other_templates_load_static_css(self):
        """10-Hafta 5-topshiriq: Barcha shablonlarga static CSS va JDU logotipi ulanganligi"""
        self.client.login(username='testuser', password='testparol123')
        urls = [
            reverse('restaurant:menu_detail', kwargs={'id': self.item1.id}),
            reverse('restaurant:register'),
            reverse('login'),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, '/static/css/style.css')
            self.assertContains(response, '/static/images/jdu_logo.svg')

    # ==============================================================================
    # 11-Hafta testlari: Django File Uploads
    # ==============================================================================
    def test_week11_media_settings_configured(self):
        """11-Hafta 2 va 5-topshiriq: settings.py da MEDIA_URL va MEDIA_ROOT sozlanganligi"""
        self.assertEqual(settings.MEDIA_URL, '/media/')
        expected_media_root = settings.BASE_DIR / 'media'
        self.assertEqual(settings.MEDIA_ROOT, expected_media_root)

    def test_week11_menuitem_model_image_field(self):
        """11-Hafta 3-topshiriq: MenuItem modelida ImageField (nomi: image) mavjudligi"""
        image_field = MenuItem._meta.get_field('image')
        self.assertIsInstance(image_field, models.ImageField)
        self.assertEqual(image_field.upload_to, 'menu_images/')
        self.assertTrue(image_field.blank)
        self.assertTrue(image_field.null)

    def test_week11_menuitem_form_has_image_field(self):
        """11-Hafta 4-topshiriq: MenuItemForm da image maydoni va ClearableFileInput vidjeti"""
        form = MenuItemForm()
        self.assertIn('image', form.fields)
        self.assertEqual(form.fields['image'].label, "Taom rasmi")

    def test_week11_file_display_in_client_views(self):
        """11-Hafta 5-topshiriq: taom rasmi ro'yxat va detal sahifalarida chiqishi"""
        temp_media = tempfile.mkdtemp()
        try:
            with self.settings(MEDIA_ROOT=temp_media):
                small_gif = (
                    b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00'
                    b'\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00'
                    b'\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02'
                    b'\x44\x01\x00\x3b'
                )
                uploaded_image = SimpleUploadedFile(
                    'test_dish.gif',
                    small_gif,
                    content_type='image/gif'
                )
                created_item = MenuItem.objects.create(
                    name='Lag\'mon',
                    price=Decimal('35000.00'),
                    category=self.cat_milliy,
                    image=uploaded_image,
                )
                self.assertTrue(bool(created_item.image))
                self.assertTrue(created_item.image.name.startswith('menu_images/test_dish'))
                self.assertEqual(created_item.image.url, f'/media/{created_item.image.name}')

                # Ro'yxat sahifasida rasm chiqishi
                self.client.login(username='testuser', password='testparol123')
                list_response = self.client.get(reverse('restaurant:menu_list'))
                self.assertContains(list_response, created_item.image.url)

                # Detal sahifasida rasm chiqishi
                detail_response = self.client.get(reverse('restaurant:menu_detail', kwargs={'id': created_item.id}))
                self.assertContains(detail_response, created_item.image.url)
        finally:
            shutil.rmtree(temp_media, ignore_errors=True)

    # ==============================================================================
    # 12-Hafta Uy Vazifasi: Django REST Framework (DRF) Testlari
    # ==============================================================================
    def test_week12_drf_installed_in_settings(self):
        """12-Hafta 3-topshiriq: 'rest_framework' INSTALLED_APPS ro'yxatida borligini tekshirish"""
        self.assertIn('rest_framework', settings.INSTALLED_APPS)

    def test_week12_menuitem_serializer_fields(self):
        """12-Hafta 4-topshiriq: MenuItemSerializer maydonlari va validatsiyasini tekshirish"""
        serializer = MenuItemSerializer(instance=self.item1)
        data = serializer.data
        self.assertEqual(data['id'], self.item1.id)
        self.assertEqual(data['name'], "Osh (Palov)")
        self.assertEqual(data['price'], "45000.00")
        self.assertEqual(data['category'], self.cat_milliy.id)
        self.assertEqual(data['category_name'], "Milliy taomlar")

    def test_week12_api_list_menu_items(self):
        """12-Hafta 5-topshiriq: GET /api/restaurant/ ro'yxat endpointi 200 qaytarishi va ro'yxat berishi"""
        response = self.client.get('/api/restaurant/')
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertIsInstance(json_data, list)
        self.assertEqual(len(json_data), 2)
        names = [item['name'] for item in json_data]
        self.assertIn("Osh (Palov)", names)
        self.assertIn("Tandir Somsa", names)

    def test_week12_api_detail_menu_item(self):
        """12-Hafta 5-topshiriq: GET /api/restaurant/<id>/ bitta obyektni 200 bilan qaytarishi"""
        response = self.client.get(f'/api/restaurant/{self.item1.id}/')
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertEqual(json_data['id'], self.item1.id)
        self.assertEqual(json_data['name'], "Osh (Palov)")
        self.assertEqual(json_data['price'], "45000.00")
        self.assertEqual(json_data['category'], self.cat_milliy.id)

    def test_week12_api_readonly_for_clients(self):
        """API faqat o'qish (ReadOnly) rejimida ekanligini tekshirish: POST/PATCH/DELETE taqiqlangan"""
        post_data = {
            'name': 'Shashlik',
            'price': '25000.00',
            'category': self.cat_milliy.id,
        }
        self.assertEqual(
            self.client.post('/api/restaurant/', data=post_data, content_type='application/json').status_code,
            405
        )
        self.assertEqual(
            self.client.patch(
                f'/api/restaurant/{self.item1.id}/',
                data={'price': '50000.00'},
                content_type='application/json'
            ).status_code,
            405
        )
        self.assertEqual(
            self.client.delete(f'/api/restaurant/{self.item2.id}/').status_code,
            405
        )

    # ==============================================================================
    # Klient profili (OneToOne), Wishlist va Buyurtma berish testlari
    # ==============================================================================
    def test_client_profile_auto_created_and_editable(self):
        """Yangi klient uchun OneToOne ClientProfile avtomatik yaratilishi va tahrirlanishi"""
        self.assertTrue(ClientProfile.objects.filter(user=self.user).exists())
        self.client.login(username='testuser', password='testparol123')
        url = reverse('restaurant:client_profile')
        get_resp = self.client.get(url)
        self.assertEqual(get_resp.status_code, 200)

        post_resp = self.client.post(url, data={
            'phone': '+998901234567',
            'address': 'Toshkent sh., Chilonzor',
        }, follow=True)
        self.assertEqual(post_resp.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.phone, '+998901234567')
        self.assertEqual(self.user.profile.address, 'Toshkent sh., Chilonzor')

    def test_client_wishlist_toggle_and_list(self):
        """Klient taomni wishlistga qo'shishi va olib tashlashi"""
        self.client.login(username='testuser', password='testparol123')
        toggle_url = reverse('restaurant:wishlist_toggle', kwargs={'id': self.item1.id})

        # Qo'shish
        self.client.post(toggle_url)
        self.assertTrue(Wishlist.objects.filter(user=self.user, menu_item=self.item1).exists())

        list_resp = self.client.get(reverse('restaurant:wishlist_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, "Osh (Palov)")

        # Olib tashlash
        self.client.post(toggle_url)
        self.assertFalse(Wishlist.objects.filter(user=self.user, menu_item=self.item1).exists())

    def test_client_order_create_and_isolation(self):
        """Klient buyurtma berishi va faqat o'z buyurtmalarini ko'ra olishi"""
        other_user = User.objects.create_user(username='boshqa_klient', password='parol12345')
        other_order = Order.objects.create(
            user=other_user,
            phone='+998991112233',
            delivery_address='Samarqand',
            total_price=Decimal('12000.00'),
        )

        self.client.login(username='testuser', password='testparol123')
        order_url = reverse('restaurant:order_create', kwargs={'id': self.item1.id})
        resp = self.client.post(order_url, data={
            'quantity': 2,
            'phone': '+998901234567',
            'delivery_address': 'Toshkent, Yunusobod',
            'note': 'Tezroq',
        }, follow=True)
        self.assertRedirects(resp, reverse('restaurant:order_list'))
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)
        created_order = Order.objects.get(user=self.user)
        self.assertEqual(created_order.total_price, Decimal('90000.00'))
        self.assertEqual(OrderItem.objects.get(order=created_order).quantity, 2)

        # Boshqa klientning buyurtmasi ko'rinmasligi kerak
        self.assertNotContains(resp, f"Buyurtma #{other_order.id}")

