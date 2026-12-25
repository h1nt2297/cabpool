from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

COORDINATOR_PERMISSIONS = [
    "add_cab", "change_cab", "delete_cab", "view_cab", "dispatch_cab",
    "add_destination", "change_destination", "delete_destination", "view_destination",
    "view_riderequest",
]


class Command(BaseCommand):
    help = "Create the Coordinator group with its permissions. Safe to run repeatedly."

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name="Coordinator")
        perms = Permission.objects.filter(
            content_type__app_label="rides", codename__in=COORDINATOR_PERMISSIONS
        )
        group.permissions.set(perms)
        self.stdout.write(self.style.SUCCESS(
            f"Coordinator group ready with {perms.count()} of {len(COORDINATOR_PERMISSIONS)} permissions."
        ))