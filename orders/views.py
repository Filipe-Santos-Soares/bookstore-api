from .serializers import OrderSerializer
from rest_framework import viewsets
from .models import Order
from rest_framework.permissions import IsAuthenticated

# Create your views here.
class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated] 
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items__book').order_by('-created_at')
    