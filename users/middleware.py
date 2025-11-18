from django.shortcuts import redirect
from django.contrib import messages
from .models import UserProfile

class ProfileRequiredMiddleware:
    """Ensure every user has a profile"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Only check for authenticated users
        if request.user.is_authenticated:
            # Check if user has a profile
            try:
                _ = request.user.profile
            except UserProfile.DoesNotExist:
                # Create profile if missing
                UserProfile.objects.create(user=request.user)
        
        response = self.get_response(request)
        return response
