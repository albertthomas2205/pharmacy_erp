from django.db.models import Q
from django.core.cache import cache
import hashlib

from rest_framework.decorators import api_view, throttle_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Department, Class,SubClass
from .serializers import (
    DepartmentListSerializer, DepartmentUpsertSerializer,
    ClassListSerializer, ClassUpsertSerializer,SubClassDetailSerializer,SubClassListSerializer
)
from accounts.pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class BurstRateThrottle(UserRateThrottle):
    scope = 'burst'

class SustainedRateThrottle(UserRateThrottle):
    scope = 'sustained'

# Reuse your throttles
class UpdateRateThrottle(UserRateThrottle):
    scope = 'update'

class DeleteRateThrottle(UserRateThrottle):
    scope = 'delete'

# =========================
# Department Views
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_department(request):
    try:
        serializer = DepartmentUpsertSerializer(data=request.data)
        if serializer.is_valid():
            dept = serializer.save()
            cache.delete_pattern("departments_*")
            version = cache.get("departments_cache_version", 1)
            cache.set("departments_cache_version", version + 1)
            return Response({
                "status": "ok",
                "message": "Department created successfully",
                "data": DepartmentListSerializer(dept).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            "status": "error",
            "message": "Department creation failed",
            "data": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def list_departments(request):
    try:
        search_query = request.query_params.get('search', '').strip()
        char_filter = request.query_params.get('starts_with', '').strip()
        page_number = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)

        cache_key_data = f"departments_{search_query}_{char_filter}_{page_number}_{page_size}"
        cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_version = cache.get('departments_cache_version', 1)
        versioned_key = f"departments_{cache_version}_{cache_key}"

        cached = cache.get(versioned_key)
        if cached:
            return Response({
                "status": "ok",
                "message": "Departments fetched successfully (cached)",
                "data": cached
            }, status=status.HTTP_200_OK)

        queryset = Department.objects.filter(is_active=True)
        if search_query:
            queryset = queryset.filter(
                Q(category_code__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(classification__icontains=search_query) |
                Q(allow_billing__icontains=search_query) |
                Q(allow_stock_adj__icontains=search_query) |
                Q(series_name__icontains=search_query) |
                Q(is_active__icontains=search_query) |
                Q(created_at__icontains=search_query)
            )

        if char_filter:
            queryset = queryset.filter(
                Q(category_code__istartswith=char_filter) |
                Q(description__istartswith=char_filter) |
                Q(classification__istartswith=char_filter) |
                Q(allow_billing__istartswith=char_filter) |
                Q(allow_stock_adj__istartswith=char_filter) |
                Q(series_name__istartswith=char_filter) |
                Q(is_active__istartswith=char_filter) |
                Q(created_at__istartswith=char_filter)
            )

        paginator = OptimizedLoopingAdPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = DepartmentListSerializer(page, many=True)
        response_data = paginator.get_paginated_response(serializer.data).data
        cache.set(versioned_key, response_data, timeout=180)

        return Response({
            "status": "ok",
            "message": "Departments fetched successfully",
            "data": response_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
@permission_classes([IsAuthenticated])
def update_department(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
        serializer = DepartmentUpsertSerializer(dept, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            cache.delete_pattern("departments_*")
            version = cache.get("departments_cache_version", 1)
            cache.set("departments_cache_version", version + 1)
            return Response({
                "status": "ok",
                "message": "Department updated successfully",
                "data": DepartmentListSerializer(dept).data
            }, status=status.HTTP_200_OK)
        return Response({
            "status": "error",
            "message": "Department update failed",
            "data": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def department_detail(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
        return Response({
            "status": "ok",
            "message": "Department fetched successfully",
            "data": DepartmentListSerializer(dept).data
        }, status=status.HTTP_200_OK)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
@permission_classes([IsAuthenticated])
def deactivate_department(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
        dept.is_active = not dept.is_active
        dept.save(update_fields=['is_active'])
        cache.delete_pattern("departments_*")
        version = cache.get("departments_cache_version", 1)
        cache.set("departments_cache_version", version + 1)
        message = "Department activated successfully" if dept.is_active else "Department deactivated successfully"
        return Response({
            "status": "ok",
            "message": message,
            "data": None
        }, status=status.HTTP_200_OK)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

# =========================
# Class Views
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_class(request):
    try:
        serializer = ClassUpsertSerializer(data=request.data)
        if serializer.is_valid():
            obj = serializer.save()
            cache.delete_pattern("classes_*")
            version = cache.get("classes_cache_version", 1)
            cache.set("classes_cache_version", version + 1)
            return Response({
                "status": "ok",
                "message": "Class created successfully",
                "data": ClassListSerializer(obj).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            "status": "error",
            "message": "Class creation failed",
            "data": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def list_classes(request):
    try:
        search_query = request.query_params.get('search', '').strip()
        char_filter = request.query_params.get('starts_with', '').strip()
        page_number = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)

        cache_key_data = f"classes_{search_query}_{char_filter}_{page_number}_{page_size}"
        cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_version = cache.get('classes_cache_version', 1)
        versioned_key = f"classes_{cache_version}_{cache_key}"

        cached = cache.get(versioned_key)
        if cached:
            return Response({
                "status": "ok",
                "message": "Classes fetched successfully (cached)",
                "data": cached
            }, status=status.HTTP_200_OK)

        queryset = Class.objects.filter(is_active=True)
        if search_query:
            queryset = queryset.filter(
                Q(sub_category_code__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(category__icontains=search_query) |
                Q(is_active__icontains=search_query) |
                Q(created_at__icontains=search_query)
            )

        if char_filter:
            queryset = queryset.filter(
                Q(sub_category_code__istartswith=char_filter) |
                Q(description__istartswith=char_filter) |
                Q(category__istartswith=char_filter) |
                Q(is_active__istartswith=char_filter) |
                Q(created_at__istartswith=char_filter)
            )

        paginator = OptimizedLoopingAdPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ClassListSerializer(page, many=True)
        response_data = paginator.get_paginated_response(serializer.data).data
        cache.set(versioned_key, response_data, timeout=180)

        return Response({
            "status": "ok",
            "message": "Classes fetched successfully",
            "data": response_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
@permission_classes([IsAuthenticated])
def update_class(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
        serializer = ClassUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            obj = serializer.save()
            cache.delete_pattern("classes_*")
            version = cache.get("classes_cache_version", 1)
            cache.set("classes_cache_version", version + 1)
            return Response({
                "status": "ok",
                "message": "Class updated successfully",
                "data": ClassListSerializer(obj).data
            }, status=status.HTTP_200_OK)
        return Response({
            "status": "error",
            "message": "Class update failed",
            "data": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def class_detail(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
        return Response({
            "status": "ok",
            "message": "Class fetched successfully",
            "data": ClassListSerializer(obj).data
        }, status=status.HTTP_200_OK)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
@permission_classes([IsAuthenticated])
def deactivate_class(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
        obj.is_active = not obj.is_active
        obj.save(update_fields=['is_active'])
        cache.delete_pattern("classes_*")
        version = cache.get("classes_cache_version", 1)
        cache.set("classes_cache_version", version + 1)
        message = "Class activated successfully" if obj.is_active else "Class deactivated successfully"
        return Response({
            "status": "ok",
            "message": message,
            "data": None
        }, status=status.HTTP_200_OK)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)
    

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_subclass(request):
    """
    Create a new SubClass with optimized cache invalidation
    """
    serializer = SubClassDetailSerializer(data=request.data)
    if serializer.is_valid():
        subclass = serializer.save()

        # Efficient cache invalidation
        cache.delete('subclasses_metadata')            # Clear metadata cache
        cache.delete_pattern('subclasses_list_*')      # If using Redis with delete_pattern

        # Increment cache version for all SubClass lists
        current_version = cache.get('subclasses_cache_version', 1)
        cache.set('subclasses_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "SubClass created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "SubClass creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_subclasses(request):
    """
    Optimized SubClass listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active subclasses only (is_updated=True)
    - By `id`
    - By `department`
    - By `class_field`
    - Search by code or description
    """
    search_query = request.query_params.get('search', '').strip()
    department_id = request.query_params.get('department')  # optional filter
    class_id = request.query_params.get('class_field')     # optional filter
    subclass_id = request.query_params.get('id')           # optional filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Unique cache key
    cache_key_data = f"subclasses_active_{search_query}_{department_id}_{class_id}_{subclass_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('subclasses_cache_version', 1)
    versioned_cache_key = f"subclasses_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "SubClasses retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active subclasses
    queryset = SubClass.objects.filter(is_updated=True).select_related('department', 'class_field').only(
        'id', 'sub_class_code', 'description',
        'department', 'department__description',
        'class_field', 'class_field__description',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if subclass_id and subclass_id.isdigit():
        queryset = queryset.filter(id=int(subclass_id))
    if department_id and department_id.isdigit():
        queryset = queryset.filter(department_id=int(department_id))
    if class_id and class_id.isdigit():
        queryset = queryset.filter(class_field_id=int(class_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(sub_class_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(department__description__icontains=search_query) |
            Q(class_field__description__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(department_id=int(search_query)) |
                Q(class_field_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = SubClassListSerializer(page, many=True)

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

    # Cache the response
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "SubClasses retrieved successfully",
        "data": cache_data
    }, status=200)

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_subclass(request, pk):
    """
    Update an existing SubClass with optimized cache invalidation
    """
    try:
        subclass = SubClass.objects.get(pk=pk)
    except SubClass.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SubClass not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = SubClassDetailSerializer(subclass, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('subclasses_metadata')
        cache.delete_pattern('subclasses_list_*')

        # Increment cache version for all SubClass lists
        current_version = cache.get('subclasses_cache_version', 1)
        cache.set('subclasses_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "SubClass updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "SubClass update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_subclass(request, pk):
    """
    Soft delete (deactivate) a SubClass by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        subclass = SubClass.objects.get(pk=pk)
    except SubClass.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SubClass not found"
        }, status=404)

    if not subclass.is_updated:
        return Response({
            "status": "error",
            "message": "SubClass is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    subclass.is_updated = False
    subclass.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('subclasses_metadata')
    cache.delete_pattern('subclasses_list_*')

    # Increment cache version
    current_version = cache.get('subclasses_cache_version', 1)
    cache.set('subclasses_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "SubClass deactivated successfully",
        "data": {
            "id": subclass.id,
            "sub_class_code": subclass.sub_class_code,
            "description": subclass.description,
            "is_updated": subclass.is_updated,
            "department": subclass.department.id if subclass.department else None,
            "class_field": subclass.class_field.id if subclass.class_field else None
        }
    }, status=200)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def subclass_detail(request, pk):
    """
    Retrieve the details of a single SubClass by ID
    Only returns active subclasses (is_updated=True)
    """
    try:
        subclass = SubClass.objects.select_related('department', 'class_field').get(pk=pk, is_updated=True)
    except SubClass.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SubClass not found or inactive"
        }, status=404)

    serializer = SubClassListSerializer(subclass)

    return Response({
        "status": "ok",
        "message": "SubClass details retrieved successfully",
        "data": serializer.data
    }, status=200)