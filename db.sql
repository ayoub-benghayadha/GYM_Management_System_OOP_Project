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
    MembershipID NUMBER PRIMARY KEY,
    PlanName VARCHAR2(50) NOT NULL,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    Price NUMBER(8,2) NOT NULL CHECK (Price > 0)
);

CREATE TABLE Member (
    MemberID NUMBER PRIMARY KEY,
    FirstName VARCHAR2(50) NOT NULL,
    LastName VARCHAR2(50) NOT NULL,
    Gender VARCHAR2(10) CHECK (Gender IN ('Male', 'Female')),
    DateOfBirth DATE NOT NULL,
    PhoneNumber VARCHAR2(20),
    Email VARCHAR2(100) UNIQUE NOT NULL,
    JoinDate DATE DEFAULT SYSDATE,
    MembershipID NUMBER,
    CONSTRAINT fk_member_membership FOREIGN KEY (MembershipID) REFERENCES MembershipPlan(MembershipID)
);

CREATE TABLE Trainer (
    TrainerID NUMBER PRIMARY KEY,
    FirstName VARCHAR2(50) NOT NULL,
    LastName VARCHAR2(50) NOT NULL,
    Specialty VARCHAR2(100),
    PhoneNumber VARCHAR2(20),
    Email VARCHAR2(100) UNIQUE NOT NULL,
    TrainerType VARCHAR2(20) CHECK (TrainerType IN ('Personal', 'Group')),
    MaxClients NUMBER DEFAULT NULL -- Only for Personal trainers
);

CREATE TABLE FitnessClass (
    ClassID NUMBER PRIMARY KEY,
    ClassName VARCHAR2(50) NOT NULL,
    TrainerID NUMBER,
    Schedule VARCHAR2(100),
    RoomNumber VARCHAR2(20),
    MaxCapacity NUMBER DEFAULT 20,
    CONSTRAINT fk_class_trainer FOREIGN KEY (TrainerID) REFERENCES Trainer(TrainerID)
);

CREATE TABLE MemberClass (
    MemberID NUMBER,
    ClassID NUMBER,
    EnrollmentDate DATE DEFAULT SYSDATE,
    PRIMARY KEY (MemberID, ClassID),
    CONSTRAINT fk_mc_member FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    CONSTRAINT fk_mc_class FOREIGN KEY (ClassID) REFERENCES FitnessClass(ClassID) ON DELETE CASCADE
);

CREATE TABLE WorkoutSession (
    SessionID NUMBER PRIMARY KEY,
    MemberID NUMBER NOT NULL,
    TrainerID NUMBER,
    SessionDate DATE DEFAULT SYSDATE,
    Duration NUMBER(5) CHECK (Duration > 0), -- Duration in minutes
    SessionType VARCHAR2(50),
    CONSTRAINT fk_ws_member FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    CONSTRAINT fk_ws_trainer FOREIGN KEY (TrainerID) REFERENCES Trainer(TrainerID)
);

CREATE TABLE Equipment (
    EquipmentID NUMBER PRIMARY KEY,
    Name VARCHAR2(50) NOT NULL,
    Category VARCHAR2(50),
    PurchaseDate DATE DEFAULT SYSDATE,
    Status VARCHAR2(20) DEFAULT 'Active' CHECK (Status IN ('Active', 'Maintenance', 'Retired'))
);

CREATE TABLE SessionEquipment (
    SessionID NUMBER,
    EquipmentID NUMBER,
    PRIMARY KEY (SessionID, EquipmentID),
    CONSTRAINT fk_se_session FOREIGN KEY (SessionID) REFERENCES WorkoutSession(SessionID) ON DELETE CASCADE,
    CONSTRAINT fk_se_equipment FOREIGN KEY (EquipmentID) REFERENCES Equipment(EquipmentID)
);

