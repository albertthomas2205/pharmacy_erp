from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from .models import Role,CustomUser
from .serializers import RoleListSerializer, RoleDetailSerializer,UserDetailSerializer,UserListSerializer,LoginSerializer
from django.core.cache import cache
from django.db.models import Q
from .pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
import json
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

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


# user role create view
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_role(request):
    """
    Create a new role with optimized cache invalidation
    """
    serializer = RoleDetailSerializer(data=request.data)
    if serializer.is_valid():
        role = serializer.save()

        # Efficient cache invalidation using versioning
        cache.delete('roles_metadata')  # Clear metadata cache
        cache.delete_pattern('roles_list_*')  # If using redis with delete_pattern
        
        # Alternative: Increment cache version for all role lists
        current_version = cache.get('roles_cache_version', 1)
        cache.set('roles_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Role created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        "status": "error",
        "message": "Role creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

#user roles list view
@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_roles(request):
    """
    Optimized role listing with efficient caching strategy
    Only returns active roles (is_active=True)
    """
    search_query = request.query_params.get('search', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key hash
    cache_key_data = f"roles_active_{search_query}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()

    cache_version = cache.get('roles_cache_version', 1)
    versioned_cache_key = f"roles_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Roles retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # ✅ Only fetch active roles
    queryset = Role.objects.filter(is_active=True).only(
        'id', 'name', 'description', 'is_active', 'created_at'
    )

    if search_query:
        queryset = queryset.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        ).select_related(None)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoleListSerializer(page, many=True)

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
        "message": "Roles retrieved successfully",
        "data": cache_data
    }, status=status.HTTP_200_OK)


#user role update 
@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_role(request, pk):
    """
    Update an existing role with optimized cache invalidation
    """
    try:
        role = Role.objects.get(pk=pk)
    except Role.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Role not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = RoleDetailSerializer(role, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('roles_metadata')  
        cache.delete_pattern('roles_list_*')  

        # Increment cache version (preferred for Redis)
        current_version = cache.get('roles_cache_version', 1)
        cache.set('roles_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Role updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "Role update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


#user role delete
@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_role(request, pk):
    """
    Soft delete (deactivate) a role by setting is_active=False
    Optimized with cache invalidation
    """
    try:
        role = Role.objects.get(pk=pk)
    except Role.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Role not found"
        }, status=status.HTTP_404_NOT_FOUND)

    if not role.is_active:
        return Response({
            "status": "error",
            "message": "Role is already deactivated"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Soft delete (deactivate)
    role.is_active = False
    role.save(update_fields=["is_active"])

    # Efficient cache invalidation
    cache.delete('roles_metadata')
    cache.delete_pattern('roles_list_*')

    # Increment cache version
    current_version = cache.get('roles_cache_version', 1)
    cache.set('roles_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Role deactivated successfully",
        "data": {
            "id": role.id,
            "name": role.name,
            "is_active": role.is_active
        }
    }, status=status.HTTP_200_OK)


# user register 
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def register_user(request):
    """
    Register a new user with optimized cache invalidation
    """
    serializer = UserDetailSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()

        # Optional: Cache invalidation for user lists
        cache.delete('users_metadata')
        cache.delete_pattern('users_list_*')

        # Increment cache version for all user lists
        current_version = cache.get('users_cache_version', 1)
        cache.set('users_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "User registered successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "User registration failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

# user list
@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_users(request):
    """
    Optimized user listing with caching and filtering.
    Only returns active users (is_active=True)
    Supports:
      - Search by username, email, or mobile_no
      - First-character filtering via 'starts_with' param
      - Pagination
    """
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()  # e.g., /users/?starts_with=A
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Generate cache key
    cache_key_data = f"users_active_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('users_cache_version', 1)
    versioned_cache_key = f"users_{cache_version}_{cache_key}"

    # Try cached response
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Users retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Fetch only active users and optimize DB queries
    queryset = CustomUser.objects.filter(is_active=True).select_related('role').only(
        'id', 'username', 'email', 'mobile', 'role', 'created_at', 'is_active'
    )

    # Apply search filter
    if search_query:
        queryset = queryset.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(mobile__icontains=search_query)
        )

    # Apply first-character filter
    if char_filter:
        queryset = queryset.filter(username__istartswith=char_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = UserListSerializer(page, many=True)

    # Prepare paginated response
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

    # Cache the response (3 minutes)
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Users retrieved successfully",
        "data": cache_data
    }, status=200)


# user edit
@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_user(request, pk):
    """
    Update an existing user with optimized cache invalidation.
    Supports PUT (full update) and PATCH (partial update)
    """
    try:
        user = CustomUser.objects.get(pk=pk)
    except CustomUser.DoesNotExist:
        return Response({
            "status": "error",
            "message": "User not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Determine partial update for PATCH
    partial = request.method == "PATCH"
    serializer = UserDetailSerializer(user, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Optional: Invalidate user list cache
        cache.delete('users_metadata')
        cache.delete_pattern('users_list_*')  # If using Redis pattern cache
        current_version = cache.get('users_cache_version', 1)
        cache.set('users_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "User updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "User update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def user_detail(request, pk):
    """
    Retrieve detailed information of a single user by ID.
    """
    try:
        user = CustomUser.objects.select_related('role').get(pk=pk)
    except CustomUser.DoesNotExist:
        return Response({
            "status": "error",
            "message": "User not found"
        }, status=status.HTTP_404_NOT_FOUND)

    serializer = UserDetailSerializer(user)

    return Response({
        "status": "ok",
        "message": "User retrieved successfully",
        "data": serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_user(request, pk):
    """
    Soft delete (deactivate) a user by setting is_active=False.
    Optimized with cache invalidation.
    """
    try:
        user = CustomUser.objects.get(pk=pk)
    except CustomUser.DoesNotExist:
        return Response({
            "status": "error",
            "message": "User not found"
        }, status=status.HTTP_404_NOT_FOUND)

    if not user.is_active:
        return Response({
            "status": "error",
            "message": "User is already deactivated"
        }, status=status.HTTP_400_BAD_REQUEST)

    # Soft delete (deactivate)
    user.is_active = False
    user.save(update_fields=["is_active"])

    # Cache invalidation
    cache.delete('users_metadata')
    cache.delete_pattern('users_list_*')

    # Increment cache version for consistency
    current_version = cache.get('users_cache_version', 1)
    cache.set('users_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "User deactivated successfully",
        "data": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_active": user.is_active
        }
    }, status=status.HTTP_200_OK)


@api_view(["POST"])
# @throttle_classes([BurstRateThrottle])
def login_user(request):
    """
    Login view - authenticate user, generate JWT tokens, and return user details
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        data = serializer.save()

        # Optional: cache invalidation for session/user cache
        cache.delete(f"user_session_{data['user']['id']}")

        return Response({
            "status": "ok",
            "message": "Login successful",
            "data": data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "Login failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(["POST"])
# @throttle_classes([BurstRateThrottle])
def logout_user(request):
    """
    Logout API - blacklist the refresh token
    """
    try:
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"status": "error", "message": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = RefreshToken(refresh_token)
        token.blacklist()  # ⬅️ adds token to blacklist

        return Response(
            {"status": "ok", "message": "Logout successful"},
            status=status.HTTP_200_OK,
        )
    except TokenError:
        return Response(
            {"status": "error", "message": "Invalid or expired token"},
            status=status.HTTP_400_BAD_REQUEST,
        )