from django.db import models
from django.contrib.auth.models import User


class Hotel(models.Model):
    STAR_CHOICES = [(i, f'{i} звёзд') for i in range(1, 6)]
    CITY_CHOICES = [
        ('almaty',    'Алматы'),
        ('astana',    'Астана'),
        ('shymkent',  'Шымкент'),
        ('aktobe',    'Актобе'),
        ('karaganda', 'Қарағанды'),
        ('taraz',     'Тараз'),
        ('pavlodar',  'Павлодар'),
        ('semey',     'Семей'),
    ]

    name    = models.CharField('Название', max_length=200)
    city    = models.CharField('Город', max_length=50, choices=CITY_CHOICES)
    stars   = models.PositiveSmallIntegerField('Звёзды', choices=STAR_CHOICES, default=3)
    address = models.CharField('Адрес', max_length=300, blank=True)
    phone   = models.CharField('Телефон', max_length=30, blank=True)

    class Meta:
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.get_city_display()}, {"★" * self.stars})'


class RoomType(models.Model):
    CATEGORY_CHOICES = [
        ('standard',  'Стандарт'),
        ('superior',  'Улучшенный'),
        ('deluxe',    'Делюкс'),
        ('suite',     'Люкс'),
        ('penthouse', 'Пентхаус'),
    ]
    hotel       = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='room_types', verbose_name='Отель')
    category    = models.CharField('Категория', max_length=30, choices=CATEGORY_CHOICES)
    base_price  = models.DecimalField('Базовая цена/ночь (₸)', max_digits=10, decimal_places=2)
    capacity    = models.PositiveSmallIntegerField('Вместимость (чел.)', default=2)
    total_rooms = models.PositiveSmallIntegerField('Кол-во номеров', default=10)

    class Meta:
        verbose_name = 'Тип номера'
        verbose_name_plural = 'Типы номеров'

    def __str__(self):
        return f'{self.hotel.name} — {self.get_category_display()} ({self.base_price} ₸)'


class Guest(models.Model):
    COUNTRY_CHOICES = [
        ('kz', 'Казахстан'),
        ('ru', 'Россия'),
        ('us', 'США'),
        ('cn', 'Китай'),
        ('de', 'Германия'),
        ('gb', 'Великобритания'),
        ('tr', 'Турция'),
        ('ae', 'ОАЭ'),
    ]

    full_name  = models.CharField('ФИО', max_length=200)
    email      = models.EmailField('Email', unique=True)
    phone      = models.CharField('Телефон', max_length=30, blank=True)
    country    = models.CharField('Страна', max_length=5, choices=COUNTRY_CHOICES, default='kz')
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Гость'
        verbose_name_plural = 'Гости'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.email})'


class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
        ('no_show',   'Неявка'),
    ]
    SOURCE_CHOICES = [
        ('direct',    'Прямое'),
        ('booking',   'Booking.com'),
        ('airbnb',    'Airbnb'),
        ('expedia',   'Expedia'),
        ('agent',     'Агент'),
    ]
    SEASON_CHOICES = [
        ('high',   'Высокий'),
        ('mid',    'Средний'),
        ('low',    'Низкий'),
    ]

    guest       = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name='bookings', verbose_name='Гость')
    room_type   = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name='bookings', verbose_name='Тип номера')
    check_in    = models.DateField('Дата заезда')
    check_out   = models.DateField('Дата выезда')
    nights      = models.PositiveSmallIntegerField('Ночей', default=1)
    guests_count = models.PositiveSmallIntegerField('Кол-во гостей', default=1)
    price_per_night = models.DecimalField('Цена/ночь (₸)', max_digits=10, decimal_places=2)
    total_amount    = models.DecimalField('Итого (₸)', max_digits=12, decimal_places=2)
    status      = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='confirmed')
    source      = models.CharField('Источник', max_length=20, choices=SOURCE_CHOICES, default='direct')
    season      = models.CharField('Сезон', max_length=10, choices=SEASON_CHOICES, default='mid')
    created_at  = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-check_in']

    def __str__(self):
        return f'{self.guest.full_name} → {self.room_type.hotel.name} [{self.check_in} – {self.check_out}]'
