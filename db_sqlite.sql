-- SQLite version of the gym management database schema
-- Converted from Oracle SQL to SQLite syntax

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS MemberPromotion;
DROP TABLE IF EXISTS Promotion;
DROP TABLE IF EXISTS EquipmentCare;
DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS SessionEquipment;
DROP TABLE IF EXISTS Equipment;
DROP TABLE IF EXISTS WorkoutSession;
DROP TABLE IF EXISTS MemberClass;
DROP TABLE IF EXISTS FitnessClass;
DROP TABLE IF EXISTS Trainer;
DROP TABLE IF EXISTS Member;
DROP TABLE IF EXISTS MembershipPlan;

-- Create tables with proper structure and constraints
CREATE TABLE MembershipPlan (
    MembershipID INTEGER PRIMARY KEY AUTOINCREMENT,
    PlanName TEXT NOT NULL,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    Price REAL NOT NULL CHECK (Price > 0)
);

CREATE TABLE Member (
    MemberID INTEGER PRIMARY KEY AUTOINCREMENT,
    FirstName TEXT NOT NULL,
    LastName TEXT NOT NULL,
    Gender TEXT CHECK (Gender IN ('Male', 'Female')),
    DateOfBirth DATE NOT NULL,
    PhoneNumber TEXT,
    Email TEXT UNIQUE NOT NULL,
    JoinDate DATE DEFAULT (date('now')),
    MembershipID INTEGER,
    FOREIGN KEY (MembershipID) REFERENCES MembershipPlan(MembershipID)
);

CREATE TABLE Trainer (
    TrainerID INTEGER PRIMARY KEY AUTOINCREMENT,
    FirstName TEXT NOT NULL,
    LastName TEXT NOT NULL,
    Specialty TEXT,
    PhoneNumber TEXT,
    Email TEXT UNIQUE NOT NULL,
    TrainerType TEXT CHECK (TrainerType IN ('Personal', 'Group')),
    MaxClients INTEGER DEFAULT NULL -- Only for Personal trainers
);

CREATE TABLE FitnessClass (
    ClassID INTEGER PRIMARY KEY AUTOINCREMENT,
    ClassName TEXT NOT NULL,
    TrainerID INTEGER,
    Schedule TEXT,
    RoomNumber TEXT,
    MaxCapacity INTEGER DEFAULT 20,
    FOREIGN KEY (TrainerID) REFERENCES Trainer(TrainerID)
);

CREATE TABLE MemberClass (
    MemberID INTEGER,
    ClassID INTEGER,
    EnrollmentDate DATE DEFAULT (date('now')),
    PRIMARY KEY (MemberID, ClassID),
    FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    FOREIGN KEY (ClassID) REFERENCES FitnessClass(ClassID) ON DELETE CASCADE
);

CREATE TABLE WorkoutSession (
    SessionID INTEGER PRIMARY KEY AUTOINCREMENT,
    MemberID INTEGER NOT NULL,
    TrainerID INTEGER,
    SessionDate DATE DEFAULT (date('now')),
    Duration INTEGER CHECK (Duration > 0), -- Duration in minutes
    SessionType TEXT,
    FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    FOREIGN KEY (TrainerID) REFERENCES Trainer(TrainerID)
);

CREATE TABLE Equipment (
    EquipmentID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Category TEXT,
    PurchaseDate DATE DEFAULT (date('now')),
    Status TEXT DEFAULT 'Active' CHECK (Status IN ('Active', 'Maintenance', 'Retired'))
);

CREATE TABLE SessionEquipment (
    SessionID INTEGER,
    EquipmentID INTEGER,
    PRIMARY KEY (SessionID, EquipmentID),
    FOREIGN KEY (SessionID) REFERENCES WorkoutSession(SessionID) ON DELETE CASCADE,
    FOREIGN KEY (EquipmentID) REFERENCES Equipment(EquipmentID)
);

