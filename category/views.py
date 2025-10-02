from django.db.models import Q
from django.core.cache import cache
import hashlib

from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status

from .models import Department, Class
from .serializers import (
    DepartmentListSerializer, DepartmentUpsertSerializer,
    ClassListSerializer, ClassUpsertSerializer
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
def create_department(request):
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


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_departments(request):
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

    queryset = Department.objects.all()

    if search_query:
        queryset = queryset.filter(
            Q(category_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(classification__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(category_code__istartswith=char_filter)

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


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_department(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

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


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def department_detail(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

    return Response({
        "status": "ok",
        "message": "Department fetched successfully",
        "data": DepartmentListSerializer(dept).data
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_department(request, pk):
    try:
        dept = Department.objects.get(pk=pk)
    except Department.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Department not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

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

# =========================
# Class Views
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_class(request):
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


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_classes(request):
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

    queryset = Class.objects.all()

    if search_query:
        queryset = queryset.filter(
            Q(sub_category_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(sub_category_code__istartswith=char_filter)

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


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_class(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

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


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def class_detail(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

    return Response({
        "status": "ok",
        "message": "Class fetched successfully",
        "data": ClassListSerializer(obj).data
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_class(request, pk):
    try:
        obj = Class.objects.get(pk=pk)
    except Class.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Class not found",
            "data": None
        }, status=status.HTTP_404_NOT_FOUND)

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
