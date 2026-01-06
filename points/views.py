from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .utils import haversine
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
        serializer.save(owner=self.request.user)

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

        points = Point.objects.all()
        result = []

        for point in points:
            distance = haversine(
                latitude,
                longitude,
                point.latitude,
                point.longitude,
            )
            if distance <= radius:
                result.append(point)

        serializer = PointSerializer(result, many=True)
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

        messages = Message.objects.select_related("point").all()
        result = []

        for message in messages:
            point = message.point
            distance = haversine(
                latitude,
                longitude,
                point.latitude,
                point.longitude,
            )
            if distance <= radius:
                result.append(message)

        serializer = MessageSerializer(result, many=True)
        return Response(serializer.data)
