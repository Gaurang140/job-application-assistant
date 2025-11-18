from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.base import ContentFile
from .models import UserDocument
from .forms import DocumentUploadForm


@login_required
def upload_document(request):
    """Handle document upload"""
    
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        
        if form.is_valid():
            document = form.save(commit=False)
            document.user = request.user
            document.file_name = request.FILES['file'].name
            document.file_size = request.FILES['file'].size
            document.save()
            
            messages.success(request, f'Document "{document.file_name}" uploaded successfully!')
            return redirect('documents:list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DocumentUploadForm()
    
    documents = UserDocument.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'form': form,
        'documents': documents,
    }
    
    return render(request, 'documents/upload.html', context)


@login_required
def list_documents(request):
    """List all user documents with statistics"""
    
    documents = UserDocument.objects.filter(user=request.user).order_by('-created_at')
    
    # Calculate statistics by document type
    stats = {
        'total': documents.count(),
        'cv': documents.filter(doc_type='cv').count(),
        'transcript': documents.filter(doc_type='transcript').count(),
        'reference': documents.filter(doc_type='reference').count(),
        'portfolio': documents.filter(doc_type='portfolio').count(),
        'cover_letter': documents.filter(doc_type='cover_letter').count(),
        'other': documents.filter(doc_type='other').count(),
    }
    
    context = {
        'documents': documents,
        'stats': stats,
    }
    
    return render(request, 'documents/list.html', context)


@login_required
def create_resume(request):
    """Create a new resume (text-based or upload)"""
    
    if request.method == 'POST':
        resume_type = request.POST.get('resume_type')
        
        if resume_type == 'text':
            # Create resume from text input
            resume_text = request.POST.get('resume_text', '')
            
            if resume_text:
                # Create a text file in memory
                text_file = ContentFile(resume_text.encode('utf-8'))
                
                # Create document with actual file
                document = UserDocument(
                    user=request.user,
                    doc_type='cv',
                    file_name='Resume (Text).txt',
                    file_size=len(resume_text.encode('utf-8')),
                    parsed_text=resume_text,
                )
                
                # Save the text as a file
                document.file.save('resume_text.txt', text_file, save=False)
                document.save()
                
                messages.success(request, 'Resume created successfully!')
                return redirect('documents:list')
            else:
                messages.error(request, 'Please enter resume content.')
        
        elif resume_type == 'upload':
            # Handle file upload
            form = DocumentUploadForm(request.POST, request.FILES)
            
            if form.is_valid():
                document = form.save(commit=False)
                document.user = request.user
                document.doc_type = 'cv'
                document.file_name = request.FILES['file'].name
                document.file_size = request.FILES['file'].size
                document.save()
                
                messages.success(request, f'Resume "{document.file_name}" uploaded successfully!')
                return redirect('documents:list')
    
    context = {}
    return render(request, 'documents/create_resume.html', context)


@login_required
def edit_document(request, pk):
    """Edit document metadata or replace file"""
    
    document = get_object_or_404(UserDocument, pk=pk, user=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_text' and document.parsed_text:
            # Update parsed text
            new_text = request.POST.get('parsed_text', '')
            document.parsed_text = new_text
            document.save()
            messages.success(request, 'Document text updated!')
        
        elif action == 'replace_file':
            # Replace file
            if 'file' in request.FILES:
                document.file = request.FILES['file']
                document.file_name = request.FILES['file'].name
                document.file_size = request.FILES['file'].size
                document.save()
                messages.success(request, 'File replaced successfully!')
        
        return redirect('documents:list')
    
    context = {
        'document': document,
    }
    return render(request, 'documents/edit_document.html', context)


@login_required
def delete_document(request, pk):
    """Delete a document"""
    
    document = get_object_or_404(UserDocument, pk=pk, user=request.user)
    
    if request.method == 'POST':
        file_name = document.file_name
        
        # Delete the file from storage
        if document.file:
            document.file.delete()
        
        # Delete the database entry
        document.delete()
        
        messages.success(request, f'Document "{file_name}" deleted successfully!')
        return redirect('documents:list')
    
    return redirect('documents:list')
