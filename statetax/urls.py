from django.urls import path
from .views import (create_state_tax_category,list_state_tax_categories,update_state_tax_category,deactivate_state_tax_category,state_tax_category_detail,
                    create_store,list_stores,update_store,deactivate_store,store_detail,create_supplier,list_suppliers,update_supplier,deactivate_supplier,
                    supplier_detail)

urlpatterns = [
    path('state-tax-categories/create/', create_state_tax_category, name='create_state_tax_category'),
    path('state-tax-categories/list/', list_state_tax_categories, name='list_state_tax_categories'),
    path('state-tax-category/update/<int:pk>/', update_state_tax_category, name='update_state_tax_category'),
    path('state-tax-category/deactivate/<int:pk>/', deactivate_state_tax_category, name='deactivate_state_tax_category'),
    path('state-tax-category/detail/<int:pk>/', state_tax_category_detail, name='state_tax_category_detail'),

    path('stores/create/', create_store, name='create_store'),
    path('stores/list/', list_stores, name='list_stores'),
    path('stores/update/<int:pk>/', update_store, name='update_store'),
    path('stores/deactivate/<int:pk>/', deactivate_store, name='deactivate_store'),
    path('stores/detail/<int:pk>/', store_detail, name='store-detail'),

    path('suppliers/create/', create_supplier, name='create_supplier'),
    path('suppliers/list/', list_suppliers, name='list_suppliers'),
    path('suppliers/update/<int:pk>/', update_supplier, name='update_supplier'),
    path('supplier/deactivate/<int:pk>/', deactivate_supplier, name='deactivate_supplier'),
    path('supplier/detail/<int:pk>/', supplier_detail, name='supplier_detail'),




]