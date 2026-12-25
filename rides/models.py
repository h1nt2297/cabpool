from django.db import models
from django.core.exceptions import ValidationError   # top of file
from django.utils import timezone
from django.conf import settings
from django.db import models
from django.db.models import Q


class TimeSlot(models.TextChoices):          # Q3
    MORNING = "MORNING", "Morning"
    AFTERNOON = "AFTERNOON", "Afternoon"
    EVENING = "EVENING", "Evening"
    NIGHT = "NIGHT", "Night"


class Destination(models.Model):             # Q12
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Cab(models.Model):                     # Q13, Q14
    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        DISPATCHED = "DISPATCHED", "Dispatched"

    destination = models.ForeignKey(
        Destination, on_delete=models.PROTECT, related_name="cabs"   # Q24
    )
    date = models.DateField()
    slot = models.CharField(max_length=10, choices=TimeSlot.choices)
    driver_name = models.CharField(max_length=100)
    driver_phone = models.CharField(max_length=15)
    vehicle_number = models.CharField(max_length=20)
    capacity = models.PositiveSmallIntegerField()
    total_fare = models.DecimalField(max_digits=8, decimal_places=2)  # Q16
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    dispatched_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(                                  # Q15
                fields=["vehicle_number", "date", "slot"],
                name="unique_vehicle_per_trip",
            ),
            models.CheckConstraint(
                condition=Q(capacity__gt=0),
                name="cab_capacity_positive",
                violation_error_message="Capacity must be at least 1.",
            ),
            models.CheckConstraint(
                condition=Q(total_fare__gte=0), name="cab_fare_not_negative",
                violation_error_message="Fare can't be negative.",
            ),
        ]

    def __str__(self):
        return f"{self.vehicle_number}: {self.destination} {self.date} {self.slot}"
    
    def clean(self):
        super().clean()
        if self._state.adding and self.date and self.date < timezone.localdate():
            raise ValidationError({"date": "The date can't be in the past."})

        
class RideRequest(models.Model):             # Q17, Q18
    class Status(models.TextChoices):
        WAITING = "WAITING", "Waiting"
        ASSIGNED = "ASSIGNED", "Assigned"
        CANCELLED = "CANCELLED", "Cancelled"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ride_requests"  # Q26
    )
    destination = models.ForeignKey(
        Destination, on_delete=models.PROTECT, related_name="ride_requests"
    )
    date = models.DateField()
    slot = models.CharField(max_length=10, choices=TimeSlot.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WAITING)
    created_at = models.DateTimeField(auto_now_add=True)
    cab = models.ForeignKey(                                          # Q19, Q25
        Cab, on_delete=models.PROTECT, null=True, blank=True, related_name="passengers"
    )
    fare_share = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    class Meta:
        permissions = [("dispatch_cab", "Can dispatch cab")]

        constraints = [
            models.UniqueConstraint(                                  # Q21
                fields=["student", "destination", "date", "slot"],
                condition=Q(status__in=["WAITING", "ASSIGNED"]),
                name="one_active_request_per_trip",
            ),
        ]
        indexes = [
            models.Index(                                             # Q29
                fields=["destination", "date", "slot", "status", "created_at"],
                name="queue_lookup_idx",
            ),
        ]

    def __str__(self):
        return f"{self.student} → {self.destination} {self.date} {self.slot} ({self.status})"

    def clean(self):
            super().clean()
            if self._state.adding and self.date and self.date < timezone.localdate():
                raise ValidationError({"date": "The date can't be in the past."})
    