from django.urls import path
from . import views

# This name 'users' is used in templates like {% url 'users:signup' %}
app_name = 'users'

urlpatterns = [
    # /auth/signup/
    path('signup/', views.signup_view, name='signup'),
    
    # /auth/login/
    path('login/', views.login_view, name='login'),
    
    # /auth/logout/
    path('logout/', views.logout_view, name='logout'),
    
    # /auth/profile/
    path('profile/', views.profile_view, name='profile'),
]
