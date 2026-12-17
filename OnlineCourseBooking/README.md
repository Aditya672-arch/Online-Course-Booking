# Online Course Booking Management — CourseBook

A complete beginner-friendly Django project for local Windows development using MySQL Workbench, VS Code and Chrome or Microsoft Edge.

## 1. What you need

- Python 3.12 (64-bit)
- MySQL Server 8.0.11 or later and MySQL Workbench
- VS Code with the Microsoft Python extension
- Chrome or Microsoft Edge

This project uses Django 5.2, mysqlclient, HTML, local CSS and vanilla JavaScript. No Node.js, Bootstrap CDN, external frontend assets, or separate JavaScript build is required.

## 2. Database: MySQL Workbench

1. Open MySQL Workbench, connect to Local Instance as root, and open a new SQL tab.
2. Open the included setup_mysql.sql file (File > Open SQL Script).
3. Replace REPLACE_WITH_YOUR_PASSWORD with a new strong password. For easy setup, do not include single quotes or backslashes in that password.
4. Execute the whole script using the lightning button.
5. Refresh Schemas. You should see coursebookingdb, a new database independent of your existing coursedb.
6. If your MySQL server uses a port other than 3306, note the port and use it in the configuration below.

The course_app account has privileges only on this new database. If course_app already exists with a different password, log in to Workbench as root and execute:

    ALTER USER 'course_app'@'127.0.0.1' IDENTIFIED BY 'YourNewPassword';

Use the same actual password in the next step.

## 3. Open the project in VS Code

1. Extract the ZIP file to your Desktop or Documents.
2. Open VS Code. Select File > Open Folder > OnlineCourseBooking.
3. The folder must contain manage.py, requirements.txt, courseproject, courses, templates and static.
4. Open Terminal > New Terminal. Select Command Prompt from the terminal profile menu (rather than PowerShell) so the commands below work exactly as written.

Run:

    py -3.12 --version
    py -3.12 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe -m django --version

If py is not recognised and python --version prints Python 3.12, use python -m venv .venv in the second command. If you have permission restrictions, do not disable Windows security; use your authorized Python installation, contact the administrator if necessary, and use python -m pip rather than invoking pip.exe directly.

## 4. Connect Django to MySQL

In VS Code open courseproject/database_config.py. Replace DB_PASSWORD with the exact password used for the course_app account. Keep the other defaults unless your MySQL port differs.

    DB_NAME = "coursebookingdb"
    DB_USER = "course_app"
    DB_PASSWORD = "YourActualPassword"
    DB_HOST = "127.0.0.1"
    DB_PORT = "3306"

Save with Ctrl+S. Do not share this file or your real password publicly.

## 5. Create database tables

From the terminal in the same folder as manage.py, run each command separately:

    .venv\Scripts\python.exe manage.py makemigrations courses
    .venv\Scripts\python.exe manage.py migrate
    .venv\Scripts\python.exe manage.py check

makemigrations creates migration files from courses/models.py; migrate creates the real MySQL tables, relationships, session tables and Django authentication tables. Do not manually create duplicate tables.

## 6. Create the owner account

Run:

    .venv\Scripts\python.exe manage.py createsuperuser

Enter a username (for example, admin), an email and a secure password twice. The password does not appear in the terminal while you type. This is a website login, different from the MySQL password.

## 7. Optional: add demonstration data

Run:

    .venv\Scripts\python.exe manage.py seed_courses

This adds four example courses and upcoming batches. Skip this command if you want to enter all data manually.

## 8. Run the application

    .venv\Scripts\python.exe manage.py runserver

Keep this terminal open. In Google Chrome or Microsoft Edge enter:

- Visitor homepage: http://127.0.0.1:8000/
- Owner administration: http://127.0.0.1:8000/admin/
- Registered student login: http://127.0.0.1:8000/accounts/login/
- Registration: http://127.0.0.1:8000/register/
- Student dashboard: http://127.0.0.1:8000/dashboard/

Press Ctrl+C in VS Code to stop the server. To start again, reopen the project and rerun the runserver command. Do not run migrations every time unless the database schema has changed.

## 9. Owner workflow (admin)

1. Visit /admin/ and log in with the superuser account.
2. Categories > Add: create a category such as Programming.
3. Courses > Add: select the category, enter course name, description, duration in weeks, and fees; leave Active checked.
4. Batches > Add: choose the course, enter batch name, start/end date, timing, seats and Open status.
5. Students: view registered student/professional profiles.
6. Admissions: open a pending application, change its status to Approved or Rejected, optionally add an owner note, then Save.
7. Users: manage accounts; click a user, then use the password-change link in the admin user page to reset a forgotten password. Do not modify password hashes manually.
8. Log out or use a second browser to test the public interface as a visitor.

