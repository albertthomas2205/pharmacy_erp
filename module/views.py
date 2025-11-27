from rest_framework.decorators import api_view, throttle_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Module,SubModule,Functionality
from .serializers import ModuleDetailSerializer,ModuleListSerializer,SubModuleDetailSerializer,SubModuleListSerializer,FunctionalityDetailSerializer,FunctionalityListSerializer
from django.core.cache import cache
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
import json
from privillage.models import RoleModulePrivilege,RoleSubModulePrivilege

# Rate limiting
# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'

# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'

# Reuse your throttles
# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'

# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'

# module add 
# @api_view(['POST'])
# # @throttle_classes([BurstRateThrottle])
# @permission_classes([IsAuthenticated])
# def create_module(request):
    # """
    # Create a new module and automatically assign privileges
    # for the logged-in user's role.
    # """
    # serializer = ModuleDetailSerializer(data=request.data)
    # if serializer.is_valid():
    #     module = serializer.save()

    #     # Efficient cache invalidation
    #     cache.delete('modules_metadata')
    #     cache.delete_pattern('modules_list_*')

    #     # Increment cache version for all module lists
    #     current_version = cache.get('modules_cache_version', 1)
    #     cache.set('modules_cache_version', current_version + 1, timeout=None)

    #     # --- NEW LOGIC: Create RoleModulePrivilege automatically ---
    #     user = request.user
    #     role = getattr(user, 'role', None)  # Assuming User model has a FK to Role

    #     if role:
    #         RoleModulePrivilege.objects.create(
    #             role=role,
    #             module=module,
    #             can_view=True  # Automatically grant view access
    #         )

    #     return Response({
    #         "status": "ok",
    #         "message": "Module created successfully",
    #         "data": serializer.data
    #     }, status=status.HTTP_201_CREATED)

    # return Response({
    #     "status": "error",
    #     "message": "Module creation failed",
    #     "errors": serializer.errors
    # }, status=status.HTTP_400_BAD_REQUEST)
    
    
@api_view(['POST'])

@permission_classes([IsAuthenticated])

