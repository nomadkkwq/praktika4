from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    check_in  = forms.DateField(
        label='Дата заезда',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'fi'}),
        input_formats=['%Y-%m-%d'],
    )
    check_out = forms.DateField(
        label='Дата выезда',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'fi'}),
        input_formats=['%Y-%m-%d'],
    )

    class Meta:
        model  = Booking
        fields = ['guest', 'room_type', 'check_in', 'check_out',
                  'guests_count', 'price_per_night', 'status', 'source', 'season']
        widgets = {
            'guest':         forms.Select(attrs={'class': 'fi'}),
            'room_type':     forms.Select(attrs={'class': 'fi'}),
            'guests_count':  forms.NumberInput(attrs={'class': 'fi', 'min': 1}),
            'price_per_night': forms.NumberInput(attrs={'class': 'fi', 'min': 0}),
            'status':        forms.Select(attrs={'class': 'fi'}),
            'source':        forms.Select(attrs={'class': 'fi'}),
            'season':        forms.Select(attrs={'class': 'fi'}),
        }
        labels = {
            'guest':         'Гость',
            'room_type':     'Тип номера',
            'guests_count':  'Кол-во гостей',
            'price_per_night': 'Цена за ночь (₸)',
            'status':        'Статус',
            'source':        'Источник бронирования',
            'season':        'Сезон',
        }
