from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from catalog.models import Category, Book
from cart.models import CartItem

# Create your tests here.
User = get_user_model()

class AddToCartTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ana', password='123')
        self.category = Category.objects.create(name='Tecnologia', slug='tecnologia')
        self.book = Book.objects.create(title='Livro Ativo', author='Autor', description='x', price='10.00', stock=5, category=self.category)

    def test_add_new_item(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/cart/add-item/', {'book': self.book.id, 'quantity': 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['items']), 1)
        self.assertEqual(response.data['items'][0]['quantity'], 2)

    def test_add_more_than_stock(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/cart/add-item/', {'book': self.book.id, 'quantity': 10})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_add_without_authentication(self):
        response = self.client.post('/api/cart/add-item/', {'book': self.book.id, 'quantity': 1})
        self.assertEqual(response.status_code, 401)
        self.assertEqual(CartItem.objects.count(), 0)