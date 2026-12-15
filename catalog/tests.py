from rest_framework.test import APITestCase
from .models import Category, Book
# Create your tests here.

class BookListTestCase(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Tecnologia', slug='tecnologia')
        Book.objects.create(title='Livro Ativo', author='Autor', description='x', price='10.00', stock=5, category=self.category)

        Book.objects.create(title='Livro Inativo', author='Autor', description='x', price='10.00', stock=5, category=self.category, is_active=False)

    def test_list_returns_only_active_books(self):
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Livro Ativo')

    def test_cannot_create_book(self):
        data = {
            'title': 'Novo Livro',
            'author': 'Autor',
            'description': 'Descrição',
            'price': '15.00',
            'stock': 10,
            'category': self.category.id
        }
        response = self.client.post('/api/books/', data)
        self.assertEqual(response.status_code, 405)  
        self.assertEqual(Book.objects.count(), 2)