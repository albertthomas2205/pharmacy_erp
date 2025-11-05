#  Django REST API Boilerplate

A fully featured **Django 5 REST API** backend configured with:

* **JWT Authentication** using `djangorestframework-simplejwt`
* **Redis caching** via `django-redis`
* **CORS support** for frontend integration
* **Environment variable management** using `python-decouple`
* Ready for production and scalable deployments 🚀

---

##  Project Dependencies

These are managed in `requirements.txt`:

```
asgiref==3.10.0
Django==5.2.7
django-cors-headers==4.9.0
django-redis==6.0.0
djangorestframework==3.16.1
djangorestframework_simplejwt==5.5.1
PyJWT==2.10.1
python-decouple==3.8
redis==7.0.1
sqlparse==0.5.3
tzdata==2025.2
```

---

##  1. Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/yourproject.git
cd yourproject
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Requirements

```bash
pip install -r requirements.txt
```

---

##  2. Environment Configuration

This project uses **`python-decouple`** to manage sensitive settings.
Create a file named **`.env`** in the project root and define your environment variables:

```
DEBUG=True
SECRET_KEY=your_django_secret_key_here
ALLOWED_HOSTS=localhost,127.0.0.1
REDIS_URL=redis://127.0.0.1:6379/1



>  Never commit your `.env` file to version control (add it to `.gitignore`).

---



##  3. Database & Migrations

Run the following commands to initialize the database:

```bash
python manage.py makemigrations
python manage.py migrate
```

Create a superuser (for Django admin):

```bash
python manage.py createsuperuser
```

---



## 💻 4. Run the Development Server

Start the local server:

```bash
python manage.py runserver
```

Visit:

```
http://127.0.0.1:8000/
```

Django admin (if enabled):

```
http://127.0.0.1:8000/admin/
```

---



## 🧠 5. Useful Django Commands

| Command                            | Description                         |
| ---------------------------------- | ----------------------------------- |
| `python manage.py runserver`       | Start local server                  |
| `python manage.py makemigrations`  | Create migration files              |
| `python manage.py migrate`         | Apply migrations                    |
| `python manage.py createsuperuser` | Create an admin user                |
| `python manage.py collectstatic`   | Collect static files for production |

---

