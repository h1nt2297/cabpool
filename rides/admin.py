
from django.contrib import admin
from .models import Cab, Destination, RideRequest

admin.site.register(Destination)
admin.site.register(Cab)
admin.site.register(RideRequest)
# Register your models here.
