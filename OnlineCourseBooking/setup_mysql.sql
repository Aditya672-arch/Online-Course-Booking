-- Run this in MySQL Workbench, connected as root or another database administrator.
-- FIRST replace REPLACE_WITH_YOUR_PASSWORD with a new strong password.
-- Put exactly the same password in courseproject/database_config.py.
CREATE DATABASE IF NOT EXISTS coursebookingdb
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'course_app'@'127.0.0.1'
    IDENTIFIED BY 'REPLACE_WITH_YOUR_PASSWORD';

GRANT ALL PRIVILEGES ON coursebookingdb.* TO 'course_app'@'127.0.0.1';

SHOW DATABASES;
-- Django migrations will create the project tables automatically.
