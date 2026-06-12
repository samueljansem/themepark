import csv

from django.core.management.base import BaseCommand

from bookings.models import Restaurant, TableType


class Command(BaseCommand):
    help = "Import restaurants and table inventory from restaurants.csv"

    def add_arguments(self, parser):
        parser.add_argument("csv_path")

    def handle(self, csv_path, **options):
        with open(csv_path, newline="") as f:
            for row in csv.DictReader(f):
                restaurant, _ = Restaurant.objects.get_or_create(
                    name=row["restaurant_name"].strip(),
                    defaults={"location": row["location"].strip()},
                )
                TableType.objects.update_or_create(
                    restaurant=restaurant,
                    capacity=int(row["table_size"]),
                    defaults={"quantity": int(row["table_count"])},
                )
        self.stdout.write(self.style.SUCCESS("Import complete."))
