from django.contrib.gis.geos import Point as GEOSPoint
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Point, Message
from .serializers import PointSerializer, MessageSerializer


class PointCreateView(generics.CreateAPIView):
    queryset = Point.objects.all()
    serializer_class = PointSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class MessageCreateView(generics.CreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="latitude",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            description="Широта точки поиска",
            required=True,
        ),
        OpenApiParameter(
            name="longitude",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            description="Долгота точки поиска",
            required=True,
        ),
        OpenApiParameter(
            name="radius",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            description="Радиус поиска в километрах",
            required=True,
        ),
    ]
)
class PointSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            latitude = float(request.query_params.get("latitude"))
            longitude = float(request.query_params.get("longitude"))
            radius = float(request.query_params.get("radius"))
        except (TypeError, ValueError):
            return Response(
                {"error": "latitude, longitude и radius обязательны и должны быть числами"},
                status=400,
            )

        user_location = GEOSPoint(longitude, latitude, srid=4326)

        # Используем GeoDjango для поиска по расстоянию
        points = Point.objects.filter(
            location__distance_lte=(user_location, D(km=radius))
        ).annotate(
            distance=Distance('location', user_location)
        ).order_by('distance')

        serializer = PointSerializer(points, many=True)
        return Response(serializer.data)


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="latitude",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            required=True,
            description="Широта точки поиска",
        ),
        OpenApiParameter(
            name="longitude",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            required=True,
            description="Долгота точки поиска",
        ),
        OpenApiParameter(
            name="radius",
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            required=True,
            description="Радиус поиска в километрах",
        ),
    ]
)
class MessageSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            latitude = float(request.query_params.get("latitude"))
            longitude = float(request.query_params.get("longitude"))
            radius = float(request.query_params.get("radius"))
        except (TypeError, ValueError):
            return Response(
                {"error": "latitude, longitude и radius обязательны и должны быть числами"},
                status=400,
            )

        user_location = GEOSPoint(longitude, latitude, srid=4326)

        messages = Message.objects.select_related("point").filter(
            point__location__distance_lte=(user_location, D(km=radius))
        ).annotate(
            distance=Distance('point__location', user_location)
        ).order_by('distance')

        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)
