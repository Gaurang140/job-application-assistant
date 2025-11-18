from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('new/', views.new_application, name='new_application'),
    path('', views.list_applications, name='list'),
    path('<int:pk>/', views.application_detail, name='application_detail'),
    path('<int:pk>/update-status/', views.update_status, name='update_status'),
    path('<int:pk>/update-cover-letter/', views.update_cover_letter, name='update_cover_letter'),
]
