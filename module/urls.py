from django.urls import path
from .views import create_module,list_modules,update_module,deactivate_module

urlpatterns = [
    path('modules/create/', create_module, name='create_module'),
    path('modules/list/', list_modules, name='list_modules'),
    path('modules/update/<int:pk>/', update_module, name='update_module'),
    path('modules/deactivate/<int:pk>/', deactivate_module, name='deactivate_module'),
]