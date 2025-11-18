from django.db import models
from django.contrib.auth.models import User
from jobs.models import Application

class AIProcessingJob(models.Model):
    """Track AI processing tasks (for Celery background jobs)"""
    
    TASK_TYPES = [
        ('cover_letter', 'Generate Cover Letter'),
        ('cv_analysis', 'Analyze CV'),
        ('job_match', 'Job Matching'),
        ('interview_prep', 'Interview Preparation'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_jobs')
    application = models.ForeignKey(Application, on_delete=models.CASCADE, null=True, blank=True)
    
    task_type = models.CharField(max_length=20, choices=TASK_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Task tracking
    celery_task_id = models.CharField(max_length=255, blank=True, help_text="Celery task ID")
    progress = models.IntegerField(default=0, help_text="0-100 completion percentage")
    
    # Input/Output
    input_data = models.JSONField(default=dict, help_text="Input parameters")
    result_data = models.JSONField(default=dict, help_text="Processing results")
    error_message = models.TextField(blank=True)
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['celery_task_id']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.get_task_type_display()} - {self.status}"


class AIResult(models.Model):
    """Store AI-generated results (cover letters, suggestions, etc.)"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_results')
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='ai_results')
    processing_job = models.ForeignKey(AIProcessingJob, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Generated content
    cover_letter = models.TextField(blank=True)
    cv_suggestions = models.JSONField(default=list)
    interview_questions = models.JSONField(default=list)
    company_insights = models.JSONField(default=dict)
    
    # Metadata
    tokens_used = models.IntegerField(default=0, help_text="OpenAI tokens consumed")
    model_version = models.CharField(max_length=50, blank=True, help_text="e.g., gpt-4")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.application.job.title}"
