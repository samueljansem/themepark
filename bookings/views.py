from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import BookingForm
from .services import NoTableAvailable, create_booking


def book_table(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
    else:
        form = BookingForm()

    if request.method == "POST" and form.is_valid():
        try:
            booking = create_booking(
                restaurant=form.cleaned_data["restaurant"],
                guest_name=form.cleaned_data["guest_name"],
                guest_email=form.cleaned_data["guest_email"],
                visit_date=form.cleaned_data["visit_date"],
                visit_time=form.cleaned_data["visit_time"],
                party_size=form.cleaned_data["party_size"],
            )
            messages.success(
                request,
                f"Booked a table for {booking.party_size} at "
                f"{booking.restaurant.name} on {booking.visit_date} "
                f"at {booking.visit_time}.",
            )
            return redirect("booking_success")
        except NoTableAvailable as exc:
            form.add_error(None, str(exc))

    return render(request, "bookings/book_table.html", {"form": form})


def booking_success(request):
    return render(request, "bookings/booking_success.html")
