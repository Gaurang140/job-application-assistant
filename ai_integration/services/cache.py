from django.core.cache import cache
import hashlib
import json

def get_cached_ai_result(user_id, job_id, task_type):
    """Get cached AI result if exists"""
    cache_key = f"ai_result:{user_id}:{job_id}:{task_type}"
    return cache.get(cache_key)

def set_cached_ai_result(user_id, job_id, task_type, result, timeout=3600):
    """Cache AI result for 1 hour"""
    cache_key = f"ai_result:{user_id}:{job_id}:{task_type}"
    cache.set(cache_key, result, timeout)

def get_cached_document_embedding(document_id):
    """Cache document embeddings (expensive to generate)"""
    cache_key = f"embedding:{document_id}"
    return cache.get(cache_key)
