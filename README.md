# Geo Points API

REST API для работы с географическими точками и сообщениями, связанными с ними.

## Описание

API позволяет:
- Создавать географические точки с координатами
- Создавать сообщения, привязанные к точкам
- Искать точки в радиусе от заданных координат
- Искать сообщения в радиусе от заданных координат

## Технологии

- Python 3.11+
- Django 5.2.9
- Django REST Framework 3.16.1
- GeoDjango (django.contrib.gis)
- PostgreSQL 15+ с расширением PostGIS
- drf-spectacular 0.29.0 (OpenAPI/Swagger документация)

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd geoapp
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка PostgreSQL и PostGIS

#### Установка PostgreSQL и PostGIS

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib postgis
```

**macOS (с Homebrew):**
```bash
brew install postgresql postgis
```

**Windows:**
Скачайте и установите PostgreSQL с официального сайта postgresql.org, затем установите PostGIS через Application Stack Builder.

#### Создание базы данных

```bash
# Войдите в PostgreSQL
sudo -u postgres psql

# Создайте базу данных
CREATE DATABASE geoapp;

# Создайте пользователя (опционально)
CREATE USER geouser WITH PASSWORD 'geopassword';

# Дайте права пользователю
GRANT ALL PRIVILEGES ON DATABASE geoapp TO geouser;

# Подключитесь к базе данных
\c geoapp

# Добавьте расширение PostGIS
CREATE EXTENSION postgis;

# Проверьте версию PostGIS
SELECT PostGIS_version();

# Выйдите из PostgreSQL
\q
```

#### Настройка подключения в settings.py

Убедитесь, что в файле `geoapp/settings.py` указаны правильные настройки:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': 'geoapp',
        'USER': 'postgres',  # или ваш пользователь
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

GeoDjango должен быть добавлен в INSTALLED_APPS:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.gis',  # GeoDjango
    'rest_framework',
    'drf_spectacular',
    'points',
]
```

### 5. Применение миграций

```bash
python manage.py migrate
```

Миграции создадут таблицы для моделей Point, Message и стандартной модели User с поддержкой геопространственных данных PostGIS.

### 6. Создание суперпользователя

```bash
python manage.py createsuperuser
```

Введите username и пароль, эти данные понадобятся для авторизации в API и в админке.

### 7. Запуск сервера

```bash
python manage.py runserver
```

После запуска сервер будет доступен по адресу `http://127.0.0.1:8000/`.

## Документация API

Для документации используется drf-spectacular.

Доступные URL:
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI schema (JSON): `http://127.0.0.1:8000/api/schema/`

## Аутентификация и права доступа

В проекте настроена аутентификация:
- SessionAuthentication
- BasicAuthentication

Разрешения по умолчанию: `IsAuthenticated`, то есть все эндпоинты API доступны только авторизованным пользователям.

Пользователи создаются администратором через:
- команду `createsuperuser`
- панель Django Admin `http://127.0.0.1:8000/admin/`

## Эндпоинты

### 1. Создание точки

**URL:** `POST /api/points/`  
**Требуется авторизация:** да

**Тело запроса:**
```json
{
  "name": "Красная площадь",
  "latitude": 55.7539,
  "longitude": 37.6208
}
```

**Пример ответа (201 Created):**
```json
{
  "id": 1,
  "name": "Красная площадь",
  "latitude": 55.7539,
  "longitude": 37.6208,
  "owner": 1,
  "created_at": "2026-01-08T16:30:00Z"
}
```

### 2. Поиск точек в радиусе

**URL:** `GET /api/points/search/`  
**Требуется авторизация:** да

**Параметры запроса:**
- `latitude` — широта центра поиска (обязательный)
- `longitude` — долгота центра поиска (обязательный)
- `radius` — радиус поиска в километрах (обязательный)

**Пример запроса:**
```
GET /api/points/search/?latitude=55.7539&longitude=37.6208&radius=10
```

**Пример ответа (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Красная площадь",
    "latitude": 55.7539,
    "longitude": 37.6208,
    "owner": 1,
    "created_at": "2026-01-08T16:30:00Z",
    "distance": 0.0
  },
  {
    "id": 2,
    "name": "Парк Горького",
    "latitude": 55.7304,
    "longitude": 37.6016,
    "owner": 1,
    "created_at": "2026-01-08T16:35:00Z",
    "distance": 3.2
  }
]
```

### 3. Создание сообщения

**URL:** `POST /api/points/messages/`  
**Требуется авторизация:** да

**Тело запроса:**
```json
{
  "point": 1,
  "text": "Отличное место для прогулки!"
}
```

**Пример ответа (201 Created):**
```json
{
  "id": 1,
  "point": 1,
  "author": 1,
  "text": "Отличное место для прогулки!",
  "created_at": "2026-01-08T16:40:00Z"
}
```

### 4. Поиск сообщений в радиусе

**URL:** `GET /api/points/messages/search/`  
**Требуется авторизация:** да

**Параметры запроса:**
- `latitude` — широта центра поиска (обязательный)
- `longitude` — долгота центра поиска (обязательный)
- `radius` — радиус поиска в километрах (обязательный)

**Пример запроса:**
```
GET /api/points/messages/search/?latitude=55.7539&longitude=37.6208&radius=10
```

**Пример ответа (200 OK):**
```json
[
  {
    "id": 1,
    "point": 1,
    "point_name": "Красная площадь",
    "point_latitude": 55.7539,
    "point_longitude": 37.6208,
    "author": 1,
    "text": "Отличное место для прогулки!",
    "created_at": "2026-01-08T16:40:00Z",
    "distance": 0.0
  },
  {
    "id": 2,
    "point": 2,
    "point_name": "Парк Горького",
    "point_latitude": 55.7304,
    "point_longitude": 37.6016,
    "author": 1,
    "text": "Красиво весной",
    "created_at": "2026-01-08T16:45:00Z",
    "distance": 3.2
  }
]
```
## Запуск тестов
В проекте можно добавить и запускать тесты для проверки логики API:

```bash
python manage.py test points
```

Команда выполнит тесты приложения в файле points/tests.py.

## Примечания

- Все эндпоинты требуют авторизации (Basic Auth или Session Auth)
- Проект использует GeoDjango и PostGIS для работы с геопространственными данными
- Координаты хранятся в формате POINT с использованием PointField
- Поиск в радиусе выполняется через GeoDjango
- Радиус поиска указывается в километрах
- Расстояния в ответах вычисляются автоматически через PostGIS
- При создании точки/сообщения автоматически подставляется текущий авторизованный пользователь

## Лицензия

MIT
