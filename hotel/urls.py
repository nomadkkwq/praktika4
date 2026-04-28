from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/',                         views.dashboard,          name='dashboard'),
    path('bookings/',                          views.bookings_list,      name='bookings_list'),
    path('bookings/add/',                      views.booking_add,        name='booking_add'),
    path('bookings/<int:pk>/edit/',            views.booking_edit,       name='booking_edit'),
    path('bookings/<int:pk>/delete/',          views.booking_delete,     name='booking_delete'),
    path('guests/',                            views.guests_list,        name='guests_list'),
    path('hotels/',                            views.hotels_list,        name='hotels_list'),

    # API для Chart.js
    path('api/revenue-by-month/',             views.api_revenue_by_month,    name='api_revenue_by_month'),
    path('api/avg-price-by-month/',           views.api_avg_price_by_month,  name='api_avg_price_by_month'),
    path('api/cancellations-by-month/',       views.api_cancellations,       name='api_cancellations'),
    path('api/bookings-by-source/',           views.api_bookings_by_source,  name='api_bookings_by_source'),
    path('api/bookings-by-status/',           views.api_bookings_by_status,  name='api_bookings_by_status'),
    path('api/search-guests/',                views.api_search_guests,       name='api_search_guests'),
]
