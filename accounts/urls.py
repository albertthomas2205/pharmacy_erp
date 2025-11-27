from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import create_role,list_roles,update_role,deactivate_role,register_user,list_users,update_user,user_detail,deactivate_user,login_user,logout_user

urlpatterns = [
    path('roles/create/', create_role, name='create-role'),
    path('roles/list/', list_roles, name='list-roles'),
    path('roles/update/<int:pk>/', update_role, name='update_role'),
    path('roles/deactivate/<int:pk>/', deactivate_role, name='deactivate_role'),
    path('roles/deactivate/<int:pk>/', deactivate_role, name='deactivate_role'),

    path('users/register/', register_user, name='register_user'),
    path('users/list/', list_users, name='list_users'),
    path('users/update/<int:pk>/', update_user, name='update_user'),  
    path('users/detail/<int:pk>/', user_detail, name='user_detail'),  
    path('users/deactivate/<int:pk>/', deactivate_user, name='deactivate_user'),

    path("login/", login_user, name="login_user"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", logout_user, name="logout_user"),
   
]
