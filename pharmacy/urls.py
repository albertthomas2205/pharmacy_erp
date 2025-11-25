"""
URL configuration for pharmacy project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')), 
    path('api/module/',include('module.urls')) ,
    path('api/privilege/',include('privillage.urls')),
    path('api/category/',include('category.urls')),
    path('api/drug/',include('drug.urls')),
    path('api/file_module/',include('file_module.urls')),
    path('api/city/',include('city.urls')),
    path('api/company/',include('company.urls')),
    path('api/employee/',include('employee.urls')),
    path('api/state_tax/',include('statetax.urls')),
    path('api/division/',include('division.urls')),
    path('api/bank/',include('bank.urls'))
]