from django.db import transaction

from .models import Booking, TableType


class NoTableAvailable(Exception):
    pass


@transaction.atomic
def create_booking(
    *, restaurant, guest_name, guest_email, visit_date, visit_time, party_size
):
    # Lock this restaurant's table types so concurrent requests serialize here.
    table_types = (
        TableType.objects.select_for_update()
        .filter(restaurant=restaurant, capacity__gte=party_size)
        .order_by("capacity")  # best fit first: smallest table that fits
    )

    for table_type in table_types:
        booked = Booking.objects.filter(
            table_type=table_type,
            visit_date=visit_date,
            visit_time=visit_time,
        ).count()
        if booked < table_type.quantity:
            return Booking.objects.create(
                restaurant=restaurant,
                table_type=table_type,
                guest_name=guest_name,
                guest_email=guest_email,
                visit_date=visit_date,
                visit_time=visit_time,
                party_size=party_size,
            )

    raise NoTableAvailable(
        f"No table for {party_size} guests at {restaurant.name} "
        f"on {visit_date} at {visit_time}."
    )
