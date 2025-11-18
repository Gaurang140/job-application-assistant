from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class JobDescription(models.Model):
    """Job postings from companies"""
    
    # Basic info
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True)
    url = models.URLField(blank=True, help_text="Original job posting URL")
    
    # Job details
    raw_text = models.TextField(help_text="Full job description text")
    parsed_requirements = models.JSONField(default=dict, help_text="Extracted requirements")
    salary_range = models.CharField(max_length=100, blank=True)
    employment_type = models.CharField(max_length=50, blank=True)  # Full-time, Contract, etc.
    
    # AI analysis
    required_skills = models.JSONField(default=list, help_text="List of required skills")
    preferred_skills = models.JSONField(default=list, help_text="List of preferred skills")
    experience_level = models.CharField(max_length=50, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'title']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} at {self.company}"


class Application(models.Model):
    """Job applications created by users"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('applied', 'Applied'),
        ('in_review', 'In Review'),
        ('interview', 'Interview Scheduled'),
        ('offer', 'Offer Received'),
        ('rejected', 'Rejected'),
        ('accepted', 'Accepted'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name='applications')
    
    # Application status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    applied_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    
    # AI-generated content
    generated_cover_letter = models.TextField(blank=True, help_text="AI-generated cover letter")
    cv_suggestions = models.JSONField(default=list, help_text="AI suggestions for CV improvements")
    match_score = models.IntegerField(default=0, help_text="0-100 match score")
    
    # Interview tracking
    interview_date = models.DateTimeField(null=True, blank=True)
    interview_notes = models.TextField(blank=True)
    
    # Outcome
    offer_details = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'job']  # One application per job per user
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.job.title}"
    
    def is_active(self):
        """Check if application is still active"""
        return self.status not in ['rejected', 'accepted', 'withdrawn']
    
   
