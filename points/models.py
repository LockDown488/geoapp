from django.contrib.gis.db import models as gis_models
from django.db import models
from django.contrib.auth.models import User


class Point(models.Model):
    name = models.CharField(max_length=255)
    location = gis_models.PointField(geography=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.location.y}, {self.location.x})"

class Message(models.Model):
    point = models.ForeignKey(Point, related_name="messages", on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message #{self.id} to Point #{self.point_id}"
