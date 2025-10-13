from django.urls import path
from .views import (create_customer_bank,list_customer_banks,update_customer_bank,deactivate_customer_bank,customer_bank_detail
                    ,create_user_bank,list_user_banks,update_user_bank,deactivate_user_bank,user_bank_detail)


urlpatterns = [
    path('customer_banks/create/', create_customer_bank, name='create_customer_bank'),
    path('customer_banks/list/', list_customer_banks, name='list_customer_banks'),
    path('customer_banks/update/<int:pk>/',update_customer_bank, name='update_customer_bank'),
    path('customer_banks/deactivate/<int:pk>/',deactivate_customer_bank, name='deactivate_customer_bank'),
    path('customer_banks/detail/<int:pk>/',customer_bank_detail, name='customer_bank_detail'),


    path('user-banks/create/', create_user_bank, name='create_user_bank'),
    path('user-banks/list/', list_user_banks, name='list_user_banks'),
    path('user-banks//update/<int:pk>', update_user_bank, name='update_user_bank'),
    path('user-banks/deactivate/<int:pk>/', deactivate_user_bank, name='deactivate_user_bank'),
    path('user-banks/detail/<int:pk>/', user_bank_detail, name='user_bank_detail'),

]