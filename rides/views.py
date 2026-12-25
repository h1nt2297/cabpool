from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone

from accounts.decorators import onboarding_required

from .models import Cab, RideRequest, TimeSlot
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render

from .forms import RideRequestForm

SLOT_ORDER = [slot.value for slot in TimeSlot]


@login_required
@onboarding_required
def home(request):
    today = timezone.localdate()

    waiting_rows = (
        RideRequest.objects
        .filter(status=RideRequest.Status.WAITING, date__gte=today)
        .values("destination__name", "date", "slot")
        .annotate(waiting=Count("id"))
    )

    cabs = (
        Cab.objects
        .filter(date__gte=today)
        .select_related("destination")
        .annotate(filled=Count(
            "passengers",
            filter=Q(passengers__status=RideRequest.Status.ASSIGNED),
        ))
        .order_by("vehicle_number")
    )

    trips = {}

    def get_trip(name, date, slot):
        key = (name, date, slot)
        if key not in trips:
            trips[key] = {
                "destination": name,
                "date": date,
                "slot": TimeSlot(slot).label,
                "slot_value": slot,
                "waiting": 0,
                "cabs": [],
            }
        return trips[key]

    for row in waiting_rows:
        get_trip(row["destination__name"], row["date"], row["slot"])["waiting"] = row["waiting"]

    for cab in cabs:
        get_trip(cab.destination.name, cab.date, cab.slot)["cabs"].append(cab)

    trip_list = sorted(
        trips.values(),
        key=lambda t: (t["date"], SLOT_ORDER.index(t["slot_value"]), t["destination"]),
    )
    return render(request, "rides/home.html", {"trips": trip_list})

def new_request(request):
    if request.user.joining_year is None:
        messages.error(request, "Only students with an f-series BITS email can request rides.")
        return redirect("home")

    if request.method == "POST":
        form = RideRequestForm(request.POST)
        if form.is_valid():
            ride = form.save(commit=False)
            ride.student = request.user
            try:
                with transaction.atomic():
                    ride.save()
            except IntegrityError:
                form.add_error(None, "You already have an active request for this trip.")
            else:
                messages.success(request, "Ride requested.")
                return redirect("home")
    else:
        form = RideRequestForm()

    return render(request, "rides/new_request.html", {"form": form})
