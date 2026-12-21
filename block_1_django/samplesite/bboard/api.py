"""Представления REST API bboard (Django REST Framework + Simple JWT)."""
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Bb, Rubric
from .serializers import BbSerializer, RubricSerializer


class ApiRootView(APIView):
    """Краткая карта API для ручной проверки."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "rubrics": "/bboard/api/rubrics/",
                "bbs": "/bboard/api/bbs/",
                "token": "/bboard/api/token/",
                "token_refresh": "/bboard/api/token/refresh/",
            }
        )


class RubricListAPIView(generics.ListAPIView):
    """GET /bboard/api/rubrics/ — список рубрик (доступен без токена)."""

    queryset = Rubric.objects.all()
    serializer_class = RubricSerializer
    permission_classes = [AllowAny]


class BbListCreateAPIView(generics.ListCreateAPIView):
    """GET /bboard/api/bbs/ — список объявлений; POST — только с JWT."""

    queryset = Bb.objects.select_related("rubric").all()
    serializer_class = BbSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
