from django.db import models
from django.contrib.auth.models import User

class UserDocument(models.Model):
    """User-uploaded documents (CV, transcripts, references)"""
    
    DOCUMENT_TYPES = [
        ('cv', 'CV / Resume'),
        ('transcript', 'Transcript'),
        ('reference', 'Reference Letter'),
        ('portfolio', 'Portfolio'),
        ('cover_letter', 'Cover Letter'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    
    # File storage
    file = models.FileField(upload_to='documents/%Y/%m/%d/')
    file_name = models.CharField(max_length=255)
    file_size = models.IntegerField(help_text="File size in bytes")
    file_hash = models.CharField(max_length=64, blank=True, help_text="SHA256 hash for deduplication")
    
    # Parsed content
    parsed_text = models.TextField(blank=True, null=True, help_text="Extracted text from document")
    embedding_id = models.CharField(max_length=100, blank=True, help_text="Vector DB ID for RAG")
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'doc_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.get_doc_type_display()}"
    
    def get_file_size_display(self):
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
