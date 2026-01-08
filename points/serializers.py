from rest_framework import serializers
from django.contrib.gis.geos import Point as GEOSPoint
from .models import Point, Message


class PointSerializer(serializers.ModelSerializer):
    latitude = serializers.FloatField(write_only=True)
    longitude = serializers.FloatField(write_only=True)

    class Meta:
        model = Point
        fields = ("id", "name", "latitude", "longitude", "created_at")
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        lat = validated_data.pop('latitude')
        lon = validated_data.pop('longitude')
        validated_data['location'] = GEOSPoint(lon, lat, srid=4326)
        return super().create(validated_data)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['latitude'] = instance.location.y
        representation['longitude'] = instance.location.x
        return representation


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("id", "point", "text", "created_at")
        read_only_fields = ("id", "created_at")
