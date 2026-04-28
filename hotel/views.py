from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Avg, Q
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import Hotel, RoomType, Guest, Booking
from .forms import BookingForm


# ── DASHBOARD ─────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    today = timezone.now().date()

    total_bookings   = Booking.objects.count()
    total_revenue    = Booking.objects.filter(
        status__in=['confirmed', 'completed']
    ).aggregate(s=Sum('total_amount'))['s'] or 0

    avg_check        = Booking.objects.filter(
        status__in=['confirmed', 'completed']
    ).aggregate(a=Avg('total_amount'))['a'] or 0

    cancelled        = Booking.objects.filter(status='cancelled').count()
    cancel_pct       = round(cancelled / total_bookings * 100, 1) if total_bookings else 0

    active_now       = Booking.objects.filter(
        status='confirmed', check_in__lte=today, check_out__gte=today
    ).count()

    recent_bookings  = Booking.objects.select_related(
        'guest', 'room_type__hotel'
    ).order_by('-created_at')[:12]

    # Топ отелей по выручке
    top_hotels = Hotel.objects.annotate(
        revenue=Sum('room_types__bookings__total_amount'),
        cnt=Count('room_types__bookings')
    ).order_by('-revenue')[:5]

    context = {
        'total_bookings': total_bookings,
        'total_revenue':  total_revenue,
        'avg_check':      avg_check,
        'cancel_pct':     cancel_pct,
        'active_now':     active_now,
        'recent_bookings': recent_bookings,
        'top_hotels':     top_hotels,
    }
    return render(request, 'hotel/dashboard.html', context)


# ── BOOKINGS ──────────────────────────────────────────────────────────────────

@login_required
def bookings_list(request):
    qs = Booking.objects.select_related('guest', 'room_type__hotel').order_by('-check_in')

    # Фильтры
    search   = request.GET.get('q', '').strip()
    status_f = request.GET.get('status', '')
    source_f = request.GET.get('source', '')
    season_f = request.GET.get('season', '')
    hotel_f  = request.GET.get('hotel', '')

    if search:
        qs = qs.filter(
            Q(guest__full_name__icontains=search) |
            Q(guest__email__icontains=search) |
            Q(room_type__hotel__name__icontains=search)
        )
    if status_f:
        qs = qs.filter(status=status_f)
    if source_f:
        qs = qs.filter(source=source_f)
    if season_f:
        qs = qs.filter(season=season_f)
    if hotel_f:
        qs = qs.filter(room_type__hotel_id=hotel_f)

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))
    hotels    = Hotel.objects.all()

    context = {
        'page_obj': page_obj,
        'search':   search,
        'status_f': status_f,
        'source_f': source_f,
        'season_f': season_f,
        'hotel_f':  hotel_f,
        'hotels':   hotels,
        'status_choices': Booking.STATUS_CHOICES,
        'source_choices': Booking.SOURCE_CHOICES,
        'season_choices': Booking.SEASON_CHOICES,
    }
    return render(request, 'hotel/bookings_list.html', context)


@login_required
def booking_add(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            # Авто-расчёт ночей и суммы
            delta = booking.check_out - booking.check_in
            booking.nights = delta.days if delta.days > 0 else 1
            booking.total_amount = booking.price_per_night * booking.nights
            booking.save()
            messages.success(request, 'Бронирование успешно добавлено!')
            return redirect('bookings_list')
    else:
        form = BookingForm()
    return render(request, 'hotel/booking_form.html', {'form': form, 'title': 'Новое бронирование'})


@login_required
def booking_edit(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            b = form.save(commit=False)
            delta = b.check_out - b.check_in
            b.nights = delta.days if delta.days > 0 else 1
            b.total_amount = b.price_per_night * b.nights
            b.save()
            messages.success(request, 'Бронирование обновлено!')
            return redirect('bookings_list')
    else:
        form = BookingForm(instance=booking)
    return render(request, 'hotel/booking_form.html', {'form': form, 'title': 'Редактировать бронирование'})


@login_required
def booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, 'Бронирование удалено.')
        return redirect('bookings_list')
    return render(request, 'hotel/booking_confirm_delete.html', {'booking': booking})


# ── GUESTS & HOTELS ───────────────────────────────────────────────────────────

@login_required
def guests_list(request):
    qs = Guest.objects.annotate(
        booking_count=Count('bookings'),
        total_spent=Sum('bookings__total_amount')
    ).order_by('full_name')

    search = request.GET.get('q', '').strip()
    if search:
        qs = qs.filter(Q(full_name__icontains=search) | Q(email__icontains=search))

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'hotel/guests_list.html', {'page_obj': page_obj, 'search': search})


