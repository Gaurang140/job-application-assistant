from django.core.cache import cache
from django.http import JsonResponse

def get_job_status(request, job_id):
    """Poll AI processing status via Redis"""
    cache_key = f"ai_job_status:{job_id}"
    status = cache.get(cache_key)
    
    if status:
        return JsonResponse(status)
    else:
        return JsonResponse({'status': 'unknown'})