CREATE TABLE Payment (
    PaymentID INTEGER PRIMARY KEY AUTOINCREMENT,
    MemberID INTEGER NOT NULL,
    PaymentDate DATE DEFAULT (date('now')),
    Amount REAL NOT NULL CHECK (Amount > 0),
    PaymentMethod TEXT CHECK (PaymentMethod IN ('Cash', 'Credit Card', 'Debit Card', 'Bank Transfer', 'Online')),
    Description TEXT,
    FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE
);

CREATE TABLE Attendance (
    AttendanceID INTEGER PRIMARY KEY AUTOINCREMENT,
    MemberID INTEGER NOT NULL,
    AttendanceDate DATE DEFAULT (date('now')),
    CheckInTime TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CheckOutTime TIMESTAMP,
    FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE
);

CREATE TABLE EquipmentCare (
    CareID INTEGER PRIMARY KEY AUTOINCREMENT,
    EquipmentID INTEGER NOT NULL,
    LastServiceDate DATE,
    NextServiceDate DATE NOT NULL,
    MaintenanceType TEXT,
    Cost REAL CHECK (Cost >= 0),
    Notes TEXT,
    FOREIGN KEY (EquipmentID) REFERENCES Equipment(EquipmentID) ON DELETE CASCADE
);

CREATE TABLE Promotion (
    PromotionID INTEGER PRIMARY KEY AUTOINCREMENT,
    PromotionName TEXT NOT NULL,
    DiscountPercentage REAL CHECK (DiscountPercentage BETWEEN 0 AND 100),
    FixedDiscount REAL CHECK (FixedDiscount >= 0),
    StartDate DATE DEFAULT (date('now')),
    EndDate DATE NOT NULL,
    IsActive TEXT DEFAULT 'Y' CHECK (IsActive IN ('Y', 'N'))
);

CREATE TABLE MemberPromotion (
    MemberID INTEGER,
    PromotionID INTEGER,
    AppliedDate DATE DEFAULT (date('now')),
    PRIMARY KEY (MemberID, PromotionID),
    FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    FOREIGN KEY (PromotionID) REFERENCES Promotion(PromotionID) ON DELETE CASCADE
);

-- Create indexes for better performance
CREATE INDEX idx_member_email ON Member(Email);
CREATE INDEX idx_member_join_date ON Member(JoinDate);
CREATE INDEX idx_payment_date ON Payment(PaymentDate);
CREATE INDEX idx_attendance_date ON Attendance(AttendanceDate);
CREATE INDEX idx_equipment_care_next_service ON EquipmentCare(NextServiceDate);
CREATE INDEX idx_promotion_dates ON Promotion(StartDate, EndDate);
CREATE INDEX idx_session_date ON WorkoutSession(SessionDate);

-- Create views for common queries
CREATE VIEW v_active_members AS
SELECT m.*, mp.PlanName, mp.Price
FROM Member m
JOIN MembershipPlan mp ON m.MembershipID = mp.MembershipID
WHERE mp.StartDate <= date('now') AND mp.EndDate >= date('now');

CREATE VIEW v_equipment_maintenance_due AS
SELECT e.*, ec.NextServiceDate, ec.MaintenanceType,
       CASE 
           WHEN ec.NextServiceDate <= date('now') THEN 'Overdue'
           WHEN ec.NextServiceDate <= date('now', '+30 days') THEN 'Due Soon'
           ELSE 'Scheduled'
       END AS MaintenanceStatus
FROM Equipment e
JOIN EquipmentCare ec ON e.EquipmentID = ec.EquipmentID
WHERE e.Status = 'Active'
ORDER BY ec.NextServiceDate;

CREATE VIEW v_trainer_workload AS
SELECT t.TrainerID, t.FirstName, t.LastName, t.TrainerType,
       COUNT(CASE WHEN t.TrainerType = 'Personal' THEN ws.SessionID END) AS PersonalSessions,
       COUNT(CASE WHEN t.TrainerType = 'Group' THEN fc.ClassID END) AS GroupClasses