def create_module(request):
    """
    Create module OR reactivate existing inactive module.
    """

    name = request.data.get("name", "").strip()

    if not name:
        return Response({
            "status": "error",
            "message": "Module name is required"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Check if module already exists (case-insensitive)
    existing_module = Module.objects.filter(name__iexact=name).first()

    # ---------------------------------------
    # Case 1: Module exists and is_active = False → Reactivate
    # ---------------------------------------
    if existing_module and existing_module.is_active is False:
        serializer = ModuleDetailSerializer(existing_module, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(is_active=True)

            # Cache Invalidations
            cache.delete('modules_metadata')
            cache.delete_pattern('modules_list_*')
            cache.set('modules_cache_version', cache.get('modules_cache_version', 1) + 1)

            return Response({
                "status": "ok",
                "message": "Module reactivated successfully",
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        return Response({
            "status": "error",
            "message": "Failed to update inactive module",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    # ---------------------------------------
    # Case 2: Module exists and is_active = True → Do NOT create
    # ---------------------------------------
    if existing_module and existing_module.is_active:
        return Response({
            "status": "error",
            "message": "Module already exists and is active",
            "data": ModuleDetailSerializer(existing_module).data
        }, status=status.HTTP_400_BAD_REQUEST)

    # ---------------------------------------
    # Case 3: Create new module
    # ---------------------------------------
    serializer = ModuleDetailSerializer(data=request.data)
    if serializer.is_valid():
        module = serializer.save()

        # Cache invalidate
        cache.delete('modules_metadata')
        cache.delete_pattern('modules_list_*')
        cache.set('modules_cache_version', cache.get('modules_cache_version', 1) + 1)

        # Auto privilege assign
        user = request.user
        role = getattr(user, 'role', None)
        if role:
            RoleModulePrivilege.objects.create(
                role=role,
                module=module,
                can_view=True
            )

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

# @throttle_classes([SustainedRateThrottle])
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

    queryset = Module.objects.filter(is_active=True).only(
            'id', 'name', 'description', 'is_active', 'created_at'
        ).order_by('created_at') 
    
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
# @throttle_classes([UpdateRateThrottle])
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
# @throttle_classes([DeleteRateThrottle])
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



@api_view(['DELETE'])
def delete_module(request, pk):
    """
    Hard delete a module from the database.
    Optimized with cache invalidation.
    """
    try:
        module = Module.objects.get(pk=pk)
    except Module.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Module not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Hard delete (permanent)
    module.delete()

    # cache invalidation
    cache.delete('modules_metadata')
    cache.delete_pattern('modules_list_*')

    # increment cache version
    current_version = cache.get('modules_cache_version', 1)
    cache.set('modules_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Module deleted successfully",
        "data": {
            "id": pk,
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_submodule(request):
    """
    Create a new SubModule and automatically assign privileges
    (RoleSubModulePrivilege) for the logged-in user's role.
    """
    serializer = SubModuleDetailSerializer(data=request.data)

    if serializer.is_valid():
        submodule = serializer.save()

        # Get user's role
        user = request.user
        role = getattr(user, 'role', None)  # Assuming User model has FK to Role

        # --- Create RoleSubModulePrivilege automatically ---
        if role:
            RoleSubModulePrivilege.objects.get_or_create(
                role=role,
                submodule=submodule,
                defaults={
                    'can_view': True,   # Automatically grant view permission
                    'can_add': False,
                    'can_edit': False,
                    'can_delete': False,
                }
            )

        # --- Cache invalidation (optional) ---
        cache.delete('submodules_metadata')
        cache.delete_pattern('submodules_list_*')

        current_version = cache.get('submodules_cache_version', 1)
        cache.set('submodules_cache_version', current_version + 1, timeout=None)

        # --- Success response ---
        return Response({
            "status": "ok",
            "message": "SubModule created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    # --- Error response ---
    return Response({
        "status": "error",
        "message": "SubModule creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)
# sub module list
@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_submodules(request):
    """
    Optimized submodule listing with efficient caching strategy
    Only returns active submodules (is_active=True)
    No pagination, returns all filtered results.
    """
    search_query = request.query_params.get('search', '').strip()
    module_id = request.query_params.get('module')  # optional filter by module

    # Create unique cache key
    cache_key_data = f"submodules_active_{search_query}_{module_id}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('submodules_cache_version', 1)
    versioned_cache_key = f"submodules_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Submodules retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active submodules
    queryset = SubModule.objects.filter(is_active=True).select_related('module').only(
        'id', 'name', 'description', 'is_active', 'created_at', 'module__name'
    ).order_by('created_at')

    # Optional filter by module_id
    if module_id:
        queryset = queryset.filter(module_id=module_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(module__name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(module_id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Serialize all results (no pagination)
    serializer = SubModuleListSerializer(queryset, many=True)
    cache_data = serializer.data

    # Cache the response
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Submodules retrieved successfully",
        "data": cache_data
    }, status=200)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_submodule(request, pk):
    """
    Update an existing submodule with optimized cache invalidation
    """
    try:
        submodule = SubModule.objects.get(pk=pk)
    except SubModule.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Submodule not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = SubModuleDetailSerializer(submodule, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('submodules_metadata')
        cache.delete_pattern('submodules_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('submodules_cache_version', 1)
        cache.set('submodules_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Submodule updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "Submodule update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_submodule(request, pk):
    """
    Soft delete (deactivate) a submodule by setting is_active=False
    Optimized with cache invalidation
    """
    try:
        submodule = SubModule.objects.get(pk=pk)
    except SubModule.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Submodule not found"
        }, status=status.HTTP_404_NOT_FOUND)

    if not submodule.is_active:
        return Response({
            "status": "error",
            "message": "Submodule is already deactivated"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Soft delete (deactivate)
    submodule.is_active = False
    submodule.save(update_fields=["is_active"])

    # Efficient cache invalidation
    cache.delete('submodules_metadata')
    cache.delete_pattern('submodules_list_*')

    # Increment cache version
    current_version = cache.get('submodules_cache_version', 1)
    cache.set('submodules_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Submodule deactivated successfully",
        "data": {
            "id": submodule.id,
            "module": submodule.module.id,
            "name": submodule.name,
            "is_active": submodule.is_active
        }
    }, status=status.HTTP_200_OK)


# add functionality
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_functionality(request):
    """
    Create a new functionality with optimized cache invalidation
    """
    serializer = FunctionalityDetailSerializer(data=request.data)
    if serializer.is_valid():
        functionality = serializer.save()

        # Efficient cache invalidation using versioning
        cache.delete('functionalities_metadata')  # Clear metadata cache
        cache.delete_pattern('functionalities_list_*')  # If using Redis with delete_pattern

        # Alternative: Increment cache version for all functionality lists
        current_version = cache.get('functionalities_cache_version', 1)
        cache.set('functionalities_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Functionality created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "Functionality creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_functionalities(request):
    """
    Optimized functionality listing with efficient caching strategy
    Only returns active functionalities (is_active=True)
    Supports search by name, description, submodule name, module name,
    and explicit filtering by submodule_id.
    """
    search_query = request.query_params.get('search', '').strip()
    submodule_id = request.query_params.get('submodule')  # ✅ explicit submodule filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Cache key
    cache_key_data = f"functionalities_active_{search_query}_{submodule_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('functionalities_cache_version', 1)
    versioned_cache_key = f"functionalities_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Functionalities retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # Base queryset
    queryset = (
        Functionality.objects.filter(is_active=True)
        .select_related("submodule", "submodule__module")
    )

    # ✅ Explicit filter by submodule_id
    if submodule_id:
        queryset = queryset.filter(submodule_id=submodule_id)

    # ✅ Search filter
    if search_query:
        query_filter = (
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(submodule__name__icontains=search_query)
            | Q(submodule__module__name__icontains=search_query)
        )

        # ⚠️ Only treat as functionality `id` if user wants exact match
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = FunctionalityListSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data
    cache_data = {
        "pagination": {
            "count": response_data["count"],
            "total_pages": response_data["total_pages"],
            "current_page": response_data["current_page"],
            "page_size": response_data["page_size"],
            "next": response_data["next"],
            "previous": response_data["previous"],
        },
        "results": response_data["results"],
    }

    # Cache it
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Functionalities retrieved successfully",
        "data": cache_data,
    }, status=status.HTTP_200_OK)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_functionality(request, pk):
    """
    Update an existing functionality with optimized cache invalidation
    """
    try:
        functionality = Functionality.objects.get(pk=pk)
    except Functionality.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Functionality not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = FunctionalityDetailSerializer(functionality, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('functionalities_metadata')
        cache.delete_pattern('functionalities_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('functionalities_cache_version', 1)
        cache.set('functionalities_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Functionality updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "Functionality update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_functionality(request, pk):
    """
    Soft delete (deactivate) a functionality by setting is_active=False
    Optimized with cache invalidation
    """
    try:
        functionality = Functionality.objects.get(pk=pk)
    except Functionality.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Functionality not found"
        }, status=status.HTTP_404_NOT_FOUND)

    if not functionality.is_active:
        return Response({
            "status": "error",
            "message": "Functionality is already deactivated"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Soft delete (deactivate)
    functionality.is_active = False
    functionality.save(update_fields=["is_active"])

    # Efficient cache invalidation
    cache.delete('functionalities_metadata')
    cache.delete_pattern('functionalities_list_*')

    # Increment cache version
    current_version = cache.get('functionalities_cache_version', 1)
    cache.set('functionalities_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Functionality deactivated successfully",
        "data": {
            "id": functionality.id,
            "submodule": functionality.submodule.id,
            "name": functionality.name,
            "is_active": functionality.is_active
        }
    }, status=status.HTTP_200_OK)