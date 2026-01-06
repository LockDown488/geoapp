from rest_framework import serializers
from .models import Point, Message


class PointSerializer(serializers.ModelSerializer):
    class Meta:
        model = Point
        fields = (
            "id",
            "name",
            "latitude",
            "longitude",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = (
            "id",
            "point",
            "text",
            "created_at",
        )
        read_only_fields = ("id", "created_at")
