from django.contrib import admin
from .models import Cab, Destination, RideRequest


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    list_filter = ["is_active"]


@admin.register(Cab)
class CabAdmin(admin.ModelAdmin):
    list_display = ["vehicle_number", "destination", "date", "slot", "capacity", "total_fare", "status"]
    list_filter = ["status", "destination", "slot", "date"]
    search_fields = ["vehicle_number", "driver_name"]


@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ["student", "destination", "date", "slot", "status", "created_at", "cab"]
    list_filter = ["status", "destination", "slot", "date"]
    search_fields = ["student__email"]
    list_select_related = ["student", "destination", "cab"]
    actions = ["cancel_waiting_requests"]

    @admin.action(description="Cancel selected waiting requests")
    def cancel_waiting_requests(self, request, queryset):
        count = queryset.filter(status=RideRequest.Status.WAITING).update(status =RideRequest.Status.CANCELLED)
        self.message_user(request,f"Cancelled {count} waiting requests")