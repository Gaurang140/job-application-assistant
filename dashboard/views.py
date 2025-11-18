from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from documents.models import UserDocument
from jobs.models import Application

@login_required
def dashboard_home(request):
    """Dashboard home page with real data"""
    
    # Get counts
    documents_count = UserDocument.objects.filter(user=request.user).count()
    applications = Application.objects.filter(user=request.user).order_by('-created_at')
    
    applications_count = applications.count()
    in_progress_count = applications.filter(status__in=['draft', 'applied', 'in_review']).count()
    interviews_count = applications.filter(status='interview').count()
    
    # Get recent applications (last 5)
    recent_applications = applications[:5]
    
    context = {
        'documents_count': documents_count,
        'applications_count': applications_count,
        'in_progress_count': in_progress_count,
        'interviews_count': interviews_count,
        'applications': recent_applications,
    }
    
    return render(request, 'dashboard/home.html', context)
