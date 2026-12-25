from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("requests/new/", views.new_request, name="new_request"),
    path("requests/", views.my_requests, name="my_requests"),
]