CREATE TABLE Payment (
    PaymentID NUMBER PRIMARY KEY,
    MemberID NUMBER NOT NULL,
    PaymentDate DATE DEFAULT SYSDATE,
    Amount NUMBER(10,2) NOT NULL CHECK (Amount > 0),
    PaymentMethod VARCHAR2(50) CHECK (PaymentMethod IN ('Cash', 'Credit Card', 'Debit Card', 'Bank Transfer', 'Online')),
    Description VARCHAR2(200),
    CONSTRAINT fk_payment_member FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE
);

CREATE TABLE Attendance (
    AttendanceID NUMBER PRIMARY KEY,
    MemberID NUMBER NOT NULL,
    AttendanceDate DATE DEFAULT SYSDATE,
    CheckInTime TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CheckOutTime TIMESTAMP,
    CONSTRAINT fk_attendance_member FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    CONSTRAINT chk_checkout_after_checkin CHECK (CheckOutTime IS NULL OR CheckOutTime > CheckInTime)
);

CREATE TABLE EquipmentCare (
    CareID NUMBER PRIMARY KEY,
    EquipmentID NUMBER NOT NULL,
    LastServiceDate DATE,
    NextServiceDate DATE NOT NULL,
    MaintenanceType VARCHAR2(50),
    Cost NUMBER(8,2) CHECK (Cost >= 0),
    Notes VARCHAR2(500),
    CONSTRAINT fk_care_equipment FOREIGN KEY (EquipmentID) REFERENCES Equipment(EquipmentID) ON DELETE CASCADE,
    CONSTRAINT chk_service_dates CHECK (NextServiceDate > LastServiceDate OR LastServiceDate IS NULL)
);

CREATE TABLE Promotion (
    PromotionID NUMBER PRIMARY KEY,
    PromotionName VARCHAR2(100) NOT NULL,
    DiscountPercentage NUMBER(5,2) CHECK (DiscountPercentage BETWEEN 0 AND 100),
    FixedDiscount NUMBER(8,2) CHECK (FixedDiscount >= 0),
    StartDate DATE DEFAULT SYSDATE,
    EndDate DATE NOT NULL,
    IsActive CHAR(1) DEFAULT 'Y' CHECK (IsActive IN ('Y', 'N')),
    CONSTRAINT chk_promotion_dates CHECK (EndDate > StartDate),
    CONSTRAINT chk_discount_type CHECK (
        (DiscountPercentage IS NOT NULL AND FixedDiscount IS NULL) OR
        (DiscountPercentage IS NULL AND FixedDiscount IS NOT NULL)
    )
);

CREATE TABLE MemberPromotion (
    MemberID NUMBER,
    PromotionID NUMBER,
    AppliedDate DATE DEFAULT SYSDATE,
    PRIMARY KEY (MemberID, PromotionID),
    CONSTRAINT fk_mp_member FOREIGN KEY (MemberID) REFERENCES Member(MemberID) ON DELETE CASCADE,
    CONSTRAINT fk_mp_promotion FOREIGN KEY (PromotionID) REFERENCES Promotion(PromotionID) ON DELETE CASCADE
);

-- Create sequences for auto-incrementing primary keys
CREATE SEQUENCE seq_membership_id START WITH 1001 INCREMENT BY 1;
CREATE SEQUENCE seq_member_id START WITH 2001 INCREMENT BY 1;
CREATE SEQUENCE seq_trainer_id START WITH 201 INCREMENT BY 1;
CREATE SEQUENCE seq_class_id START WITH 301 INCREMENT BY 1;
CREATE SEQUENCE seq_session_id START WITH 401 INCREMENT BY 1;
CREATE SEQUENCE seq_equipment_id START WITH 501 INCREMENT BY 1;
CREATE SEQUENCE seq_payment_id START WITH 601 INCREMENT BY 1;
CREATE SEQUENCE seq_attendance_id START WITH 701 INCREMENT BY 1;
CREATE SEQUENCE seq_care_id START WITH 801 INCREMENT BY 1;
CREATE SEQUENCE seq_promotion_id START WITH 901 INCREMENT BY 1;

