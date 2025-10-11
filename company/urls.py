from django.urls import path
from .views import (create_company,list_companies,update_company,deactivate_company,company_detail,create_transport,list_transports,update_transport,
                      deactivate_transport,create_manufacturer,list_manufacturers,update_manufacturer,deactivate_manufacturer,manufacturer_detail,transport_detail)

urlpatterns = [
    path('companies/create/', create_company, name='create_company'),
    path('companies/list/', list_companies, name='list_companies'),
    path('companies/update/<int:pk>/', update_company, name='update_company'),
    path('companies/deactivate/<int:pk>/', deactivate_company, name='deactivate_company'),
    path('companies/detail/<int:pk>/', company_detail, name='company_detail'),


    path('transports/create/', create_transport, name='create_transport'),
    path('transports/list/', list_transports, name='list_transports'),
    path('transports/update/<int:pk>/', update_transport, name='update_transport'),
    path('transports/deactivate/<int:pk>/', deactivate_transport, name='deactivate_transport'),
    path('transports/detail/<int:pk>/', transport_detail, name='transport_detail'),


    path('manufacturer/create/', create_manufacturer, name='create_company'),
    path('manufacturers/list/', list_manufacturers, name='list_manufacturers'),
    path('manufacturers/update/<int:pk>/', update_manufacturer, name='update_manufacturer'),
    path('manufacturers/deactivate/<int:pk>/', deactivate_manufacturer, name='deactivate_manufacturer'),
    path('manufacturers/detail/<int:pk>/', manufacturer_detail, name='manufacturer_detail'),



]