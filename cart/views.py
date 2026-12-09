from .serializers import CartSerializer, AddCartSerializer
from rest_framework import viewsets, status
from .models import Cart, CartItem
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

# Create your views here.
class CartViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = CartSerializer

    @action(detail=False, methods=['post'], url_path='add-item', url_name='add-item')
    def add_item(self, request):
        serializer = AddCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = serializer.validated_data['book']
        quantity = serializer.validated_data['quantity']

        cart, _ = Cart.objects.get_or_create(user=request.user)
        item = CartItem.objects.filter(cart=cart, book=book).first()

        current = item.quantity if item else 0
        new_quantity = current + quantity

        if new_quantity > book.stock:
            return Response(
                {'detail': 'Quantidade maior que o estoque disponível.'}, status=status.HTTP_400_BAD_REQUEST,
            )

        if item:
            item.quantity = new_quantity
            item.save()
        else:
            CartItem.objects.create(cart=cart, book=book, quantity=quantity)

        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).prefetch_related('items__book')
