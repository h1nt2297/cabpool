from .models import RideRequest

QUEUE_ORDER = ["student__joining_year", "created_at", "id"]


def trip_queue(destination, date, slot):
    """Waiting requests for one trip, in the order seats are handed out."""
    return (
        RideRequest.objects
        .filter(status=RideRequest.Status.WAITING, destination=destination, date=date, slot=slot)
        .order_by(*QUEUE_ORDER)
    )