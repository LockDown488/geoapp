from django.contrib import admin
from .models import Point, Message


@admin.register(Point)
class PointAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "latitude", "longitude", "owner", "created_at")
    search_fields = ("name",)
    list_filter = ("created_at",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "point", "author", "created_at")
    search_fields = ("text",)
    list_filter = ("created_at",)
