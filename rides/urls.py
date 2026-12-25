from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("requests/new/", views.new_request, name="new_request"),
    path("requests/", views.my_requests, name="my_requests"),
        path("requests/<int:pk>/edit/", views.edit_request, name="edit_request"),
    path("requests/<int:pk>/cancel/", views.cancel_request, name="cancel_request"),
]