# 🏨 HotelStats — Аналитика бронирований отелей

Django-приложение для анализа бронирований: **средний чек, сезонные колебания цен, процент отмен**.  
Стек: **Python 3.10+, Django 4.2, Bootstrap 5, Chart.js 4**

---

## 🚀 Запуск за 3 шага

```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Создать БД
python manage.py makemigrations
python manage.py migrate

# 3. Загрузить данные (500 бронирований) и запустить
python manage.py import_data
python manage.py runserver
```

Открыть: **http://127.0.0.1:8000/**  
Логин: `admin` | Пароль: `admin123`

---

## 📁 Структура

```
hotel_project/
├── hotelsite/               # Конфигурация проекта
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── hotel/                   # Приложение
│   ├── models.py            # Hotel, RoomType, Guest, Booking
│   ├── views.py             # Все представления + 5 API endpoints
│   ├── urls.py              # Маршруты
│   ├── forms.py             # Форма бронирования
│   ├── admin.py
│   ├── management/commands/
│   │   └── import_data.py   # Команда импорта из JSON
│   └── templates/hotel/
│       ├── base.html        # Тёмная тема, золотой акцент
│       ├── login.html
│       ├── dashboard.html   # 5 графиков Chart.js
│       ├── bookings_list.html
│       ├── booking_form.html
│       ├── booking_confirm_delete.html
│       ├── guests_list.html
│       └── hotels_list.html
│
├── data.json                # 8 отелей, 31 тип номера, 150 гостей, 500 броней
├── manage.py
└── requirements.txt
```

---

## 📊 Страницы и API

| URL | Описание |
|-----|----------|
| `/dashboard/` | Аналитика: 5 графиков + KPI-карточки + топ отелей |
| `/bookings/` | Список с фильтрами, поиском (AJAX), пагинацией |
| `/guests/` | Гости с суммой трат |
| `/hotels/` | Отели со статистикой |
| `/api/revenue-by-month/` | Выручка по месяцам (Chart.js) |
| `/api/avg-price-by-month/` | Средняя цена/ночь — сезонность |
| `/api/cancellations-by-month/` | % отмен по месяцам (двойная ось) |
| `/api/bookings-by-source/` | Источники броней (doughnut) |
| `/api/bookings-by-status/` | Статусы броней (doughnut) |

---

## 🌡️ Сезонность в данных

| Месяц | Коэффициент | Сезон |
|-------|-------------|-------|
| Июнь–Август | 1.25–1.40× | Высокий |
| Апрель–Май, Сентябрь | 0.95–1.10× | Средний |
| Ноябрь–Февраль | 0.75–0.80× | Низкий |
