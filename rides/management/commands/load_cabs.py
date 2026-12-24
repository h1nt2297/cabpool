import json
from datetime import date
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from rides.models import Cab, Destination


class Command(BaseCommand):
    help = "Load cabs from a JSON file. Skips bad rows and existing cabs."

    def add_arguments(self, parser):
        parser.add_argument("path", help="Path to the JSON file")

    def handle(self, *args, **options):
        try:
            with open(options["path"]) as f:
                rows = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise CommandError(f"Could not read {options['path']}: {e}")

        created = skipped = 0

        for i, row in enumerate(rows, start=1):
            try:
                destination = Destination.objects.filter(name=row["destination"]).first()
                if destination is None:
                    raise ValueError(f"unknown destination '{row['destination']}'")                
                fare = Decimal(row["total_fare"])
                cab_date = date.fromisoformat(row["date"])
                
                if (Cab.objects.filter(vehicle_number = row["vehicle_number"],date = cab_date, slot = row["slot"])).exists():
                    self.stdout.write(f"Row {i}: skipped (already exists)")                    
                    skipped += 1
                    continue
                cab = Cab(destination=destination,date = cab_date, total_fare= fare, driver_name = row["driver_name"], driver_phone = row["driver_phone"], vehicle_number = row["vehicle_number"], slot = row["slot"], capacity = row["capacity"])
                cab.full_clean()
                cab.save()
                created += 1
            except KeyError as e:
                self.stderr.write(f"Row {i}: skipped (missing field {e})")
                skipped += 1
            except (ValueError, InvalidOperation) as e:
                self.stderr.write(f"Row {i}: skipped (bad value: {e})")
                skipped += 1
            except ValidationError as e:
                self.stderr.write(f"Row {i}: skipped ({'; '.join(e.messages)})")
                skipped += 1      

        self.stdout.write(self.style.SUCCESS(f"Done: {created} created, {skipped} skipped."))