from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from .models import Module
from .serializers import ModuleDetailSerializer,ModuleListSerializer
from django.core.cache import cache
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
import json

# Rate limiting
class BurstRateThrottle(UserRateThrottle):
    scope = 'burst'

class SustainedRateThrottle(UserRateThrottle):
    scope = 'sustained'

# Reuse your throttles
class UpdateRateThrottle(UserRateThrottle):
    scope = 'update'

class DeleteRateThrottle(UserRateThrottle):
    scope = 'delete'

# module add 
@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_module(request):
    """
    Create a new module with optimized cache invalidation
    """
    serializer = ModuleDetailSerializer(data=request.data)
    if serializer.is_valid():
        module = serializer.save()

        # Efficient cache invalidation using versioning
        cache.delete('modules_metadata')  # Clear metadata cache
        cache.delete_pattern('modules_list_*')  # If using Redis with delete_pattern

        # Alternative: Increment cache version for all module lists
        current_version = cache.get('modules_cache_version', 1)
        cache.set('modules_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Module created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "Module creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

# module list
@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_modules(request):
    """
    Optimized module listing with efficient caching strategy
    Only returns active modules (is_active=True)
    """
    search_query = request.query_params.get('search', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"modules_active_{search_query}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()

    cache_version = cache.get('modules_cache_version', 1)
    versioned_cache_key = f"modules_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Modules retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # ✅ Fetch only active modules
    queryset = Module.objects.filter(is_active=True).only(
        'id', 'name', 'description', 'is_active', 'created_at'
    )

    if search_query:
        queryset = queryset.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = ModuleListSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data

    cache_data = {
        'pagination': {
            'count': response_data['count'],
            'total_pages': response_data['total_pages'],
            'current_page': response_data['current_page'],
            'page_size': response_data['page_size'],
            'next': response_data['next'],
            'previous': response_data['previous']
        },
        'results': response_data['results']
    }

    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Modules retrieved successfully",
        "data": cache_data
    }, status=status.HTTP_200_OK)

# module edit
@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_module(request, pk):
    """
    Update an existing module with optimized cache invalidation
    """
    try:
        module = Module.objects.get(pk=pk)
    except Module.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Module not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = ModuleDetailSerializer(module, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('modules_metadata')  
        cache.delete_pattern('modules_list_*')  

        # Increment cache version (preferred for Redis)
        current_version = cache.get('modules_cache_version', 1)
        cache.set('modules_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Module updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "Module update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

# module delete
@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_module(request, pk):
    """
    Soft delete (deactivate) a module by setting is_active=False
    Optimized with cache invalidation
    """
    try:
        module = Module.objects.get(pk=pk)
    except Module.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Module not found"
        }, status=status.HTTP_404_NOT_FOUND)

    if not module.is_active:
        return Response({
            "status": "error",
            "message": "Module is already deactivated"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Soft delete (deactivate)
    module.is_active = False
    module.save(update_fields=["is_active"])

    # Efficient cache invalidation
    cache.delete('modules_metadata')
    cache.delete_pattern('modules_list_*')

    # Increment cache version
    current_version = cache.get('modules_cache_version', 1)
    cache.set('modules_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Module deactivated successfully",
        "data": {
            "id": module.id,
            "name": module.name,
            "is_active": module.is_active
        }
    }, status=status.HTTP_200_OK)
