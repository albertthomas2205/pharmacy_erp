from django.urls import path
from products.consumers import ProductConsumer

websocket_urlpatterns = [
    path("ws/products/", ProductConsumer.as_asgi()),
]
