from django.urls import path
from .views import (create_employee,list_employees,update_employee,deactivate_employee,employee_detail,create_salesrep,list_salesreps,update_salesrep,
                    deactivate_salesrep,salesrep_detail,create_doctor,list_doctors)
urlpatterns = [
    path('employees/create/', create_employee, name='create_employee'),
    path('employees/list/', list_employees, name='list_employees'),
    path('employees/update/<int:pk>/', update_employee, name='update_employee'),   
    path('employees/deactivate/<int:pk>/', deactivate_employee, name='deactivate_employee'),
    path('employees/detail/<int:pk>/', employee_detail, name='employee_detail'),

    path('salesreps/create/', create_salesrep, name='create_salesrep'),
    path('salesreps/list/', list_salesreps, name='list_salesreps'),
    path('salesreps/update/<int:pk>/', update_salesrep, name='update_salesrep'),
    path('salesreps/deactivate/<int:pk>/', deactivate_salesrep, name='deactivate_salesrep'),
    path('salesreps/detail/<int:pk>/', salesrep_detail, name='salesrep_detail'),

    path('doctors/create/', create_doctor, name='create_doctor'),
    path('doctors/list/', list_doctors, name='list_doctors'),

]