from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import UserProfile

# ============================================
# SIGNUP VIEW
# ============================================
def signup_view(request):
    """
    Handle user registration
    
    GET request: Show signup form
    POST request: Process signup, create user, log them in
    """
    
    # If already logged in, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    # If form was submitted (POST request)
    if request.method == 'POST':
        # Get data from form
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Validate passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'auth/signup.html')
        
        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'auth/signup.html')
        
        # Create new user
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password1
        )
        
        # Log the user in automatically
        login(request, user)
        
        # Show success message
        messages.success(request, 'Account created successfully!')
        
        # Redirect to dashboard
        return redirect('dashboard:home')
    
    # If GET request (just visiting the page), show the form
    return render(request, 'auth/signup.html')


# ============================================
# LOGIN VIEW
# ============================================
def login_view(request):
    """User login with proper error handling"""
    
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Try to authenticate
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            # User exists and password correct
            
            # Ensure profile exists
            try:
                _ = user.profile
            except UserProfile.DoesNotExist:
                UserProfile.objects.create(user=user)
            
            # Log user in
            login(request, user)
            messages.success(request, f'Welcome back, {user.email}!')
            return redirect('dashboard:home')
        else:
            # Check if user exists but wrong password
            if User.objects.filter(username=email).exists():
                messages.error(request, 'Incorrect password. Please try again.')
            else:
                messages.error(request, 'User does not exist. Please sign up first.')
    
    return render(request, 'auth/login.html')



# ============================================
# LOGOUT VIEW
# ============================================
def logout_view(request):
    """
    Handle user logout
    """
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('users:login')


# ============================================
# PROFILE VIEW
# ============================================
@login_required
def profile_view(request):
    """User profile - view and update"""
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Get ALL form fields
        profile.bio = request.POST.get('bio', '')
        profile.phone = request.POST.get('phone', '')
        profile.target_role = request.POST.get('target_role', '')
        profile.target_industry = request.POST.get('target_industry', '')
        profile.target_location = request.POST.get('target_location', '')  # ← Fixed
        profile.salary_expectation = request.POST.get('salary_expectation', '')
        
        # Save to database
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:profile')
    
    return render(request, 'auth/profile.html', {'profile': profile})






# ============================================
# HOMEPAGE VIEW (Public - No Login Required)
# ============================================
def home_view(request):
    """
    Landing page - shows welcome message
    If user is logged in, redirect to dashboard
    If not logged in, show homepage with login/signup buttons
    """
    
    # If user already logged in, send to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    # Otherwise, show homepage
    return render(request, 'home.html')

