from django.core.cache import cache

def clear_roles_cache():
    """Efficiently clear all role-related cache"""
    # Increment cache version - this invalidates all previous cache keys
    current_version = cache.get('roles_cache_version', 1)
    cache.set('roles_cache_version', current_version + 1, timeout=None)
    
    # Clear metadata cache
    cache.delete('roles_metadata')

def get_roles_cache_stats():
    """Get cache statistics for monitoring"""
    return {
        'cache_version': cache.get('roles_cache_version', 1),
        'total_roles': cache.get('roles_total_count', 0)
    }