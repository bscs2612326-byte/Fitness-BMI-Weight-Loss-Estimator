-- =========================================================
-- IronPulse Fitness - MySQL database
-- Run in MySQL Workbench or: mysql -u root -p < schema.sql
-- =========================================================

CREATE DATABASE IF NOT EXISTS fitness_db;
USE fitness_db;

-- Drop in reverse order (child table first) so re-running works
DROP TABLE IF EXISTS Progress_Logs;
DROP TABLE IF EXISTS Workouts;
DROP TABLE IF EXISTS Members;

-- ---------------------------------------------------------
-- 1. Members: one row per person who registers
-- ---------------------------------------------------------
CREATE TABLE Members (
    member_id    INT AUTO_INCREMENT PRIMARY KEY,
    full_name    VARCHAR(100) NOT NULL,
    email        VARCHAR(100) NOT NULL UNIQUE,
    phone        VARCHAR(20),
    gender       ENUM('Male', 'Female', 'Other'),
    age          INT CHECK (age BETWEEN 12 AND 100),
    height_cm    DECIMAL(5,2) NOT NULL,
    weight_kg    DECIMAL(5,2) NOT NULL,
    membership   ENUM('Basic', 'Pro', 'Elite') DEFAULT 'Basic',
    joined_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------
-- 2. Workouts: the catalogue of exercises / plans
-- ---------------------------------------------------------
CREATE TABLE Workouts (
    workout_id         INT AUTO_INCREMENT PRIMARY KEY,
    workout_name       VARCHAR(100) NOT NULL,
    category           ENUM('Cardio', 'Strength', 'Flexibility', 'HIIT') NOT NULL,
    difficulty         ENUM('Beginner', 'Intermediate', 'Advanced') DEFAULT 'Beginner',
    calories_per_hour  INT NOT NULL
);

-- ---------------------------------------------------------
-- 3. Progress_Logs: one row every time a member works out
--    Links Members and Workouts using foreign keys
-- ---------------------------------------------------------
CREATE TABLE Progress_Logs (
    log_id           INT AUTO_INCREMENT PRIMARY KEY,
    member_id        INT NOT NULL,
    workout_id       INT NOT NULL,
    log_date         DATE NOT NULL,
    duration_hours   DECIMAL(4,2) NOT NULL,
    calories_burned  INT,
    weight_kg        DECIMAL(5,2),
    bmi              DECIMAL(4,1),
    FOREIGN KEY (member_id)  REFERENCES Members(member_id)  ON DELETE CASCADE,
    FOREIGN KEY (workout_id) REFERENCES Workouts(workout_id)
);

-- ---------------------------------------------------------
-- Sample data
-- ---------------------------------------------------------
INSERT INTO Members (full_name, email, phone, gender, age, height_cm, weight_kg, membership) VALUES
('Ayesha Khan',  'ayesha@example.com', '0300-1111111', 'Female', 24, 162.0, 70.0, 'Pro'),
('Bilal Ahmed',  'bilal@example.com',  '0301-2222222', 'Male',   28, 178.0, 82.0, 'Elite'),
('Sara Malik',   'sara@example.com',   '0302-3333333', 'Female', 31, 158.0, 72.5, 'Basic');

INSERT INTO Workouts (workout_name, category, difficulty, calories_per_hour) VALUES
('Treadmill Run',     'Cardio',      'Beginner',     600),
('Full Body Weights', 'Strength',    'Intermediate', 400),
('Yoga Flow',         'Flexibility', 'Beginner',     250),
('Tabata Circuit',    'HIIT',        'Advanced',     750);

INSERT INTO Progress_Logs (member_id, workout_id, log_date, duration_hours, calories_burned, weight_kg, bmi) VALUES
(1, 1, '2026-11-02', 1.00, 600, 70.0, 26.7),
(1, 4, '2026-11-04', 0.50, 375, 69.6, 26.5),
(1, 1, '2026-11-09', 1.50, 900, 69.1, 26.3),
(2, 2, '2026-11-03', 1.50, 600, 82.0, 25.9),
(2, 2, '2026-11-10', 2.00, 800, 81.7, 25.8),
(3, 3, '2026-11-05', 1.00, 250, 72.5, 29.0),
(3, 1, '2026-11-12', 0.75, 450, 72.0, 28.8);