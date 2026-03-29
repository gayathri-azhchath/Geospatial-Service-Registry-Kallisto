# Geospatial-Service-Registry-Kallisto
Backend Engineering Assessment: Geospatial Service Registry

A Django REST API for managing geospatial service providers and finding nearby services based on location.

## Features

- **User Management**: CRUD operations for service providers with location data
- **Geospatial Search**: Find service providers within radius of coordinates  
- **REST API**: JSON-based HTTP endpoints
- **Django Admin**: Web interface for data management
- **Docker Support**: Containerized deployment

## Getting Started

### Prerequisites

- Python 3.9+
- Django 4.2+
- Docker (optional)

### Local Development

1. **Clone and setup virtual environment:**
```bash
cd /path/to/project
python -m venv .venv
source .venv/bin/activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run migrations:**
```bash
cd src
python manage.py migrate
```

4. **Create superuser (optional):**
```bash
python manage.py createsuperuser
```

5. **Start development server:**
```bash
python manage.py runserver
```

The API will be available at http://localhost:8000

### Docker Deployment

```bash
docker-compose up --build
```

## API Endpoints

### Users
- `GET /users/` - Get all users
- `POST /users/` - Create new user
- `GET /users/{id}/` - Get user by ID
- `PATCH /users/{id}/` - Update user
- `DELETE /users/{id}/` - Delete user

### Search
- `GET /search/?lat={lat}&lon={lon}` - Find nearby users

### Example Usage

**Create a user:**
```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","lat":40.7128,"lon":-74.0060,"service_radius":5.0}'
```

**Search for nearby users:**
```bash
curl "http://localhost:8000/search/?lat=40.7128&lon=-74.0060"
```

## Admin Interface

Visit http://localhost:8000/admin/ to access the Django admin interface for data management.
