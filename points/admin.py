from django.contrib import admin
from .models import Point, Message

@admin.register(Point)
class PointAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'location', 'owner', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'point', 'text', 'author', 'created_at')
    list_filter = ('created_at',)

