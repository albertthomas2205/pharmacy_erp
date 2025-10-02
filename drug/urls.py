from django.urls import path
from .views import (
    create_drug, list_drugs, update_drug, drug_detail, deactivate_drug,
    create_drug_manufacturer, list_drug_manufacturers, update_drug_manufacturer, drug_manufacturer_detail, deactivate_drug_manufacturer,
    create_strength, list_strengths, update_strength, strength_detail, deactivate_strength,
)

urlpatterns = [
    # DRUG URLS
    path('drugs/create/', create_drug, name='create_drug'),
    path('drugs/list/', list_drugs, name='list_drugs'),
    path('drugs/update/<int:pk>/', update_drug, name='update_drug'),
    path('drugs/detail/<int:pk>/', drug_detail, name='drug_detail'),
    path('drugs/deactivate/<int:pk>/', deactivate_drug, name='deactivate_drug'),

    # DRUG MANUFACTURER URLS
    path('drug-manufacturers/create/', create_drug_manufacturer, name='create_drug_manufacturer'),
    path('drug-manufacturers/list/', list_drug_manufacturers, name='list_drug_manufacturers'),
    path('drug-manufacturers/update/<int:pk>/', update_drug_manufacturer, name='update_drug_manufacturer'),
    path('drug-manufacturers/detail/<int:pk>/', drug_manufacturer_detail, name='drug_manufacturer_detail'),
    path('drug-manufacturers/deactivate/<int:pk>/', deactivate_drug_manufacturer, name='deactivate_drug_manufacturer'),

    # STRENGTH URLS
    path('strengths/create/', create_strength, name='create_strength'),
    path('strengths/list/', list_strengths, name='list_strengths'),
    path('strengths/update/<int:pk>/', update_strength, name='update_strength'),
    path('strengths/detail/<int:pk>/', strength_detail, name='strength_detail'),
    path('strengths/deactivate/<int:pk>/', deactivate_strength, name='deactivate_strength'),
]
