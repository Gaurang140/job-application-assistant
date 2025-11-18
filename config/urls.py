"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users import views as user_views  # Import views from users app

urlpatterns = [
    # Homepage at http://localhost:8000/
    path('', user_views.home_view, name='home'),
    
    # Admin panel
    path('admin/', admin.site.urls),
    
    # Auth URLs (signup, login, logout, profile)
    path('auth/', include('users.urls')),
    
    # Documents URLs (upload, list)
   path('documents/', include('documents.urls')),
    
    # Jobs URLs (new application, list, detail)
   path('jobs/', include('jobs.urls')),
    
    # Dashboard URLs (only for logged-in users)
   path('dashboard/', include('dashboard.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)



