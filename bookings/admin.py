from django.contrib import admin

from .models import Booking, Restaurant, TableType


class TableTypeInline(admin.TabularInline):
    model = TableType
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ["name", "location"]
    inlines = [TableTypeInline]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        "guest_name",
        "restaurant",
        "visit_date",
        "visit_time",
        "party_size",
        "table_type",
    ]
    list_filter = ["restaurant", "visit_date"]
