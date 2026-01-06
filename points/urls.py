from django.urls import path
from .views import PointCreateView, MessageCreateView, PointSearchView, MessageSearchView

urlpatterns = [
    path("points/", PointCreateView.as_view()),
    path("points/messages/", MessageCreateView.as_view()),
    path("points/search/", PointSearchView.as_view()),
    path("points/messages/search/", MessageSearchView.as_view())
]
