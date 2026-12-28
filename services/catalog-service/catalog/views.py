from django.core.cache import cache
from django.db import transaction
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .messaging.rabbitmq import publish_event
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class HealthCheckView(APIView):
    def get(self, request):
        return Response({"service": "CatalogService","status": "OK"})


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset=Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    
    def list(self, request, *args, **kwargs):
        cache_key = 'product_list'
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)
        
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        cache.set(cache_key, serializer.data)
        
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        response =  super().create(request, *args, **kwargs)
        cache.delete("product_list")
        if response.status_code == 201:
            
            with transaction.atomic():
                product = Product.objects.get(pk=response.data['id'])
                publish_event('product.created',{
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "slug":product.slug,
                "price": str(product.price),
                "stock": product.stock,
                
            })
        return response
    
    def update(self, request, *args, **kwargs):
            response =  super().update(request, *args, **kwargs)
            cache.delete("product_list")
            return response
    
    def partial_update(self, request, *args, **kwargs):
            response =  super().partial_update(request, *args, **kwargs)
            cache.delete("product_list")
            return response
    
    def destroy(self, request, *args, **kwargs):
            response =  super().destroy(request, *args, **kwargs)
            cache.delete("product_list")
            return response