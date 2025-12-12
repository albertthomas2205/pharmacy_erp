from django.urls import path
from .views import create_module,list_modules,update_module,deactivate_module,create_submodule,list_submodules,update_submodule,deactivate_submodule,create_functionality,list_functionalities,update_functionality,deactivate_functionality,delete_module

urlpatterns = [
    path('modules/create/', create_module, name='create_module'),
    path('modules/list/', list_modules, name='list_modules'),
    path('modules/update/<int:pk>/', update_module, name='update_module'),
    path('modules/deactivate/<int:pk>/', deactivate_module, name='deactivate_module'),
    path('modules/deactivate/<int:pk>/', delete_module, name='delete_module'),
    path('submodules/create/', create_submodule, name='create_submodule'),
    path('submodules/list/', list_submodules, name='list_submodules'),
    path('submodules/edit/<int:pk>/', update_submodule, name='update_submodule'),
    path('submodules/deactivate/<int:pk>/', deactivate_submodule, name='deactivate_submodule'),

    path('functionalities/create/', create_functionality, name='create_functionality'),
    path('functionalities/list/', list_functionalities, name='list_functionalities'),
    path('functionalities/update/<int:pk>/', update_functionality, name='update_functionality'),
    path('functionalities/deactivate/<int:pk>/', deactivate_functionality, name='deactivate_functionality'),
]