The website's owner uses Django's built-in administration interface, which provides create, read, update and delete functionality.

## 10. Student workflow

1. Open the visitor homepage in the other browser (or an InPrivate/Incognito window).
2. Create a free account; select Student or Professional. Enter a unique username/email and a strong password.
3. Browse Courses or Upcoming batches and use the search box.
4. Apply for an open future batch. A pending admission is automatically created. Duplicate applications are prevented.
5. Open Dashboard to view admission status. The owner can approve or reject the record. After the owner saves a change, refresh the student dashboard.
6. Profile allows editing personal details. Password allows changing the current password.
7. Logout returns to the homepage.

Visitors can view course and upcoming batch lists without registering. They cannot apply. Registration does not charge anything; a displayed course fee is informational only. Online payment is not part of this application.

## 11. Check your data in MySQL Workbench

Run these queries after creating the Django tables:

    USE coursebookingdb;
    SHOW TABLES;
    SELECT id, username, email, is_superuser, is_staff FROM auth_user;
    SELECT * FROM courses_category;
    SELECT * FROM courses_course;
    SELECT * FROM courses_batch;
    SELECT * FROM courses_student;
    SELECT * FROM courses_admission;

For the student admission list with readable names:

    SELECT u.username, c.name AS course, b.name AS batch, a.status, a.applied_at
    FROM courses_admission a
    JOIN courses_student s ON a.student_id = s.id
    JOIN auth_user u ON s.user_id = u.id
    JOIN courses_batch b ON a.batch_id = b.id
    JOIN courses_course c ON b.course_id = c.id;

Do not store or reveal plaintext website passwords. Django stores password hashes in auth_user.

## 12. Files to understand for your project viva

- courseproject/settings.py: application, database, templates and authentication settings.
- courseproject/database_config.py: the local MySQL connection details.
- courseproject/urls.py: project routes and Django login/logout/admin views.
- courses/models.py: Category, Course, Batch, Student and Admission tables.
- courses/forms.py: registration and profile validation.
- courses/views.py: home, lists, registration, dashboard, profile and admission logic.
- courses/urls.py: app routes.
- courses/admin.py: owner management features.
- templates/: HTML pages.
- static/css/style.css: frontend styling.
- static/js/app.js: client-side application confirmation and double-click prevention.
- courses/tests.py: automated application-flow tests.
- setup_mysql.sql: schema and database-account setup.

## 13. Optional automated tests

The ordinary application runs on MySQL. To run the bundled automated tests without giving the application account permission to create a MySQL test database, temporarily use SQLite in a **Command Prompt** terminal:

    set COURSE_USE_SQLITE=1
    .venv\Scripts\python.exe manage.py test courses
    set COURSE_USE_SQLITE=

The last line clears the switch, restoring MySQL. These tests cover visitor browsing, registration, duplicate applications, student/owner permissions and closed batches.

## 14. Common errors

- 'mysql' is not recognized: you can run all SQL inside MySQL Workbench instead of CMD.
- 'pip' blocked: use .venv\Scripts\python.exe -m pip, or contact device administrator if the executable remains blocked.
- No module named django: install requirements using the same virtual-environment Python that runs manage.py.
- No module named MySQLdb: ensure mysqlclient installed with .venv\Scripts\python.exe -m pip install mysqlclient.
- Access denied for user course_app: verify the password, host and MySQL permissions in Workbench and database_config.py.
- Can't connect to MySQL server / connection refused: confirm MySQL Server is running. On Windows, open Services (services.msc) and check MySQL80 (your actual service name may differ).
- Unknown database: run setup_mysql.sql and verify SHOW DATABASES.
- no such table / table doesn't exist: run makemigrations courses and migrate.
- Port already in use: run .venv\Scripts\python.exe manage.py runserver 8001 and open http://127.0.0.1:8001/.
- Accessing http://127.0.0.1:8000 from another phone: localhost is your own computer, and these local settings are intentionally not configured for other devices.

## Local-development limitations

This is a local academic starter project, not a public production deployment. Set a production secret key, DEBUG=False, HTTPS, production database configuration and deployment settings before publishing. No payment gateway, email reset, external hosting, or advanced concurrent approval workflow is included. The owner resets passwords inside the Django admin. Each admission is reviewed by one owner; database-level unique constraints guard duplicate applications. The project uses local CSS and vanilla JavaScript rather than Bootstrap or JavaScript libraries.
