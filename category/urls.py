from django.urls import path
from .views import (
    create_department, list_departments, update_department, department_detail, deactivate_department, create_class,
      list_classes, update_class, class_detail, deactivate_class,create_subclass,list_subclasses,update_subclass,deactivate_subclass,
      subclass_detail
    )

urlpatterns = [
    path('departments/create/', create_department, name='create_department'),
    path('departments/list/', list_departments, name='list_departments'),
    path('departments/update/<int:pk>/', update_department, name='update_department'),
    path('departments/detail/<int:pk>/', department_detail, name='department_detail'),
    path('departments/deactivate/<int:pk>/', deactivate_department, name='deactivate_department'),

    path('classes/create/', create_class, name='create_class'),
    path('classes/list/', list_classes, name='list_classes'),
    path('classes/update/<int:pk>/', update_class, name='update_class'),
    path('classes/detail/<int:pk>/', class_detail, name='class_detail'),
    path('classes/deactivate/<int:pk>/', deactivate_class, name='deactivate_class'),

    path('subclasses/create/',create_subclass, name='create_subclass'),
    path('subclasses/list/', list_subclasses, name='list_subclasses'),
    path('subclasses/update/<int:pk>/', update_subclass, name='update_subclass'),
    path('subclasses/deactivate/<int:pk>/', deactivate_subclass, name='deactivate_subclass'),
    path('subclasses/detail/<int:pk>/', subclass_detail, name='subclass_detail'),
]
