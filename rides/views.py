from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from .queue import QUEUE_ORDER
from accounts.decorators import onboarding_required

from .models import Cab, RideRequest, TimeSlot
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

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


@login_required
@onboarding_required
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
                return redirect("my_requests")
    else:
        form = RideRequestForm()

    return render(request, "rides/new_request.html", {"form": form})

def ordinal(n):
    if n%100 in (11,12,13):
        suffix = 'th'
    elif n%10 ==1:
        suffix  = 'st'
    elif n%10 ==2:
        suffix  = 'nd'
    elif n%10 ==3:
        suffix  = 'rd'
    elif n%10 in (4,5,6,7,8,9,0):
        suffix  = 'th'
    return f'{n}{suffix}'
    


@login_required
@onboarding_required
def my_requests(request):
    requests_list = list(
        RideRequest.objects
        .filter(student=request.user)
        .select_related("destination", "cab")
        .order_by("-date", "-created_at")
    )

    waiting = [r for r in requests_list if r.status == RideRequest.Status.WAITING]
    if waiting:
        trips = Q()
        for r in waiting:
            trips |= Q(destination_id=r.destination_id, date=r.date, slot=r.slot)

        queue = (
            RideRequest.objects
            .filter(trips, status=RideRequest.Status.WAITING)
            .order_by(*QUEUE_ORDER)
            .values_list("id", "destination_id", "date", "slot")
        )

        position_of = {}
        size_of = {}
        for req_id, dest_id, date, slot in queue:
            key = (dest_id, date, slot)
            size_of[key] = size_of.get(key, 0) + 1
            position_of[req_id] = size_of[key]

        for r in waiting:
            r.position = ordinal(position_of[r.id])
            r.queue_size = size_of[(r.destination_id, r.date, r.slot)]

    return render(request, "rides/my_requests.html", {"requests": requests_list})

@login_required
@onboarding_required
def edit_request(request, pk):
    ride = get_object_or_404(
        RideRequest, pk=pk, student=request.user, status=RideRequest.Status.WAITING
    )
    if request.method == "POST":
        form = RideRequestForm(request.POST, instance=ride)
        if form.is_valid():
            ride = form.save(commit=False)
            if form.has_changed():
                ride.created_at = timezone.now()
            try:
                with transaction.atomic():
                    ride.save()
            except IntegrityError:
                form.add_error(None, "You already have an active request for this trip.")
            else:
                messages.success(request, "Request updated.")
                return redirect("my_requests")
    else:
        form = RideRequestForm(instance=ride)
    return render(request, "rides/new_request.html", {"form": form, "editing": True})


@require_POST
@login_required
@onboarding_required
def cancel_request(request, pk):
    cancelled = RideRequest.objects.filter(
        pk=pk, student=request.user, status=RideRequest.Status.WAITING
    ).update(status=RideRequest.Status.CANCELLED)
    if cancelled:
        messages.success(request, "Request cancelled.")
    else:
        messages.error(request, "That request can't be cancelled. It may already have a cab.")
    return redirect("my_requests")