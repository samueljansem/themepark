from django.db import models


class Restaurant(models.Model):
    name = models.CharField(max_length=120, unique=True)
    location = models.CharField(max_length=120)  # e.g. "Space Port", "Jungle Trails"

    def __str__(self):
        return f"{self.name} ({self.location})"


class TableType(models.Model):
    """A class of tables at a restaurant, e.g. 10 four-seaters."""

    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="table_types"
    )
    capacity = models.PositiveSmallIntegerField()
    quantity = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["restaurant", "capacity"], name="unique_capacity_per_restaurant"
            )
        ]
        ordering = ["capacity"]

    def __str__(self):
        return f"{self.restaurant.name}: {self.quantity}× table for {self.capacity}"


class Booking(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.PROTECT, related_name="bookings"
    )
    table_type = models.ForeignKey(
        TableType, on_delete=models.PROTECT, related_name="bookings"
    )
    guest_name = models.CharField(max_length=120)
    guest_email = models.EmailField()
    visit_date = models.DateField()
    visit_time = models.TimeField()
    party_size = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["restaurant", "visit_date", "visit_time"])]

    def __str__(self):
        return (
            f"{self.guest_name} ({self.party_size}) @ {self.restaurant.name} "
            f"{self.visit_date} {self.visit_time}"
        )
