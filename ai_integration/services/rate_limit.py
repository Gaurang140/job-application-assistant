from django.core.cache import cache

def check_rate_limit(user_id, limit=10, period=3600):
    """
    Allow 10 AI requests per hour per user
    Returns: (allowed: bool, remaining: int)
    """
    cache_key = f"rate_limit:{user_id}"
    current_count = cache.get(cache_key, 0)
    
    if current_count >= limit:
        return False, 0
    
    # Increment counter
    cache.set(cache_key, current_count + 1, period)
    return True, limit - current_count - 1
