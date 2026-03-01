-- Smart Bus Attendance System Database Schema
-- Created: February 2026
-- Database: MySQL 8.0+

-- Drop existing database if exists (caution: this will delete all data)
-- DROP DATABASE IF EXISTS smart_bus_attendance;

-- Create database
CREATE DATABASE IF NOT EXISTS smart_bus_attendance 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Use the database
USE smart_bus_attendance;

-- ============================================
-- Table: admins
-- Description: Stores admin user credentials
-- ============================================
CREATE TABLE IF NOT EXISTS admins (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: students
-- Description: Stores student information and face encodings
-- ============================================
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    bus_route VARCHAR(50) NOT NULL,
    parent_phone VARCHAR(15) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    face_encoding TEXT,
    face_captured BOOLEAN DEFAULT FALSE,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_department (department),
    INDEX idx_bus_route (bus_route),
    INDEX idx_active (is_active),
    INDEX idx_face_captured (face_captured)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: attendance
-- Description: Stores daily attendance records
-- ============================================
CREATE TABLE IF NOT EXISTS attendance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20) NOT NULL,
    attendance_date DATE NOT NULL,
    attendance_time TIME NOT NULL,
    status ENUM('present', 'absent') DEFAULT 'present',
    marked_by ENUM('face_recognition', 'manual', 'admin') DEFAULT 'face_recognition',
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    UNIQUE KEY unique_attendance (student_id, attendance_date),
    INDEX idx_date (attendance_date),
    INDEX idx_status (status),
    INDEX idx_student_date (student_id, attendance_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: sms_logs
-- Description: Stores SMS notification history
-- ============================================
CREATE TABLE IF NOT EXISTS sms_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20),
    phone_number VARCHAR(15) NOT NULL,
    message TEXT NOT NULL,
    message_type ENUM('attendance', 'absent', 'custom') DEFAULT 'attendance',
    status ENUM('sent', 'failed', 'pending') DEFAULT 'pending',
    error_message TEXT,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE SET NULL,
    INDEX idx_student (student_id),
    INDEX idx_status (status),
    INDEX idx_sent_date (sent_at),
    INDEX idx_phone (phone_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: system_logs
-- Description: Stores system activity logs (optional)
-- ============================================
CREATE TABLE IF NOT EXISTS system_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    action VARCHAR(100) NOT NULL,
    user_type ENUM('admin', 'student') NOT NULL,
    user_id VARCHAR(50),
    ip_address VARCHAR(45),
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_action (action),
    INDEX idx_user (user_type, user_id),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Insert default admin account
-- Username: admin
-- Password: admin123 (hashed with bcrypt)
-- ============================================
-- Note: You should change this password after first login
INSERT INTO admins (username, password_hash, email) 
VALUES (
    'admin', 
    '$2b$12$EtQuJDu5AUn.3kOZeunpWuys9bD0Qa0PDuqfD/hb/HUM/ZEM1dFWW',
    'admin@smartbus.com'
) ON DUPLICATE KEY UPDATE username=username;

-- ============================================
-- Insert sample students for testing
-- All students have password: student123
-- ============================================
INSERT INTO students (student_id, name, department, bus_route, parent_phone, password_hash, face_captured) VALUES
('STU001', 'Rahul Sharma', 'IT', 'Perundurai', '+919876543210', '$2b$12$0fWCSMHlcOvOtDe7UPrQre9chCpPeOISs91/HYIjwviRkoXaoliTC', FALSE),
('STU002', 'Priya Patel', 'AIDS', 'Erode', '+919876543211', '$2b$12$0fWCSMHlcOvOtDe7UPrQre9chCpPeOISs91/HYIjwviRkoXaoliTC', FALSE),
('STU003', 'Amit Kumar', 'CS', 'Chennimalai', '+919876543212', '$2b$12$0fWCSMHlcOvOtDe7UPrQre9chCpPeOISs91/HYIjwviRkoXaoliTC', FALSE),
('STU004', 'Sneha Verma', 'ECE', 'Perundurai', '+919876543213', '$2b$12$0fWCSMHlcOvOtDe7UPrQre9chCpPeOISs91/HYIjwviRkoXaoliTC', FALSE),
('STU005', 'Vijay Reddy', 'IT', 'Erode', '+919876543214', '$2b$12$0fWCSMHlcOvOtDe7UPrQre9chCpPeOISs91/HYIjwviRkoXaoliTC', FALSE)
ON DUPLICATE KEY UPDATE student_id=student_id;

-- ============================================
-- Views for reporting
-- ============================================

-- View: Daily Attendance Summary
CREATE OR REPLACE VIEW daily_attendance_summary AS
SELECT 
    a.attendance_date,
    COUNT(DISTINCT a.student_id) as total_present,
    (SELECT COUNT(*) FROM students WHERE is_active = TRUE) as total_students,
    (SELECT COUNT(*) FROM students WHERE is_active = TRUE) - COUNT(DISTINCT a.student_id) as total_absent
FROM attendance a
WHERE a.status = 'present'
GROUP BY a.attendance_date;

-- View: Student Attendance Rate
CREATE OR REPLACE VIEW student_attendance_rate AS
SELECT 
    s.student_id,
    s.name,
    s.department,
    s.bus_route,
    COUNT(a.id) as days_present,
    ROUND(COUNT(a.id) * 100.0 / NULLIF((SELECT COUNT(DISTINCT attendance_date) FROM attendance), 0), 2) as attendance_percentage
FROM students s
LEFT JOIN attendance a ON s.student_id = a.student_id AND a.status = 'present'
WHERE s.is_active = TRUE
GROUP BY s.student_id, s.name, s.department, s.bus_route;

-- ============================================
-- Stored Procedures
-- ============================================

DELIMITER //

-- Procedure: Get attendance report for date range
CREATE PROCEDURE IF NOT EXISTS get_attendance_report(
    IN start_date DATE,
    IN end_date DATE,
    IN route_filter VARCHAR(50)
)
BEGIN
    SELECT 
        s.student_id,
        s.name,
        s.department,
        s.bus_route,
        a.attendance_date,
        a.attendance_time,
        a.status,
        a.marked_by
    FROM students s
    LEFT JOIN attendance a ON s.student_id = a.student_id
        AND a.attendance_date BETWEEN start_date AND end_date
    WHERE s.is_active = TRUE
        AND (route_filter IS NULL OR route_filter = '' OR s.bus_route = route_filter)
    ORDER BY a.attendance_date DESC, s.student_id;
END //

-- Procedure: Mark bulk absence for students not marked present today
CREATE PROCEDURE IF NOT EXISTS mark_bulk_absent()
BEGIN
    INSERT INTO attendance (student_id, attendance_date, attendance_time, status, marked_by)
    SELECT 
        s.student_id,
        CURDATE(),
        CURTIME(),
        'absent',
        'admin'
    FROM students s
    WHERE s.is_active = TRUE
        AND s.student_id NOT IN (
            SELECT student_id 
            FROM attendance 
            WHERE attendance_date = CURDATE()
        )
    ON DUPLICATE KEY UPDATE status = 'absent';
END //

DELIMITER ;

-- ============================================
-- Sample attendance data for testing
-- ============================================
INSERT INTO attendance (student_id, attendance_date, attendance_time, status, marked_by) VALUES
('STU001', CURDATE(), '08:15:00', 'present', 'face_recognition'),
('STU002', CURDATE(), '08:20:00', 'present', 'face_recognition')
ON DUPLICATE KEY UPDATE attendance_time = VALUES(attendance_time);

-- ============================================
-- Database setup complete
-- ============================================
SELECT 'Database schema created successfully!' as message;
