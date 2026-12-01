from .serializers import CartSerializer, CartItemSerializer
from rest_framework import viewsets
from .models import Cart, CartItem
from rest_framework.permissions import IsAuthenticated

# Create your views here.
class CartViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = CartSerializer
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).prefetch_related('items__book')
