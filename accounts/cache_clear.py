import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pharmacy.settings')
django.setup()

from django.core.cache import cache
from accounts.cache_utils import clear_roles_cache

def clear_all_cache():
    """Efficient cache clearing"""
    # Use cache versioning instead of deleting individual keys
    clear_roles_cache()
    
    # Clear specific cache patterns if needed
    cache.delete('roles_metadata')
    
    print("Cache cleared efficiently using versioning!")

if __name__ == "__main__":
    clear_all_cache()