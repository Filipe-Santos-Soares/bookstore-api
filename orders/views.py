from catalog.models import Book
from .serializers import OrderSerializer
from rest_framework import viewsets, status
from .models import Order, OrderItem
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from cart.models import Cart
from django.db import transaction

# Create your views here.
class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated] 
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items__book').order_by('-created_at')

    @action(detail=False, methods=['post'], url_path='checkout', url_name='checkout')
    def checkout(self, request):
        cart = Cart.objects.filter(user=request.user).first()

        if not cart:
            return Response({'detail': 'Carrinho não encontrado.'}, status=status.HTTP_400_BAD_REQUEST)

        if not cart.items.exists():
            return Response({'detail': 'Carrinho vazio.'}, status=status.HTTP_400_BAD_REQUEST)

        items = cart.items.select_related('book')

        with transaction.atomic():
            items = list(cart.items.select_related('book').select_for_update(of=('self',)))
            cart_items = list(cart.items.all())
            book_ids = [i.book_id for i in cart_items]
            books = Book.objects.select_for_update().in_bulk(book_ids)

        total = 0
        for item in items:
            if not item.book.is_active:
                return Response({'detail': f'O livro "{item.book.title}" não está mais disponível.'}, status=status.HTTP_400_BAD_REQUEST)

            if item.quantity > item.book.stock:
                return Response({'detail': f'Quantidade solicitada para o livro "{item.book.title}" excede o estoque disponível.'}, status=status.HTTP_400_BAD_REQUEST)

            total += item.quantity * item.book.price

        return Response({'total': total})