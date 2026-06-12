from django import forms
from django.utils import timezone

from .models import Booking, Restaurant


class BookingForm(forms.ModelForm):
    restaurant = forms.ModelChoiceField(queryset=Restaurant.objects.all())

    class Meta:
        model = Booking
        fields = [
            "guest_name",
            "guest_email",
            "visit_date",
            "visit_time",
            "party_size",
            "restaurant",
        ]
        widgets = {
            "visit_date": forms.DateInput(attrs={"type": "date"}),
            "visit_time": forms.TimeInput(attrs={"type": "time"}),
        }

    def clean_visit_date(self):
        visit_date = self.cleaned_data["visit_date"]
        if visit_date < timezone.localdate():
            raise forms.ValidationError("Visit date cannot be in the past.")
        return visit_date

    def clean_party_size(self):
        size = self.cleaned_data["party_size"]
        if size < 1:
            raise forms.ValidationError("Party size must be at least 1.")
        return size

    def clean(self):
        cleaned = super().clean()
        restaurant = cleaned.get("restaurant")
        size = cleaned.get("party_size")
        if restaurant and size:
            max_capacity = (
                restaurant.table_types.order_by("-capacity")
                .values_list("capacity", flat=True)
                .first()
            )
            if max_capacity is None or size > max_capacity:
                raise forms.ValidationError(
                    f"{restaurant.name} cannot seat a party of {size}."
                )
        return cleaned