FROM Trainer t
LEFT JOIN WorkoutSession ws ON t.TrainerID = ws.TrainerID
LEFT JOIN FitnessClass fc ON t.TrainerID = fc.TrainerID
GROUP BY t.TrainerID, t.FirstName, t.LastName, t.TrainerType;

-- Insert sample data
INSERT INTO MembershipPlan (PlanName, StartDate, EndDate, Price) VALUES
('Basic Monthly', '2024-01-01', '2024-12-31', 29.99),
('Premium Monthly', '2024-01-01', '2024-12-31', 49.99),
('Annual Basic', '2024-01-01', '2024-12-31', 299.99),
('Annual Premium', '2024-01-01', '2024-12-31', 499.99);

INSERT INTO Trainer (FirstName, LastName, Specialty, PhoneNumber, Email, TrainerType, MaxClients) VALUES
('John', 'Smith', 'Weight Training', '555-0101', 'john.smith@gym.com', 'Personal', 10),
('Sarah', 'Johnson', 'Yoga', '555-0102', 'sarah.johnson@gym.com', 'Group', NULL),
('Mike', 'Davis', 'CrossFit', '555-0103', 'mike.davis@gym.com', 'Group', NULL),
('Lisa', 'Wilson', 'Personal Training', '555-0104', 'lisa.wilson@gym.com', 'Personal', 8);

INSERT INTO Member (FirstName, LastName, Gender, DateOfBirth, PhoneNumber, Email, MembershipID) VALUES
('Alice', 'Brown', 'Female', '1990-05-15', '555-1001', 'alice.brown@email.com', 1),
('Bob', 'Miller', 'Male', '1985-08-22', '555-1002', 'bob.miller@email.com', 2),
('Carol', 'Garcia', 'Female', '1992-03-10', '555-1003', 'carol.garcia@email.com', 1),
('David', 'Martinez', 'Male', '1988-11-05', '555-1004', 'david.martinez@email.com', 3);

INSERT INTO FitnessClass (ClassName, TrainerID, Schedule, RoomNumber, MaxCapacity) VALUES
('Morning Yoga', 2, 'Mon/Wed/Fri 8:00 AM', 'Room A', 15),
('CrossFit Bootcamp', 3, 'Tue/Thu 6:00 PM', 'Room B', 12),
('Evening Yoga', 2, 'Mon/Wed 7:00 PM', 'Room A', 20);

INSERT INTO Equipment (Name, Category, Status) VALUES
('Treadmill #1', 'Cardio', 'Active'),
('Bench Press', 'Strength', 'Active'),
('Rowing Machine', 'Cardio', 'Maintenance'),
('Dumbbells Set', 'Strength', 'Active'),
('Elliptical #1', 'Cardio', 'Active');

-- Sample workout sessions
INSERT INTO WorkoutSession (MemberID, TrainerID, SessionDate, Duration, SessionType) VALUES
(1, 1, '2024-01-15', 60, 'Personal Training'),
(2, 1, '2024-01-16', 45, 'Personal Training'),
(3, NULL, '2024-01-17', 30, 'Solo Workout'),
(4, 4, '2024-01-18', 90, 'Personal Training');

-- Sample promotions
INSERT INTO Promotion (PromotionName, DiscountPercentage, StartDate, EndDate, IsActive) VALUES
('New Year Special', 20.0, '2024-01-01', '2024-01-31', 'Y'),
('Summer Fitness', 15.0, '2024-06-01', '2024-08-31', 'Y');

-- Sample equipment care records
INSERT INTO EquipmentCare (EquipmentID, LastServiceDate, NextServiceDate, MaintenanceType, Cost, Notes) VALUES
(1, '2024-01-01', '2024-04-01', 'Routine Maintenance', 150.00, 'Belt replacement and calibration'),
(3, '2024-01-10', '2024-02-10', 'Repair', 75.00, 'Chain lubrication needed'),
(5, '2024-01-05', '2024-07-05', 'Routine Maintenance', 100.00, 'General inspection and cleaning');
