from django.urls import path
from .views import (create_division,list_divisions,update_division,deactivate_division,division_detail)

urlpatterns = [
    path('divisions/create/', create_division, name='create_division'),
    path('divisions/list/', list_divisions, name='list_divisions'),
    path('divisions/update/<int:pk>/', update_division, name='update_division'),
    path('divisions/deactivate/<int:pk>/', deactivate_division, name='deactivate_division'),
    path('divisions/detail/<int:pk>/', division_detail, name='division_detail'),

]