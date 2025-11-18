from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import JobDescription, Application
from documents.models import UserDocument


@login_required
def new_application(request):
    """Create new job application"""
    
    if request.method == 'POST':
        company = request.POST.get('company')
        title = request.POST.get('title')
        job_url = request.POST.get('job_url', '')
        job_description = request.POST.get('job_description')
        save_only = request.POST.get('save_only')  # Check if "Save for Later" was clicked
        
        # Create job description
        job = JobDescription.objects.create(
            title=title,
            company=company,
            url=job_url,
            raw_text=job_description,
        )
        
        # Create application
        application = Application.objects.create(
            user=request.user,
            job=job,
            status='draft' if save_only else 'applied',
        )
        
        if save_only:
            messages.success(request, f'Application for {company} saved as draft!')
        else:
            messages.success(request, f'Application for {company} created! AI processing will start soon.')
        
        return redirect('jobs:application_detail', pk=application.id)
    
    # Get user's documents for reference
    documents = UserDocument.objects.filter(user=request.user)
    
    context = {
        'documents': documents,
    }
    
    return render(request, 'jobs/new_application.html', context)


@login_required
def list_applications(request):
    """List all user applications"""
    
    applications = Application.objects.filter(user=request.user).select_related('job').order_by('-created_at')
    
    # Get statistics
    stats = {
        'total': applications.count(),
        'draft': applications.filter(status='draft').count(),
        'applied': applications.filter(status='applied').count(),
        'in_review': applications.filter(status='in_review').count(),
        'interview': applications.filter(status='interview').count(),
        'offer': applications.filter(status='offer').count(),
        'rejected': applications.filter(status='rejected').count(),
    }
    
    context = {
        'applications': applications,
        'stats': stats,
    }
    
    return render(request, 'jobs/list.html', context)


@login_required
def application_detail(request, pk):
    """Show single application detail"""
    
    application = get_object_or_404(Application, pk=pk, user=request.user)
    
    # Get user's documents (to show which were used)
    user_documents = UserDocument.objects.filter(user=request.user)
    
    context = {
        'application': application,
        'user_documents': user_documents,
    }
    
    return render(request, 'jobs/application_detail.html', context)

@login_required
def update_status(request, pk):
    """Update application status"""
    
    application = get_object_or_404(Application, pk=pk, user=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        notes = request.POST.get('notes', '')
        
        # Update status
        application.status = new_status
        
        # Update notes if provided
        if notes:
            application.interview_notes = notes
        
        # Save to database
        application.save()
        
        messages.success(request, f'Status updated to "{application.get_status_display()}"')
        return redirect('jobs:application_detail', pk=application.id)
    
    return redirect('jobs:application_detail', pk=application.id)


@login_required
def update_cover_letter(request, pk):
    """Update/edit cover letter"""
    
    application = get_object_or_404(Application, pk=pk, user=request.user)
    
    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter', '')
        
        # Update cover letter
        application.generated_cover_letter = cover_letter
        application.save()
        
        messages.success(request, 'Cover letter updated successfully!')
        return redirect('jobs:application_detail', pk=application.id)
    
    return redirect('jobs:application_detail', pk=application.id)
