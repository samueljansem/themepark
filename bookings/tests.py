import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, Restaurant, TableType
from .services import NoTableAvailable, create_booking


class BookingServiceTests(TestCase):
    def setUp(self):
        self.restaurant = Restaurant.objects.create(
            name="Galactic Grill", location="Space Port"
        )
        self.two_top = TableType.objects.create(
            restaurant=self.restaurant, capacity=2, quantity=1
        )
        self.four_top = TableType.objects.create(
            restaurant=self.restaurant, capacity=4, quantity=1
        )
        self.eight_top = TableType.objects.create(
            restaurant=self.restaurant, capacity=8, quantity=1
        )
        self.visit_date = timezone.localdate() + datetime.timedelta(days=1)
        self.visit_time = datetime.time(19, 0)

    def book(self, party_size, time=None):
        return create_booking(
            restaurant=self.restaurant,
            guest_name="Guest",
            guest_email="guest@example.com",
            visit_date=self.visit_date,
            visit_time=time or self.visit_time,
            party_size=party_size,
        )

    def test_assigns_smallest_table_that_fits(self):
        booking = self.book(party_size=2)
        self.assertEqual(booking.table_type, self.two_top)

    def test_escalates_to_larger_table_when_smaller_full(self):
        self.book(party_size=2)  # takes the only two-top
        booking = self.book(party_size=2)
        self.assertEqual(booking.table_type, self.four_top)

    def test_party_larger_than_any_table_rejected(self):
        with self.assertRaises(NoTableAvailable):
            self.book(party_size=9)

    def test_fully_booked_slot_rejected(self):
        self.book(party_size=2)
        self.book(party_size=2)
        self.book(party_size=2)  # two-top, four-top, eight-top all taken
        with self.assertRaises(NoTableAvailable):
            self.book(party_size=2)
        self.assertEqual(Booking.objects.count(), 3)

    def test_other_time_slot_unaffected(self):
        self.book(party_size=2)
        booking = self.book(party_size=2, time=datetime.time(21, 0))
        self.assertEqual(booking.table_type, self.two_top)


class BookingViewTests(TestCase):
    def setUp(self):
        self.restaurant = Restaurant.objects.create(
            name="Safari Bites", location="Jungle Trails"
        )
        TableType.objects.create(restaurant=self.restaurant, capacity=4, quantity=1)
        self.valid_data = {
            "guest_name": "Sam",
            "guest_email": "sam@example.com",
            "visit_date": (timezone.localdate() + datetime.timedelta(days=1)).isoformat(),
            "visit_time": "19:00",
            "party_size": 3,
            "restaurant": self.restaurant.pk,
        }

    def test_valid_submission_creates_booking(self):
        response = self.client.post(reverse("book_table"), self.valid_data)
        self.assertRedirects(response, reverse("booking_success"))
        self.assertEqual(Booking.objects.count(), 1)

    def test_missing_fields_rerenders_with_errors(self):
        response = self.client.post(reverse("book_table"), {})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Booking.objects.count(), 0)

    def test_past_date_rejected(self):
        data = {**self.valid_data, "visit_date": "2020-01-01"}
        response = self.client.post(reverse("book_table"), data)
        self.assertIn("visit_date", response.context["form"].errors)

    def test_party_too_large_for_restaurant_rejected(self):
        data = {**self.valid_data, "party_size": 12}
        response = self.client.post(reverse("book_table"), data)
        self.assertTrue(response.context["form"].non_field_errors())

    def test_fully_reserved_shows_error(self):
        self.client.post(reverse("book_table"), self.valid_data)
        response = self.client.post(reverse("book_table"), self.valid_data)
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "No table", str(response.context["form"].non_field_errors())
        )
        self.assertEqual(Booking.objects.count(), 1)
