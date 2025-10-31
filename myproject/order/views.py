from rest_framework import generics, status
from rest_framework.response import Response
from .models import Order, OrderItem, Product
from .serializers import OrderSerializer
from django.db import transaction

class OrderCreateAPIView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def create(self, request, *args, **kwargs):
        
        items_data = request.data.pop('items', [])
        
        with transaction.atomic():
            order = Order.objects.create(user=request.user)
            total_price = 0
            for item_data in items_data:
                product_id = item_data.get('product_id')
                quantity = item_data.get('quantity')
                
                if not product_id or not quantity:
                    return Response({"detail": "Invalid item data provided."}, status=status.HTTP_400_BAD_REQUEST)
                
                try:
                    product = Product.objects.get(id=product_id)
                except Product.DoesNotExist:
                    return Response({"detail": f"Product with id {product_id} not found."}, status=status.HTTP_400_BAD_REQUEST)
                
                if product.stock < quantity:
                    return Response({"detail": f"Not enough stock for product {product.name}. Available: {product.stock}"}, status=status.HTTP_400_BAD_REQUEST)
                
                OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)
                product.stock -= quantity
                product.save()
                total_price += product.price * quantity
            
            # order.total_price = total_price
            # order.save()

            serializer = self.get_serializer(order)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

class OrderDetailAPIView(generics.RetrieveAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