-- Create indexes for better performance
CREATE INDEX idx_member_email ON Member(Email);
CREATE INDEX idx_member_join_date ON Member(JoinDate);
CREATE INDEX idx_payment_date ON Payment(PaymentDate);
CREATE INDEX idx_attendance_date ON Attendance(AttendanceDate);
CREATE INDEX idx_equipment_care_next_service ON EquipmentCare(NextServiceDate);
CREATE INDEX idx_promotion_dates ON Promotion(StartDate, EndDate);
CREATE INDEX idx_session_date ON WorkoutSession(SessionDate);

-- Create views for common queries
CREATE OR REPLACE VIEW v_active_members AS
SELECT m.*, mp.PlanName, mp.Price
FROM Member m
JOIN MembershipPlan mp ON m.MembershipID = mp.MembershipID
WHERE mp.StartDate <= SYSDATE AND mp.EndDate >= SYSDATE;

CREATE OR REPLACE VIEW v_equipment_maintenance_due AS
SELECT e.*, ec.NextServiceDate, ec.MaintenanceType,
       CASE 
           WHEN ec.NextServiceDate <= SYSDATE THEN 'Overdue'
           WHEN ec.NextServiceDate <= SYSDATE + 30 THEN 'Due Soon'
           ELSE 'Scheduled'
       END AS MaintenanceStatus
FROM Equipment e
JOIN EquipmentCare ec ON e.EquipmentID = ec.EquipmentID
WHERE e.Status = 'Active'
ORDER BY ec.NextServiceDate;

CREATE OR REPLACE VIEW v_trainer_workload AS
SELECT t.TrainerID, t.FirstName, t.LastName, t.TrainerType,
       COUNT(CASE WHEN t.TrainerType = 'Personal' THEN ws.SessionID END) AS PersonalSessions,
       COUNT(CASE WHEN t.TrainerType = 'Group' THEN fc.ClassID END) AS GroupClasses
FROM Trainer t
LEFT JOIN WorkoutSession ws ON t.TrainerID = ws.TrainerID
LEFT JOIN FitnessClass fc ON t.TrainerID = fc.TrainerID
GROUP BY t.TrainerID, t.FirstName, t.LastName, t.TrainerType;

-- Sample triggers for audit trails
CREATE OR REPLACE TRIGGER trg_member_audit
    BEFORE UPDATE ON Member
    FOR EACH ROW
BEGIN
    -- Log membership changes or other important updates
    IF :OLD.MembershipID != :NEW.MembershipID THEN
        INSERT INTO Payment (PaymentID, MemberID, PaymentDate, Amount, PaymentMethod, Description)
        VALUES (seq_payment_id.NEXTVAL, :NEW.MemberID, SYSDATE, 0, 'System', 
               'Membership changed from ' || :OLD.MembershipID || ' to ' || :NEW.MembershipID);
    END IF;
END;

-- Functions for business logic
CREATE OR REPLACE FUNCTION get_member_total_payments(p_member_id NUMBER)
RETURN NUMBER
IS
    total_amount NUMBER := 0;
BEGIN
    SELECT NVL(SUM(Amount), 0)
    INTO total_amount
    FROM Payment
    WHERE MemberID = p_member_id;
    
    RETURN total_amount;
END;

CREATE OR REPLACE FUNCTION is_equipment_due_for_maintenance(p_equipment_id NUMBER)
RETURN VARCHAR2
IS
    next_service_date DATE;
    days_until_service NUMBER;
BEGIN
    SELECT NextServiceDate
    INTO next_service_date
    FROM EquipmentCare
    WHERE EquipmentID = p_equipment_id
    AND ROWNUM = 1
    ORDER BY NextServiceDate DESC;
    
    days_until_service := next_service_date - SYSDATE;
    
    IF days_until_service <= 0 THEN
        RETURN 'OVERDUE';
    ELSIF days_until_service <= 30 THEN
        RETURN 'DUE_SOON';
    ELSE
        RETURN 'SCHEDULED';
    END IF;
    
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 'NO_MAINTENANCE_RECORD';
END;

