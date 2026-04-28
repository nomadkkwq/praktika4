from django.contrib import admin
from .models import Hotel, RoomType, Guest, Booking


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'stars', 'phone']
    list_filter  = ['city', 'stars']
    search_fields = ['name']


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ['hotel', 'category', 'base_price', 'capacity', 'total_rooms']
    list_filter  = ['category', 'hotel']


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'country', 'created_at']
    search_fields = ['full_name', 'email']
    list_filter  = ['country']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ['guest', 'room_type', 'check_in', 'check_out', 'nights', 'total_amount', 'status', 'source']
    search_fields = ['guest__full_name', 'guest__email', 'room_type__hotel__name']
    list_filter   = ['status', 'source', 'season', 'check_in']
    date_hierarchy = 'check_in'
