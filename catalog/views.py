from .serializers import BookSerializer, CategorySerializer
from rest_framework import viewsets
from .models import Book, Category
# Create your views here.

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BookSerializer
    queryset = Book.objects.filter(is_active=True)

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer
    queryset = Category.objects.all()