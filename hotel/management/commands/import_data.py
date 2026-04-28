"""
Management Command: import_data
Использование:
    python manage.py import_data
    python manage.py import_data --file path/to/data.json
    python manage.py import_data --clear
"""
import json, os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from hotel.models import Hotel, RoomType, Guest, Booking


class Command(BaseCommand):
    help = 'Импортирует данные отелей, номеров, гостей и бронирований из JSON'

    def add_arguments(self, parser):
        parser.add_argument('--file',  type=str, default='data.json')
        parser.add_argument('--clear', action='store_true')

    def handle(self, *args, **options):
        path = options['file']
        if not os.path.isabs(path):
            base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
            path = os.path.join(base, path)

        if not os.path.exists(path):
            raise CommandError(f'Файл не найден: {path}')

        self.stdout.write(f'📂 Файл: {path}')

        with open(path, encoding='utf-8') as f:
            data = json.load(f)

        if options['clear']:
            self.stdout.write(self.style.WARNING('🗑️  Очищаем данные...'))
            Booking.objects.all().delete()
            Guest.objects.all().delete()
            RoomType.objects.all().delete()
            Hotel.objects.all().delete()

        # ── Отели ──
        self.stdout.write('\n🏨 Импорт отелей...')
        hotels_list = []
        for h in data['hotels']:
            obj, created = Hotel.objects.get_or_create(
                name=h['name'],
                defaults=dict(city=h['city'], stars=h['stars'],
                              address=h.get('address',''), phone=h.get('phone',''))
            )
            hotels_list.append(obj)
        self.stdout.write(self.style.SUCCESS(f'   ✓ Отелей в БД: {Hotel.objects.count()}'))

        # ── Типы номеров ──
        self.stdout.write('\n🛏️  Импорт типов номеров...')
        room_types_list = []
        for rt in data['room_types']:
            hotel = hotels_list[rt['hotel_index']]
            obj, _ = RoomType.objects.get_or_create(
                hotel=hotel, category=rt['category'],
                defaults=dict(base_price=rt['base_price'], capacity=rt['capacity'],
                              total_rooms=rt['total_rooms'])
            )
            room_types_list.append(obj)
        self.stdout.write(self.style.SUCCESS(f'   ✓ Типов номеров: {RoomType.objects.count()}'))

        # ── Гости ──
        self.stdout.write('\n👤 Импорт гостей...')
        guests_list = []
        created_g = 0
        for g in data['guests']:
            obj, created = Guest.objects.get_or_create(
                email=g['email'],
                defaults=dict(full_name=g['full_name'], phone=g.get('phone',''),
                              country=g.get('country','kz'))
            )
            guests_list.append(obj)
            if created: created_g += 1
        self.stdout.write(self.style.SUCCESS(f'   ✓ Гостей создано: {created_g}, всего: {Guest.objects.count()}'))

        # ── Бронирования ──
        self.stdout.write('\n📅 Импорт бронирований...')
        created_b, errors = 0, 0
        total = len(data['bookings'])

        for i, b in enumerate(data['bookings']):
            try:
                guest     = guests_list[b['guest_index']]
                room_type = room_types_list[b['room_type_index']]
                Booking.objects.create(
                    guest=guest, room_type=room_type,
                    check_in=b['check_in'], check_out=b['check_out'],
                    nights=b['nights'], guests_count=b['guests_count'],
                    price_per_night=b['price_per_night'],
                    total_amount=b['total_amount'],
                    status=b['status'], source=b['source'], season=b['season'],
                )
                created_b += 1
                if (i+1) % 100 == 0:
                    self.stdout.write(f'   ... {i+1}/{total}')
            except Exception as e:
                errors += 1
                if errors <= 3:
                    self.stdout.write(self.style.WARNING(f'   ⚠  Запись {i}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'   ✓ Бронирований: {created_b}, ошибок: {errors}'))

        # ── Суперпользователь ──
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@hotel.kz', 'admin123')
            self.stdout.write(self.style.SUCCESS('\n👤 Создан admin / admin123'))

        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('🎉 Импорт завершён!'))
        self.stdout.write(f'   Отелей:      {Hotel.objects.count()}')
        self.stdout.write(f'   Типов номеров: {RoomType.objects.count()}')
        self.stdout.write(f'   Гостей:      {Guest.objects.count()}')
        self.stdout.write(f'   Бронирований: {Booking.objects.count()}')
        self.stdout.write('='*50)
