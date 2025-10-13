from django.urls import path
from .views import (create_role_module_privilege,list_role_module_privileges,create_role_submodule_privilege,list_role_submodule_privileges,
                    create_role_functionality_privilege,list_role_functionality_privileges,get_role_privileges,list_submodule_form_privileges,
                    combined_submodule_data,combined_functionality_data)


urlpatterns = [
    path("privileges/module/create/", create_role_module_privilege, name="create_role_module_privilege"),
    path('rolemodule/privileges/list/', list_role_module_privileges, name='list_role_module_privileges'),

    path('submodule/privileges/create/', create_role_submodule_privilege, name='create_role_submodule_privilege' ),
    path('submodule/privileges/list/', list_role_submodule_privileges, name='list_role_submodule_privileges'),
    path( 'privileges/submodule/form/list/', list_submodule_form_privileges, name='list_role_submodule_privileges'),

    path('functionality/privileges/create/',create_role_functionality_privilege,name='create_role_functionality_privilege'),
    path('functionality-privileges/list/',list_role_functionality_privileges,name='list_role_functionality_privileges'),

    path('role/privileges/<int:role_id>/', get_role_privileges, name='get_role_privileges'),


    path("submodules/combined/", combined_submodule_data, name="combined_submodule_data"),
    path("functionality/combined/", combined_functionality_data, name="combined_submodule_data"),
]
