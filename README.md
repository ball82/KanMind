# KanMind – Backend

REST API for **KanMind**, a Kanban board app. Users can create boards, invite members, manage tasks (status, priority, assignee, reviewer, due date) and write comments.

Built with **Django** and **Django REST Framework**. Authentication works with tokens.

The matching frontend is provided by the Developer Akademie:
https://github.com/Developer-Akademie-Backendkurs/project.KanMind

---

## Tech stack

- Python 3
- Django
- Django REST Framework (token authentication)
- django-cors-headers
- python-dotenv (reads the secret key from `.env`)
- SQLite (development database)
- coverage and flake8 (tests and code style)

Exact versions are listed in `requirements.txt`.

---

## Installation

> On macOS/Linux use `python3` and `pip3`. On Windows use `python` and `pip`.

**1. Clone the repository**

```bash
git clone https://github.com/ball82/KanMind.git
cd KanMind
```

**2. Create and activate a virtual environment**

```bash
python3 -m venv env
source env/bin/activate        # macOS / Linux
env\Scripts\activate           # Windows
```

**3. Install the dependencies**

```bash
pip3 install -r requirements.txt
```

**4. Create the `.env` file**

The secret key is not stored in the repository. Copy the template:

```bash
cp .env.example .env           # macOS / Linux
copy .env.example .env         # Windows
```

This is enough to run the project locally. For your own secret key, generate one and put it into `.env`:

```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**5. Create the database**

```bash
python3 manage.py migrate
```

**6. Create an admin user (optional)**

```bash
python3 manage.py createsuperuser
```

You log in with your **email address**. The admin panel is at http://127.0.0.1:8000/admin/.

**7. Start the server**

```bash
python3 manage.py runserver
```

The API is now available at http://127.0.0.1:8000/api/.

---

## Guest user

The frontend has a **guest login** button. The database is not part of the repository, so you have to create the guest user yourself once:

```bash
python3 manage.py shell -c "from auth_app.models import CustomUser; CustomUser.objects.create_user(username='guest@kanmind.de', email='guest@kanmind.de', password='guest1234', fullname='Guest User')"
```

Then make sure the frontend uses the same login data in `shared/js/config.js`:

```js
const GUEST_LOGIN = {
    "email": "guest@kanmind.de",
    "password": "guest1234"
}
```

> **Note:** The `fullname` of every user must consist of **two words** (e.g. "Guest User"). The frontend builds the initials from it and breaks with a single word.

---

## Connecting the frontend

1. Clone the frontend into a **separate folder** (not inside this backend):
   ```bash
   git clone https://github.com/Developer-Akademie-Backendkurs/project.KanMind.git
   ```
2. Check that `API_BASE_URL` in `shared/js/config.js` is `http://127.0.0.1:8000/api/`.
3. Open the frontend with the VS Code extension **Live Server** (port 5500).

CORS is configured for `http://127.0.0.1:5500` and `http://localhost:5500`. If you use another port, add it to `CORS_ALLOWED_ORIGINS` in `core/settings.py`.

---

## API endpoints

All endpoints start with `/api/`. Except for registration and login, every request needs the header:

```
Authorization: Token <your-token>
```

| Method | Endpoint | Description |
|---|---|---|
| POST | `registration/` | Create an account, returns a token |
| POST | `login/` | Log in, returns a token |
| GET | `email-check/?email=<email>` | Find a user by email |
| GET, POST | `boards/` | List your boards / create a board |
| GET, PATCH, DELETE | `boards/<id>/` | Board details / update / delete (owner only) |
| POST | `tasks/` | Create a task |
| PATCH, DELETE | `tasks/<id>/` | Update a task / delete (creator or board owner) |
| GET | `tasks/assigned-to-me/` | Tasks where you are the assignee |
| GET | `tasks/reviewing/` | Tasks where you are the reviewer |
| GET, POST | `tasks/<id>/comments/` | List / write comments |
| DELETE | `tasks/<id>/comments/<comment_id>/` | Delete a comment (author only) |

### Permissions in short

- You only see boards you **own** or are a **member** of.
- Only **board members** can view, create and edit tasks and comments.
- **Assignee** and **reviewer** must be members of the board.
- The board of a task can not be changed.

---

## Tests

Run all tests with a coverage report:

```bash
coverage run manage.py test
coverage report
```

Current coverage: **99 %**.

Check the code style (PEP 8):

```bash
flake8
```

---

## Project structure

```
KanMind/
├── core/            # Project settings and main URL configuration
├── auth_app/        # Custom user model, registration, login, email check
│   └── api/         # Serializers, views, URLs
├── kanban_app/      # Boards, tasks and comments
│   └── api/         # Serializers, views, permissions, URLs
├── manage.py
└── requirements.txt
```
