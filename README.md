# Dealership Reviews — Full Stack Developer Capstone

[![CI](https://github.com/MaggiePeru/xrwvm-fullstack_developer_capstone/actions/workflows/main.yml/badge.svg)](https://github.com/MaggiePeru/xrwvm-fullstack_developer_capstone/actions)

Aplicación web de **concesionarios de autos y reseñas**: los usuarios se registran, consultan concesionarios por estado y publican reseñas cuyo sentimiento (positivo / neutral / negativo) se analiza automáticamente.

Proyecto final del curso **IBM Full Stack Software Developer** (Coursera). Parte de la estructura base fue entregada por el curso; mi trabajo fue implementar y conectar las piezas listadas abajo.

> **English summary:** Full-stack dealership-review app: Django backend (auth, car models, proxy to services), Express + MongoDB API for dealerships/reviews, a Flask sentiment-analysis microservice (NLTK VADER) and a React frontend. Includes Django unit tests (external services mocked), GitHub Actions CI, Docker and Kubernetes manifests.

## Arquitectura

| Componente | Tecnología | Carpeta |
|---|---|---|
| Backend principal, autenticación, modelos `CarMake`/`CarModel` | Django | `server/djangoapp`, `server/djangoproj` |
| API de concesionarios y reseñas | Node.js, Express, MongoDB (Mongoose) | `server/database` |
| Análisis de sentimiento | Flask + NLTK VADER | `server/djangoapp/microservices` |
| Interfaz | React | `server/frontend` |
| Despliegue | Docker, gunicorn, Kubernetes | `server/Dockerfile`, `server/deployment.yaml` |

Django actúa de puente: el frontend llama a `/djangoapp/...`, y Django consulta la API Express (`backend_url`) y el analizador de sentimiento (`sentiment_analyzer_url`).

## Qué demuestra este proyecto

- Autenticación con sesiones de Django (registro, login, logout).
- Consumo de APIs REST desde Django (`requests`) y composición de respuestas.
- Un microservicio independiente de Flask para análisis de sentimiento.
- API Express con MongoDB y datos de ejemplo.
- Frontend React conectado al backend.
- Configuración por **variables de entorno** (sin claves en el código).
- **13 pruebas automáticas** de Django y CI con lint (flake8, JSHint), pruebas y build del frontend.

## Cómo ejecutarlo localmente

Requisitos: Python 3.12, Node 20, Docker (para MongoDB).

```bash
# 1. Backend Django
cd server
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # opcional en desarrollo
python manage.py migrate
python manage.py runserver      # http://localhost:8000

# 2. API Express + MongoDB
cd server/database
docker compose up -d mongo_db
npm install && node app.js      # http://localhost:3030

# 3. Analizador de sentimiento
pip install flask nltk
python -c "import nltk; nltk.download('vader_lexicon')"
cd server/djangoapp/microservices && flask --app app run --port 5050

# 4. Frontend
cd server/frontend && npm ci && npm run build
```

Copia `server/djangoapp/.env.example` a `server/djangoapp/.env` si tus servicios usan otras URLs.

## Pruebas

```bash
cd server
python manage.py test djangoapp
```

Los servicios externos se simulan con `unittest.mock`, por lo que no hace falta levantarlos.

## Variables de entorno

| Variable | Uso |
|---|---|
| `DJANGO_DEBUG` | `True` por defecto en local |
| `DJANGO_SECRET_KEY` | **Obligatoria** si `DJANGO_DEBUG=False` |
| `DJANGO_ALLOWED_HOSTS` | Lista separada por comas |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Lista separada por comas |
| `backend_url`, `sentiment_analyzer_url` | URLs de los servicios |

## Notas

- La demo original corría en el laboratorio de IBM Skills Network, que es temporal; por eso no hay URL pública.
- `server/deployment.yaml` es una plantilla: reemplaza la imagen por la de tu registro.

## Autora

Madeleine — [@MaggiePeru](https://github.com/MaggiePeru)
