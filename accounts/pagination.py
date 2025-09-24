from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.core.paginator import Paginator, EmptyPage

class OptimizedLoopingAdPagination(PageNumberPagination):
    page_size = 20  # Increased default page size for fewer requests
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_param = 'page'

    def __init__(self):
        super().__init__()
        self._cache_version = 'v1'  # Cache version for easy invalidation

    def paginate_queryset(self, queryset, request, view=None):
        """
        Optimized pagination with efficient query handling
        """
        self.request = request
        page_size = self.get_page_size(request)
        
        if not page_size:
            return []

        # Use Django's efficient count() for large tables
        paginator = Paginator(queryset, page_size)
        page_number = request.query_params.get(self.page_query_param, 1)

        try:
            page_number = int(page_number)
        except (TypeError, ValueError):
            page_number = 1

        total_pages = paginator.num_pages

        # Handle empty results efficiently
        if total_pages == 0:
            return []

        # Normalize page number
        if page_number < 1:
            page_number = 1
        elif page_number > total_pages:
            page_number = total_pages

        try:
            self.page = paginator.page(page_number)
        except EmptyPage:
            self.page = paginator.page(1)

        return list(self.page)

    def get_paginated_response(self, data):
        if not hasattr(self, 'page') or self.page is None:
            return Response({
                'count': 0,
                'total_pages': 0,
                'current_page': 1,
                'page_size': self.get_page_size(self.request) or self.page_size,
                'next': None,
                'previous': None,
                'results': []
            })

        return Response({
            'count': self.page.paginator.count,
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'page_size': self.get_page_size(self.request),
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })

    def get_next_link(self):
        if not self.page or not self.page.has_next():
            return self._get_first_page_link()
        return super().get_next_link()

    def get_previous_link(self):
        if not self.page or not self.page.has_previous():
            return self._get_last_page_link()
        return super().get_previous_link()

    def _get_first_page_link(self):
        url = self.request.build_absolute_uri()
        query = self.request.GET.copy()
        query[self.page_query_param] = 1
        return f"{url.split('?')[0]}?{query.urlencode()}"

    def _get_last_page_link(self):
        url = self.request.build_absolute_uri()
        query = self.request.GET.copy()
        query[self.page_query_param] = self.page.paginator.num_pages if self.page else 1
        return f"{url.split('?')[0]}?{query.urlencode()}"