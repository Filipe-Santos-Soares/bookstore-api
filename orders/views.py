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

        with transaction.atomic():
            cart_items = list(cart.items.all())
            book_ids = [i.book_id for i in cart_items]
            books = Book.objects.select_for_update().in_bulk(book_ids)

            total = 0
            for item in cart_items:
                book = books[item.book_id]

                if not book.is_active:
                    return Response({'detail': f'O livro "{book.title}" não está mais disponível.'}, status=status.HTTP_400_BAD_REQUEST)

                if item.quantity > book.stock:
                    return Response({'detail': f'Quantidade solicitada para o livro "{book.title}" excede o estoque disponível.'}, status=status.HTTP_400_BAD_REQUEST)

                total += item.quantity * book.price

            order = Order.objects.create(user=request.user, total=total) 

            for item in cart_items:
                book = books[item.book_id]
                OrderItem.objects.create(order=order, book=book, quantity=item.quantity, unit_price=book.price)
                book.stock -= item.quantity
                book.save()

            cart.items.all().delete()

            return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)