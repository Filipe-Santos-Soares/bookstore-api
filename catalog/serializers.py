from rest_framework import serializers
from .models import Book, Category

class BookSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'description', 'price', 'stock', 'is_active', 'category', 'category_name', 'created_at']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']