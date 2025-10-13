from django.urls import path
from .views import (create_employee,list_employees,update_employee,deactivate_employee,employee_detail,create_salesrep,list_salesreps,update_salesrep,
                    deactivate_salesrep,salesrep_detail,create_doctor,list_doctors,update_doctor,deactivate_doctor,doctor_detail,create_schedule_type,
                    list_schedule_types,update_schedule_type,deactivate_schedule_type,schedule_type_detail)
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
    path('doctors/update/<int:pk>/', update_doctor, name='update_doctor'),
    path('doctors/deactivate/<int:pk>/', deactivate_doctor, name='deactivate_doctor'),
    path('doctors/detail/<int:pk>/', doctor_detail, name='doctor_detail'),

    path('schedule-types/create/', create_schedule_type, name='create_schedule_type'),
    path('schedule-types/list/', list_schedule_types, name='list_schedule_types'),
    path('schedule-types/update/<int:pk>/', update_schedule_type, name='update_schedule_type'),
    path('schedule-types/deactivate/<int:pk>/', deactivate_schedule_type, name='deactivate_schedule_type'),
    path('schedule-types/detail/<int:pk>/', schedule_type_detail, name='schedule_type_detail'),

]