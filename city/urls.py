from django.urls import path
from .views import (create_state,list_states,update_state,deactivate_state,state_detail,create_city,list_cities,update_city,deactivate_city,
                    city_detail,create_area,list_areas,update_area,deactivate_area,area_detail)
urlpatterns = [
    path('states/create/', create_state, name='create_state'),
    path('states/list/', list_states, name='list_states'),
    path('states/update/<int:pk>/', update_state, name='update_state'),
    path('states/deactivate/<int:pk>/', deactivate_state, name='deactivate_state'),
    path('states/detail/<int:pk>/', state_detail, name='state_detail'),


    path('cities/create/', create_city, name='create_city'),
    path('cities/list/', list_cities, name='list_cities'),
    path('cities/update/<int:pk>/', update_city, name='update_city'),
    path('cities/deactivate/<int:pk>/', deactivate_city, name='deactivate_city'),
    path('cities/detail/<int:pk>/', city_detail, name='city_detail'),


    path('areas/create/', create_area, name='create_area'),
    path('areas/list/', list_areas, name='list_areas'),
    path('areas/update/<int:pk>/', update_area, name='update_area'),
    path('areas/deactivate/<int:pk>/', deactivate_area, name='deactivate_area'),
    path('areas/detail/<int:pk>/', area_detail, name='area_detail'),



]