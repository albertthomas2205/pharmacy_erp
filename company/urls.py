from django.urls import path
from .views import (create_company,list_companies,update_company,deactivate_company,company_detail,create_transport,list_transports,update_transport,
                      deactivate_transport,create_manufacturer,list_manufacturers)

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

    path('manufacturer/create/', create_manufacturer, name='create_company'),
    path('manufacturers/list/', list_manufacturers, name='list_manufacturers'),


]