@login_required
def hotels_list(request):
    hotels = Hotel.objects.annotate(
        booking_count=Count('room_types__bookings'),
        total_revenue=Sum('room_types__bookings__total_amount'),
        avg_price=Avg('room_types__bookings__price_per_night'),
    ).order_by('-total_revenue')
    return render(request, 'hotel/hotels_list.html', {'hotels': hotels})


# ── API ENDPOINTS ─────────────────────────────────────────────────────────────

@login_required
def api_revenue_by_month(request):
    today = timezone.now().date()
    labels, data = [], []
    month_names = ['Янв','Фев','Мар','Апр','Май','Июн','Июл','Авг','Сен','Окт','Ноя','Дек']

    for i in range(11, -1, -1):
        # Сдвиг на i месяцев назад
        m = (today.month - 1 - i) % 12 + 1
        y = today.year + ((today.month - 1 - i) // 12)
        rev = Booking.objects.filter(
            check_in__year=y, check_in__month=m,
            status__in=['confirmed', 'completed']
        ).aggregate(s=Sum('total_amount'))['s'] or 0
        labels.append(f"{month_names[m-1]} {y}")
        data.append(float(rev))

    return JsonResponse({'labels': labels, 'data': data})


@login_required
def api_avg_price_by_month(request):
    today = timezone.now().date()
    labels, data = [], []
    month_names = ['Янв','Фев','Мар','Апр','Май','Июн','Июл','Авг','Сен','Окт','Ноя','Дек']

    for i in range(11, -1, -1):
        m = (today.month - 1 - i) % 12 + 1
        y = today.year + ((today.month - 1 - i) // 12)
        avg = Booking.objects.filter(
            check_in__year=y, check_in__month=m
        ).aggregate(a=Avg('price_per_night'))['a'] or 0
        labels.append(f"{month_names[m-1]}")
        data.append(round(float(avg), 0))

    return JsonResponse({'labels': labels, 'data': data})


@login_required
def api_cancellations(request):
    today = timezone.now().date()
    labels, total_data, cancel_data = [], [], []
    month_names = ['Янв','Фев','Мар','Апр','Май','Июн','Июл','Авг','Сен','Окт','Ноя','Дек']

    for i in range(11, -1, -1):
        m = (today.month - 1 - i) % 12 + 1
        y = today.year + ((today.month - 1 - i) // 12)
        total = Booking.objects.filter(check_in__year=y, check_in__month=m).count()
        canc  = Booking.objects.filter(check_in__year=y, check_in__month=m, status='cancelled').count()
        pct   = round(canc / total * 100, 1) if total else 0
        labels.append(month_names[m-1])
        total_data.append(total)
        cancel_data.append(pct)

    return JsonResponse({'labels': labels, 'total': total_data, 'cancel_pct': cancel_data})


@login_required
def api_bookings_by_source(request):
    data = Booking.objects.values('source').annotate(cnt=Count('id')).order_by('-cnt')
    src_labels = dict(Booking.SOURCE_CHOICES)
    return JsonResponse({
        'labels': [src_labels.get(d['source'], d['source']) for d in data],
        'data':   [d['cnt'] for d in data],
    })


@login_required
def api_bookings_by_status(request):
    data = Booking.objects.values('status').annotate(cnt=Count('id'))
    st_labels = dict(Booking.STATUS_CHOICES)
    return JsonResponse({
        'labels': [st_labels.get(d['status'], d['status']) for d in data],
        'data':   [d['cnt'] for d in data],
    })


@login_required
def api_search_guests(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})
    guests = Guest.objects.filter(
        Q(full_name__icontains=q) | Q(email__icontains=q)
    )[:10]
    return JsonResponse({'results': [{'id': g.id, 'label': f'{g.full_name} ({g.email})'} for g in guests]})
