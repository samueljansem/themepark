# Theme Park Table Booking

Django backend for booking restaurant tables across theme park zones
(Space Port, Jungle Trails, Fantasy Kingdom). Guests pick a restaurant,
date, time, and party size; the system assigns the smallest available
table that fits and prevents overbooking.

## Quick start

The only requirement is [uv](https://docs.astral.sh/uv/), which installs
Python dependencies automatically on first run.

```bash
uv run python manage.py migrate                            # create the database
uv run python manage.py import_restaurants restaurants.csv # load restaurant data
uv run python manage.py runserver                          # start the dev server
```

Then open **http://127.0.0.1:8000/book/** to make a booking.

Optional: browse data in the Django admin (http://127.0.0.1:8000/admin/):

```bash
uv run python manage.py createsuperuser
```

## Running the tests

```bash
uv run python manage.py test
```

Covers best-fit table assignment, escalation to larger tables when small
ones are taken, rejection when a slot is fully reserved, slot
independence, and form/view error handling (10 tests).

## Project layout

| Path | Purpose |
|---|---|
| `bookings/models.py` | `Restaurant` (name, location), `TableType` (capacity + quantity), `Booking` |
| `bookings/services.py` | `create_booking`: allocation logic and overbooking protection |
| `bookings/forms.py` | Validation: past dates, party size, party too large for the restaurant |
| `bookings/views.py` | Booking form handling; fully-reserved slots surface as form errors |
| `bookings/management/commands/import_restaurants.py` | CSV importer (idempotent, safe to re-run) |
| `restaurants.csv` | Sample inventory: `restaurant_name,location,table_size,table_count` |

## How allocation works

`create_booking` runs inside `transaction.atomic()` and locks the
restaurant's table types with `select_for_update()`, then walks them
smallest-first and books the first type with a free table at that
date/time. This gives:

- **Best fit**: a party of 2 gets a two-top before a four-top, and only
  lands at an eight-top when everything smaller is taken.
- **No overbooking**: concurrent requests for the last table serialize
  on the row lock; the loser sees the slot taken and gets a clear
  "fully reserved" error instead of a duplicate booking.
