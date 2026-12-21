# ConnectHub — CodeAlpha Task 2 (Enhanced)

A responsive Django social platform with a MySQL backend.

## Features
- Register, login and logout. Registration redirects to the login page; it does not auto-login.
- Responsive, modern interface with desktop sidebar and mobile navigation.
- User profiles with avatar, bio, name, location and website.
- Create, edit and delete text/image posts.
- Feed, comments, like/unlike and save/unsave posts.
- Double-click / double-tap a post image to like it; animated heart feedback.
- Share post links using native share on supported devices or copy-link fallback.
- Follow/unfollow, followers/following lists and people search.
- 24-hour image stories.
- In-app notifications for follows, likes and comments.
- One-to-one text messaging.
- Django admin.

## Windows setup (PowerShell)
1. Extract the ZIP and open the `ConnectHub` folder in VS Code.
2. Start MySQL Server (for example, from MySQL Workbench / MySQL Installer).
3. In MySQL Workbench, run:
   ```sql
   CREATE DATABASE connecthub_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
4. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` then activate again.
5. Install packages (the Python-module form avoids calling pip.exe directly):
   ```powershell
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
6. Set your MySQL password in the environment before running migrations. If your MySQL root password is blank, leave DB_PASSWORD empty:
   ```powershell
   $env:DB_NAME="connecthub_db"
   $env:DB_USER="root"
   $env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
   $env:DB_HOST="127.0.0.1"
   $env:DB_PORT="3306"
   ```
7. Create tables and run the app:
   ```powershell
   .\venv\Scripts\python.exe manage.py makemigrations social
   .\venv\Scripts\python.exe manage.py migrate
   .\venv\Scripts\python.exe manage.py createsuperuser
   .\venv\Scripts\python.exe manage.py runserver
   ```
8. Visit http://127.0.0.1:8000/ .

## Important notes
- MySQL is configured as the default database. SQLite is no longer the configured backend.
- Keep the MySQL server running while using the site.
- Uploaded images are stored in `media/` during local development.
- Stories expire after 24 hours (expired records are hidden; you can periodically clean them from admin/database).
- This is a learning/development project. Before public deployment, configure a secure secret key, DEBUG=False, ALLOWED_HOSTS, HTTPS, static/media hosting, rate limiting and production-grade messaging/realtime infrastructure.
- Direct messages are basic text conversations; they do not use WebSockets or live push delivery.
