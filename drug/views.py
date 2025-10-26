from django.db.models import Q
from django.core.cache import cache
import hashlib

from rest_framework.decorators import api_view, throttle_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Drug, DrugManufacturer, Strength
from .serializers import (
    DrugListSerializer, DrugUpsertSerializer,
    DrugManufacturerListSerializer, DrugManufacturerUpsertSerializer,
    StrengthListSerializer, StrengthUpsertSerializer
)
from accounts.pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'

# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'

# Reuse your throttles
# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'

# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'

# =========================
# DRUG VIEWS
# =========================
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_drug(request):
    try:
        serializer = DrugUpsertSerializer(data=request.data)
        if serializer.is_valid():
            obj = serializer.save()
            cache.delete_pattern("drugs_*")
            version = cache.get("drugs_cache_version", 1)
            cache.set("drugs_cache_version", version + 1)
            return Response({
                "status": "ok",
                "message": "Drug created successfully",
                "data": DrugListSerializer(obj).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            "status": "error",
            "message": "Drug creation failed",
            "data": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def list_drugs(request):
    try:
        search_query = request.query_params.get('search', '').strip()
        char_filter = request.query_params.get('starts_with', '').strip()
        page_number = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)

        cache_key_data = f"drugs_{search_query}_{char_filter}_{page_number}_{page_size}"
        cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_version = cache.get('drugs_cache_version', 1)
        versioned_key = f"drugs_{cache_version}_{cache_key}"

        cached = cache.get(versioned_key)
        if cached:
            return Response({
                "status": "ok",
                "message": "Drugs fetched successfully (cached)",
                "data": cached
            }, status=status.HTTP_200_OK)

        queryset = Drug.objects.filter(is_active=True)
        if search_query:
            queryset = queryset.filter(
                Q(drug_code__icontains=search_query) |
                Q(drug_name__icontains=search_query) |
                Q(pregnancy__icontains=search_query) |
                Q(lactation__icontains=search_query) |
                Q(lab__icontains=search_query) |
                Q(food__icontains=search_query) |
                Q(is_updated__icontains=search_query) |
                Q(is_active__icontains=search_query) |
                Q(created_at__icontains=search_query)
            )

        if char_filter:
            queryset = queryset.filter(
                Q(drug_code__istartswith=char_filter) |
                Q(drug_name__istartswith=char_filter) |
                Q(pregnancy__istartswith=char_filter) |
                Q(lactation__istartswith=char_filter) |
                Q(lab__istartswith=char_filter) |
                Q(food__istartswith=char_filter) |
                Q(is_updated__istartswith=char_filter) |
                Q(is_active__istartswith=char_filter) |
                Q(created_at__istartswith=char_filter)
            )

        paginator = OptimizedLoopingAdPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = DrugListSerializer(page, many=True)
        response_data = paginator.get_paginated_response(serializer.data).data
        cache.set(versioned_key, response_data, timeout=180)

        return Response({
            "status": "ok",
            "message": "Drugs fetched successfully",
            "data": response_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
@permission_classes([IsAuthenticated])
def update_drug(request, pk):
    try:
        obj = Drug.objects.get(pk=pk)
        serializer = DrugUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            cache.delete_pattern("drugs_*")
            version = cache.get("drugs_cache_version", 1)
            cache.set("drugs_cache_version", version + 1)
            return Response({"status": "ok", "message": "Drug updated successfully", "data": DrugListSerializer(obj).data})
        return Response({"status": "error", "message": "Drug update failed", "data": serializer.errors}, status=400)
    except Drug.DoesNotExist:
        return Response({"status": "error", "message": "Drug not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def drug_detail(request, pk):
    try:
        obj = Drug.objects.get(pk=pk)
        return Response({"status": "ok", "message": "Drug fetched successfully", "data": DrugListSerializer(obj).data})
    except Drug.DoesNotExist:
        return Response({"status": "error", "message": "Drug not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
@permission_classes([IsAuthenticated])
def deactivate_drug(request, pk):
    try:
        obj = Drug.objects.get(pk=pk)
        obj.is_active = not obj.is_active
        obj.save(update_fields=['is_active'])
        cache.delete_pattern("drugs_*")
        version = cache.get("drugs_cache_version", 1)
        cache.set("drugs_cache_version", version + 1)
        message = "Drug activated successfully" if obj.is_active else "Drug deactivated successfully"
        return Response({"status": "ok", "message": message, "data": None})
    except Drug.DoesNotExist:
        return Response({"status": "error", "message": "Drug not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

# =========================
# DRUG MANUFACTURER VIEWS
# =========================
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_drug_manufacturer(request):
    try:
        serializer = DrugManufacturerUpsertSerializer(data=request.data)
        if serializer.is_valid():
            obj = serializer.save()
            cache.delete_pattern("drug_manufacturers_*")
            version = cache.get("drug_manufacturers_cache_version", 1)
            cache.set("drug_manufacturers_cache_version", version + 1)
            return Response({"status": "ok", "message": "Manufacturer created successfully", "data": DrugManufacturerListSerializer(obj).data})
        return Response({"status": "error", "message": "Creation failed", "data": serializer.errors}, status=400)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def list_drug_manufacturers(request):
    try:
        search_query = request.query_params.get('search', '').strip()
        char_filter = request.query_params.get('starts_with', '').strip()
        page_number = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)

        cache_key_data = f"drug_manufacturers_{search_query}_{char_filter}_{page_number}_{page_size}"
        cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_version = cache.get('drug_manufacturers_cache_version', 1)
        versioned_key = f"drug_manufacturers_{cache_version}_{cache_key}"

        cached = cache.get(versioned_key)
        if cached:
            return Response({"status": "ok", "message": "Manufacturers fetched successfully (cached)", "data": cached})

        queryset = DrugManufacturer.objects.filter(is_active=True)
        if search_query:
            queryset = queryset.filter(
                Q(drug_mfr_code__icontains=search_query) |
                Q(drug_mfr_name__icontains=search_query) |
                Q(is_updated__icontains=search_query) |
                Q(is_active__icontains=search_query) |
                Q(created_at__icontains=search_query)
            )

        if char_filter:
            queryset = queryset.filter(
                Q(drug_mfr_code__istartswith=char_filter) |
                Q(drug_mfr_name__istartswith=char_filter) |
                Q(is_updated__istartswith=char_filter) |
                Q(is_active__istartswith=char_filter) |
                Q(created_at__istartswith=char_filter)
            )
        paginator = OptimizedLoopingAdPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = DrugManufacturerListSerializer(page, many=True)
        response_data = paginator.get_paginated_response(serializer.data).data
        cache.set(versioned_key, response_data, timeout=180)

        return Response({"status": "ok", "message": "Manufacturers fetched successfully", "data": response_data})
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
@permission_classes([IsAuthenticated])
def update_drug_manufacturer(request, pk):
    try:
        obj = DrugManufacturer.objects.get(pk=pk)
        serializer = DrugManufacturerUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            cache.delete_pattern("drug_manufacturers_*")
            version = cache.get("drug_manufacturers_cache_version", 1)
            cache.set("drug_manufacturers_cache_version", version + 1)
            return Response({"status": "ok", "message": "Manufacturer updated successfully", "data": DrugManufacturerListSerializer(obj).data})
        return Response({"status": "error", "message": "Update failed", "data": serializer.errors}, status=400)
    except DrugManufacturer.DoesNotExist:
        return Response({"status": "error", "message": "Manufacturer not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def drug_manufacturer_detail(request, pk):
    try:
        obj = DrugManufacturer.objects.get(pk=pk)
        return Response({"status": "ok", "message": "Manufacturer fetched successfully", "data": DrugManufacturerListSerializer(obj).data})
    except DrugManufacturer.DoesNotExist:
        return Response({"status": "error", "message": "Manufacturer not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
@permission_classes([IsAuthenticated])
def deactivate_drug_manufacturer(request, pk):
    try:
        obj = DrugManufacturer.objects.get(pk=pk)
        obj.is_active = not obj.is_active
        obj.save(update_fields=['is_active'])
        cache.delete_pattern("drug_manufacturers_*")
        version = cache.get("drug_manufacturers_cache_version", 1)
        cache.set("drug_manufacturers_cache_version", version + 1)
        message = "Manufacturer activated successfully" if obj.is_active else "Manufacturer deactivated successfully"
        return Response({"status": "ok", "message": message, "data": None})
    except DrugManufacturer.DoesNotExist:
        return Response({"status": "error", "message": "Manufacturer not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

# =========================
# STRENGTH VIEWS
# =========================
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
@permission_classes([IsAuthenticated])
def create_strength(request):
    try:
        serializer = StrengthUpsertSerializer(data=request.data)
        if serializer.is_valid():
            obj = serializer.save()
            cache.delete_pattern("strengths_*")
            version = cache.get("strengths_cache_version", 1)
            cache.set("strengths_cache_version", version + 1)
            return Response({"status": "ok", "message": "Strength created successfully", "data": StrengthListSerializer(obj).data})
        return Response({"status": "error", "message": "Creation failed", "data": serializer.errors}, status=400)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def list_strengths(request):
    try:
        search_query = request.query_params.get('search', '').strip()
        char_filter = request.query_params.get('starts_with', '').strip()
        page_number = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)

        cache_key_data = f"strengths_{search_query}_{char_filter}_{page_number}_{page_size}"
        cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_version = cache.get('strengths_cache_version', 1)
        versioned_key = f"strengths_{cache_version}_{cache_key}"

        cached = cache.get(versioned_key)
        if cached:
            return Response({"status": "ok", "message": "Strengths fetched successfully (cached)", "data": cached})

        queryset = Strength.objects.filter(is_active=True)
        if search_query:
            queryset = queryset.filter(
                Q(strength_code__icontains=search_query) |
                Q(strength__icontains=search_query) |
                Q(is_updated__icontains=search_query) |
                Q(is_active__icontains=search_query) |
                Q(created_at__icontains=search_query)
            )

        if char_filter:
            queryset = queryset.filter(
                Q(strength_code__istartswith=char_filter) |
                Q(strength__istartswith=char_filter) |
                Q(is_updated__istartswith=char_filter) |
                Q(is_active__istartswith=char_filter) |
                Q(created_at__istartswith=char_filter)
            )

        paginator = OptimizedLoopingAdPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = StrengthListSerializer(page, many=True)
        response_data = paginator.get_paginated_response(serializer.data).data
        cache.set(versioned_key, response_data, timeout=180)

        return Response({"status": "ok", "message": "Strengths fetched successfully", "data": response_data})
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
@permission_classes([IsAuthenticated])
def update_strength(request, pk):
    try:
        obj = Strength.objects.get(pk=pk)
        serializer = StrengthUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            cache.delete_pattern("strengths_*")
            version = cache.get("strengths_cache_version", 1)
            cache.set("strengths_cache_version", version + 1)
            return Response({"status": "ok", "message": "Strength updated successfully", "data": StrengthListSerializer(obj).data})
        return Response({"status": "error", "message": "Update failed", "data": serializer.errors}, status=400)
    except Strength.DoesNotExist:
        return Response({"status": "error", "message": "Strength not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
@permission_classes([IsAuthenticated])
def strength_detail(request, pk):
    try:
        obj = Strength.objects.get(pk=pk)
        return Response({"status": "ok", "message": "Strength fetched successfully", "data": StrengthListSerializer(obj).data})
    except Strength.DoesNotExist:
        return Response({"status": "error", "message": "Strength not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
@permission_classes([IsAuthenticated])
def deactivate_strength(request, pk):
    try:
        obj = Strength.objects.get(pk=pk)
        obj.is_active = not obj.is_active
        obj.save(update_fields=['is_active'])
        cache.delete_pattern("strengths_*")
        version = cache.get("strengths_cache_version", 1)
        cache.set("strengths_cache_version", version + 1)
        message = "Strength activated successfully" if obj.is_active else "Strength deactivated successfully"
        return Response({"status": "ok", "message": message, "data": None})
    except Strength.DoesNotExist:
        return Response({"status": "error", "message": "Strength not found", "data": None}, status=404)
    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)
