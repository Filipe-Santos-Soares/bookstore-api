from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from catalog.models import Category, Book
from cart.models import Cart, CartItem
from .models import Order

# Create your tests here.
User = get_user_model()

class CheckoutTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ana', password='123')
        self.category = Category.objects.create(name='Tecnologia', slug='tecnologia')
        self.book = Book.objects.create(title='Livro Ativo', author='Autor', description='x', price='10.00', stock=5, category=self.category,)
        self.cart = Cart.objects.create(user=self.user)
        self.cart_item = CartItem.objects.create(cart=self.cart, book=self.book, quantity=2)

    def test_checkout_success(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/orders/checkout/')
        self.assertEqual(response.status_code, 201)  
        self.assertEqual(response.data['total'], '20.00')
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 3)
        self.assertEqual(self.cart.items.count(), 0)
        self.assertEqual(Order.objects.count(), 1)

    def test_checkout_insufficient_stock(self):
        self.cart_item.quantity = 10
        self.cart_item.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/orders/checkout/')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 5)
        self.assertEqual(self.cart.items.count(), 1)

    def test_cart_empty_checkout(self):
        self.cart.items.all().delete()
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/orders/checkout/')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_without_authentication(self):
        response = self.client.post('/api/orders/checkout/')
        self.assertEqual(response.status_code, 401)
        self.assertEqual(Order.objects.count(), 0)

    def test_user_cannot_see_other_users_orders(self):
        other_user = User.objects.create_user(username='bia', password='123')
        Order.objects.create(user=other_user, total='10.00')

        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)