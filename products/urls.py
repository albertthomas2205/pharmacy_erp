from django.urls import path
from . import views

urlpatterns = [
    
    
    path("products/create-with-batch/", views.create_product_with_batch, name="create_product_with_batch"),  
    path('products/', views.list_products, name='list_products'),
    path('products/<int:product_id>/delete/', views.soft_delete_product, name='soft_delete_product'),
    path('products/<int:product_id>/reactivate/', views.reactivate_product, name='reactivate_product'),
    # path('products/', views.list_products, name='list_products'),
    # path('products/create/', views.create_product, name='create_product'),
    # path('products/<int:pk>/', views.get_product, name='get_product'),
    # path('products/<int:pk>/update/', views.update_product, name='update_product'),
    # path('products/<int:pk>/delete/', views.delete_product, name='delete_product'),
    
]