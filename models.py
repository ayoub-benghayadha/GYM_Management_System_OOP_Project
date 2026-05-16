import sqlite3
from datetime import datetime, date
from abc import ABC, abstractmethod

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('gym.db')
    conn.row_factory = sqlite3.Row
    return conn

class Person(ABC):
    def __init__(self, first_name, last_name, date_birth=None, gender=None, email=None, phone=None):
        self.first_name = first_name
        self.last_name = last_name
        self.date_birth = date_birth
        self.gender = gender
        self.email = email
        self.phone = phone
        self.id = None

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_age(self):
        if self.date_birth:
            today = date.today()
            birth_date = datetime.strptime(self.date_birth, '%Y-%m-%d').date() if isinstance(self.date_birth, str) else self.date_birth
            return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return None

    def __str__(self):
        return f"{self.__class__.__name__}: {self.get_full_name()} (ID: {self.id})"

class Member(Person):
    def __init__(self, first_name, last_name, date_birth=None, gender=None, email=None, phone=None, membership_id=None, join_date=None):
        super().__init__(first_name, last_name, date_birth, gender, email, phone)
        self.membership_id = membership_id
        self.join_date = join_date
        
    # Properties to match template expectations
    @property
    def MemberID(self):
        return self.id
    
    @property
    def FirstName(self):
        return self.first_name
        
    @property
    def LastName(self):
        return self.last_name
        
    @property
    def Email(self):
        return self.email
        
    @property
    def PhoneNumber(self):
        return self.phone
        
    @property
    def Gender(self):
        return self.gender
        
    @property
    def DateOfBirth(self):
        return self.date_birth
        
    @property
    def MembershipID(self):
        return self.membership_id
        
    @property
    def JoinDate(self):
        return self.join_date

    @classmethod
    def create(cls, first_name, last_name, date_birth=None, gender=None, email=None, phone_number=None, membership_id=None, join_date=None):
        """Create a new member in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Member (FirstName, LastName, DateOfBirth, Gender, Email, PhoneNumber, MembershipID, JoinDate) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                (first_name, last_name, date_birth, gender, email, phone_number, membership_id, join_date)
            )
            conn.commit()
            member_id = cursor.lastrowid
            
            member = cls(first_name, last_name, date_birth, gender, email, phone_number, membership_id, join_date)
            member.id = member_id
            return member
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, member_id):
        """Get member by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM Member WHERE MemberID = ?', (member_id,)).fetchone()
            if row:
                member = cls(row['FirstName'], row['LastName'], row['DateOfBirth'], 
                           row['Gender'], row['Email'], row['PhoneNumber'], row['MembershipID'], row['JoinDate'])
                member.id = row['MemberID']
                return member
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all members"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT m.*, mp.PlanName, mp.Price
                FROM Member m
                LEFT JOIN MembershipPlan mp ON m.MembershipID = mp.MembershipID
                ORDER BY m.LastName, m.FirstName
            ''').fetchall()
            
            members = []
            for row in rows:
                member = cls(row['FirstName'], row['LastName'], row['DateOfBirth'],
                           row['Gender'], row['Email'], row['PhoneNumber'], row['MembershipID'], row['JoinDate'])
                member.id = row['MemberID']
                # Add membership plan info if available
                if 'PlanName' in row and row['PlanName']:
                    member.PlanName = row['PlanName']
                    member.Price = row['Price']
                members.append(member)
            return members
        finally:
            conn.close()

    def update(self):
        """Update member in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE Member SET FirstName=?, LastName=?, DateOfBirth=?, Gender=?, Email=?, PhoneNumber=?, MembershipID=? WHERE MemberID=?',
                (self.first_name, self.last_name, self.date_birth, self.gender, self.email, self.phone, self.membership_id, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete member from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM Member WHERE MemberID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

class Trainer(Person):
    def __init__(self, first_name, last_name, specialty=None, phone=None, email=None, trainer_type=None, max_clients=None):
        super().__init__(first_name, last_name, None, None, email, phone)
        self.specialty = specialty
        self.trainer_type = trainer_type
        self.max_clients = max_clients
        
    # Properties to match template expectations
    @property
    def TrainerID(self):
        return self.id
    
    @property
    def FirstName(self):
        return self.first_name
        
    @property
    def LastName(self):
        return self.last_name
        
    @property
    def Email(self):
        return self.email
        
    @property
    def PhoneNumber(self):
        return self.phone
        
    @property
    def Specialty(self):
        return self.specialty
        
    @property
    def TrainerType(self):
        return self.trainer_type
        
    @property
    def MaxClients(self):
        return self.max_clients

    @classmethod
    def create(cls, first_name, last_name, specialty=None, phone_number=None, email=None, trainer_type=None, max_clients=None):
        """Create a new trainer in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Trainer (FirstName, LastName, Specialty, PhoneNumber, Email, TrainerType, MaxClients) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (first_name, last_name, specialty, phone_number, email, trainer_type, max_clients)
            )
            conn.commit()
            trainer_id = cursor.lastrowid
            
            trainer = cls(first_name, last_name, specialty, phone_number, email, trainer_type, max_clients)
            trainer.id = trainer_id
            return trainer
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, trainer_id):
        """Get trainer by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM Trainer WHERE TrainerID = ?', (trainer_id,)).fetchone()
            if row:
                trainer = cls(row['FirstName'], row['LastName'], row['Specialty'],
                            row['PhoneNumber'], row['Email'], row['TrainerType'], row['MaxClients'])
                trainer.id = row['TrainerID']
                return trainer
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all trainers"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Trainer ORDER BY LastName, FirstName').fetchall()
            trainers = []
            for row in rows:
                trainer = cls(row['FirstName'], row['LastName'], row['Specialty'],
                            row['PhoneNumber'], row['Email'], row['TrainerType'], row['MaxClients'])
                trainer.id = row['TrainerID']
                trainers.append(trainer)
            return trainers
        finally:
            conn.close()

    def update(self):
        """Update trainer in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE Trainer SET FirstName=?, LastName=?, Specialty=?, PhoneNumber=?, Email=?, TrainerType=?, MaxClients=? WHERE TrainerID=?',
                (self.first_name, self.last_name, self.specialty, self.phone, self.email, self.trainer_type, self.max_clients, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete trainer from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM Trainer WHERE TrainerID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

    def get_workload(self):
        """Get trainer's current workload"""
        if self.trainer_type == 'Personal':
            # Count assigned members (this would need a PersonalTraining table)
            return 0  # Placeholder
        else:
            # Count classes assigned
            conn = get_db_connection()
            try:
                result = conn.execute('SELECT COUNT(*) as count FROM FitnessClass WHERE TrainerID = ?', (self.id,)).fetchone()
                return result['count'] if result else 0
            finally:
                conn.close()

class FitnessClass:
    def __init__(self, class_name, trainer_id=None, schedule=None, room_number=None, max_capacity=None):
        self.class_name = class_name
        self.trainer_id = trainer_id
        self.schedule = schedule
        self.room_number = room_number
        self.max_capacity = max_capacity
        self.id = None
        
    # Properties to match template expectations
    @property
    def ClassID(self):
        return self.id
    
    @property
    def ClassName(self):
        return self.class_name
        
    @property
    def TrainerID(self):
        return self.trainer_id
        
    @property
    def Schedule(self):
        return self.schedule
        
    @property
    def RoomNumber(self):
        return self.room_number
        
    @property
    def MaxCapacity(self):
        return self.max_capacity

    @classmethod
    def create(cls, class_name, trainer_id=None, schedule=None, room_number=None, max_capacity=None):
        """Create a new fitness class in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO FitnessClass (ClassName, TrainerID, Schedule, RoomNumber, MaxCapacity) VALUES (?, ?, ?, ?, ?)',
                (class_name, trainer_id, schedule, room_number, max_capacity)
            )
            conn.commit()
            class_id = cursor.lastrowid
            
            fitness_class = cls(class_name, trainer_id, schedule, room_number, max_capacity)
            fitness_class.id = class_id
            return fitness_class
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, class_id):
        """Get fitness class by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM FitnessClass WHERE ClassID = ?', (class_id,)).fetchone()
            if row:
                fitness_class = cls(row['ClassName'], row['TrainerID'], row['Schedule'],
                                  row['RoomNumber'], row['MaxCapacity'])
                fitness_class.id = row['ClassID']
                return fitness_class
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all fitness classes with trainer info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT fc.*, t.FirstName || ' ' || t.LastName as TrainerName,
                       COUNT(mc.MemberID) as EnrolledCount
                FROM FitnessClass fc
                LEFT JOIN Trainer t ON fc.TrainerID = t.TrainerID
                LEFT JOIN MemberClass mc ON fc.ClassID = mc.ClassID
                GROUP BY fc.ClassID
                ORDER BY fc.ClassName
            ''').fetchall()
            
            classes = []
            for row in rows:
                fitness_class = cls(row['ClassName'], row['TrainerID'], row['Schedule'],
                                  row['RoomNumber'], row['MaxCapacity'])
                fitness_class.id = row['ClassID']
                # Add trainer name and enrolled count from the query
                fitness_class.TrainerName = row['TrainerName'] if row['TrainerName'] else 'No Trainer'
                fitness_class.EnrolledCount = row['EnrolledCount'] if row['EnrolledCount'] else 0
                classes.append(fitness_class)
            return classes
        finally:
            conn.close()

    def update(self):
        """Update fitness class in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE FitnessClass SET ClassName=?, TrainerID=?, Schedule=?, RoomNumber=?, MaxCapacity=? WHERE ClassID=?',
                (self.class_name, self.trainer_id, self.schedule, self.room_number, self.max_capacity, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete fitness class from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM FitnessClass WHERE ClassID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

    def get_enrolled_count(self):
        """Get number of enrolled members"""
        conn = get_db_connection()
        try:
            result = conn.execute('SELECT COUNT(*) as count FROM MemberClass WHERE ClassID = ?', (self.id,)).fetchone()
            return result['count'] if result else 0
        finally:
            conn.close()

class Equipment:
    def __init__(self, name, category=None, purchase_date=None, status=None):
        self.name = name
        self.category = category
        self.purchase_date = purchase_date
        self.status = status
        self.id = None
        
    # Properties to match template expectations
    @property
    def EquipmentID(self):
        return self.id
    
    @property
    def Name(self):
        return self.name
        
    @property
    def Category(self):
        return self.category
        
    @property
    def PurchaseDate(self):
        return self.purchase_date
        
    @property
    def Status(self):
        return self.status

    @classmethod
    def create(cls, name, category=None, purchase_date=None, status=None):
        """Create new equipment in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Equipment (Name, Category, PurchaseDate, Status) VALUES (?, ?, ?, ?)',
                (name, category, purchase_date, status)
            )
            conn.commit()
            equipment_id = cursor.lastrowid
            
            equipment = cls(name, category, purchase_date, status)
            equipment.id = equipment_id
            return equipment
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, equipment_id):
        """Get equipment by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM Equipment WHERE EquipmentID = ?', (equipment_id,)).fetchone()
            if row:
                equipment = cls(row['Name'], row['Category'], row['PurchaseDate'], row['Status'])
                equipment.id = row['EquipmentID']
                return equipment
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all equipment"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Equipment ORDER BY Category, Name').fetchall()
            equipment_list = []
            for row in rows:
                equipment = cls(row['Name'], row['Category'], row['PurchaseDate'], row['Status'])
                equipment.id = row['EquipmentID']
                equipment_list.append(equipment)
            return equipment_list
        finally:
            conn.close()

    def update(self):
        """Update equipment in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE Equipment SET Name=?, Category=?, PurchaseDate=?, Status=? WHERE EquipmentID=?',
                (self.name, self.category, self.purchase_date, self.status, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete equipment from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM Equipment WHERE EquipmentID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

class MembershipPlan:
    def __init__(self, plan_name, price, duration_months=None):
        self.plan_name = plan_name
        self.price = price
        self.duration_months = duration_months
        self.id = None
        
    # Properties to match template expectations
    @property
    def MembershipID(self):
        return self.id
    
    @property
    def PlanName(self):
        return self.plan_name
        
    @property
    def Price(self):
        return self.price
        
    @property
    def DurationMonths(self):
        return self.duration_months

    @classmethod
    def get_all(cls):
        """Get all membership plans"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM MembershipPlan ORDER BY PlanName').fetchall()
            plans = []
            for row in rows:
                duration_months = row['DurationMonths'] if 'DurationMonths' in row.keys() else None
                plan = cls(row['PlanName'], row['Price'], duration_months)
                plan.id = row['MembershipID']
                plans.append(plan)
            return plans
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, plan_id):
        """Get membership plan by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM MembershipPlan WHERE MembershipID = ?', (plan_id,)).fetchone()
            if row:
                duration_months = row['DurationMonths'] if 'DurationMonths' in row.keys() else None
                plan = cls(row['PlanName'], row['Price'], duration_months)
                plan.id = row['MembershipID']
                return plan
            return None
        finally:
            conn.close()
from datetime import datetime
import sqlite3

def get_db_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect('gym.db')
    conn.row_factory = sqlite3.Row
    return conn

class Membership:
    def __init__(self, member_id, membership_plan_id, start_date=None, end_date=None):
        self.member_id = member_id
        self.membership_plan_id = membership_plan_id
        self.start_date = start_date
        self.end_date = end_date
        self.id = None
        
    # Properties to match template expectations
    @property
    def MembershipRecordID(self):
        return self.id
    
    @property
    def MemberID(self):
        return self.member_id
        
    @property
    def MembershipID(self):
        return self.membership_plan_id
        
    @property
    def StartDate(self):
        return self.start_date
        
    @property
    def EndDate(self):
        return self.end_date

    @classmethod
    def create(cls, member_id, membership_plan_id, start_date=None, end_date=None):
        """Create a new membership record"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Membership (MemberID, MembershipID, StartDate, EndDate) VALUES (?, ?, ?, ?)',
                (member_id, membership_plan_id, start_date, end_date)
            )
            conn.commit()
            membership_id = cursor.lastrowid
            
            membership = cls(member_id, membership_plan_id, start_date, end_date)
            membership.id = membership_id
            return membership
        finally:
            conn.close()

    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all memberships for a member"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Membership WHERE MemberID = ?', (member_id,)).fetchall()
            memberships = []
            for row in rows:
                membership = cls(row['MemberID'], row['MembershipID'], row['StartDate'], row['EndDate'])
                membership.id = row['MembershipRecordID']
                memberships.append(membership)
            return memberships
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all memberships"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT m.*, mem.FirstName || ' ' || mem.LastName as MemberName, mp.PlanName
                FROM Membership m
                JOIN Member mem ON m.MemberID = mem.MemberID
                JOIN MembershipPlan mp ON m.MembershipID = mp.MembershipID
                ORDER BY m.StartDate DESC
            ''').fetchall()
            memberships = []
            for row in rows:
                membership = cls(row['MemberID'], row['MembershipID'], row['StartDate'], row['EndDate'])
                membership.id = row['MembershipRecordID']
                membership.MemberName = row['MemberName']
                membership.PlanName = row['PlanName']
                memberships.append(membership)
            return memberships
        finally:
            conn.close()

class Payment:
    def __init__(self, member_id, amount, payment_method, payment_date=None, description=None):
        self.member_id = member_id
        self.amount = amount
        self.payment_method = payment_method
        self.payment_date = payment_date or datetime.now().strftime('%Y-%m-%d')
        self.description = description
        self.id = None
        
    # Properties to match template expectations
    @property
    def PaymentID(self):
        return self.id
    
    @property
    def MemberID(self):
        return self.member_id
        
    @property
    def Amount(self):
        return self.amount
        
    @property
    def PaymentMethod(self):
        return self.payment_method
        
    @property
    def PaymentDate(self):
        return self.payment_date
        
    @property
    def Description(self):
        return self.description

    @classmethod
    def create(cls, member_id, amount, payment_method, description=None):
        """Create a new payment record"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Payment (MemberID, Amount, PaymentMethod, PaymentDate, Description) VALUES (?, ?, ?, ?, ?)',
                (member_id, amount, payment_method, datetime.now().strftime('%Y-%m-%d'), description)
            )
            conn.commit()
            payment_id = cursor.lastrowid
            
            payment = cls(member_id, amount, payment_method, datetime.now().strftime('%Y-%m-%d'), description)
            payment.id = payment_id
            return payment
        finally:
            conn.close()

    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all payments for a member"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Payment WHERE MemberID = ? ORDER BY PaymentDate DESC', (member_id,)).fetchall()
            payments = []
            for row in rows:
                payment = cls(row['MemberID'], row['Amount'], row['PaymentMethod'], row['PaymentDate'], row['Description'])
                payment.id = row['PaymentID']
                payments.append(payment)
            return payments
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all payments with member info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT p.*, m.FirstName || ' ' || m.LastName as MemberName
                FROM Payment p
                JOIN Member m ON p.MemberID = m.MemberID
                ORDER BY p.PaymentDate DESC
            ''').fetchall()
            payments = []
            for row in rows:
                payment = cls(row['MemberID'], row['Amount'], row['PaymentMethod'], row['PaymentDate'], row['Description'])
                payment.id = row['PaymentID']
                payment.MemberName = row['MemberName']
                payments.append(payment)
            return payments
        finally:
            conn.close()

class Enrollment:
    def __init__(self, member_id, class_id, enrollment_date=None):
        self.member_id = member_id
        self.class_id = class_id
        self.enrollment_date = enrollment_date or datetime.now().strftime('%Y-%m-%d')
        self.id = None
        
    # Properties to match template expectations
    @property
    def EnrollmentID(self):
        return self.id
    
    @property
    def MemberID(self):
        return self.member_id
        
    @property
    def ClassID(self):
        return self.class_id
        
    @property
    def EnrollmentDate(self):
        return self.enrollment_date

    @classmethod
    def create(cls, member_id, class_id):
        """Create a new enrollment"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO MemberClass (MemberID, ClassID, EnrollmentDate) VALUES (?, ?, ?)',
                (member_id, class_id, datetime.now().strftime('%Y-%m-%d'))
            )
            conn.commit()
            enrollment_id = cursor.lastrowid
            
            enrollment = cls(member_id, class_id, datetime.now().strftime('%Y-%m-%d'))
            enrollment.id = enrollment_id
            return enrollment
        finally:
            conn.close()

    @classmethod
    def get_by_class_id(cls, class_id):
        """Get all enrollments for a class"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT mc.*, m.FirstName || ' ' || m.LastName as MemberName
                FROM MemberClass mc
                JOIN Member m ON mc.MemberID = m.MemberID
                WHERE mc.ClassID = ?
                ORDER BY mc.EnrollmentDate
            ''', (class_id,)).fetchall()
            enrollments = []
            for row in rows:
                enrollment = cls(row['MemberID'], row['ClassID'], row['EnrollmentDate'])
                enrollment.id = row['MemberClassID']
                enrollment.MemberName = row['MemberName']
                enrollments.append(enrollment)
            return enrollments
        finally:
            conn.close()

    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all enrollments for a member"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT mc.*, fc.ClassName
                FROM MemberClass mc
                JOIN FitnessClass fc ON mc.ClassID = fc.ClassID
                WHERE mc.MemberID = ?
                ORDER BY mc.EnrollmentDate DESC
            ''', (member_id,)).fetchall()
            enrollments = []
            for row in rows:
                enrollment = cls(row['MemberID'], row['ClassID'], row['EnrollmentDate'])
                enrollment.id = row['MemberClassID']
                enrollment.ClassName = row['ClassName']
                enrollments.append(enrollment)
            return enrollments
        finally:
            conn.close()

class Locker:
    def __init__(self, location, size, status='Available'):
        self.location = location
        self.size = size
        self.status = status
        self.id = None
        
    # Properties to match template expectations
    @property
    def LockerID(self):
        return self.id
    
    @property
    def Location(self):
        return self.location
        
    @property
    def Size(self):
        return self.size
        
    @property
    def Status(self):
        return self.status

    @classmethod
    def create(cls, location, size, status='Available'):
        """Create a new locker"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Locker (Location, Size, Status) VALUES (?, ?, ?)',
                (location, size, status)
            )
            conn.commit()
            locker_id = cursor.lastrowid
            
            locker = cls(location, size, status)
            locker.id = locker_id
            return locker
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all lockers"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Locker ORDER BY Location').fetchall()
            lockers = []
            for row in rows:
                locker = cls(row['Location'], row['Size'], row['Status'])
                locker.id = row['LockerID']
                lockers.append(locker)
            return lockers
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, locker_id):
        """Get locker by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM Locker WHERE LockerID = ?', (locker_id,)).fetchone()
            if row:
                locker = cls(row['Location'], row['Size'], row['Status'])
                locker.id = row['LockerID']
                return locker
            return None
        finally:
            conn.close()

    def update(self):
        """Update locker in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE Locker SET Location=?, Size=?, Status=? WHERE LockerID=?',
                (self.location, self.size, self.status, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete locker from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM Locker WHERE LockerID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

class EquipmentCare:
    def __init__(self, equipment_id, last_service_date, next_service_date, description=None):
        self.equipment_id = equipment_id
        self.last_service_date = last_service_date
        self.next_service_date = next_service_date
        self.description = description
        self.id = None
        
    # Properties to match template expectations
    @property
    def CareID(self):
        return self.id
    
    @property
    def EquipmentID(self):
        return self.equipment_id
        
    @property
    def LastServiceDate(self):
        return self.last_service_date
        
    @property
    def NextServiceDate(self):
        return self.next_service_date
        
    @property
    def Description(self):
        return self.description

    @classmethod
    def create(cls, equipment_id, last_service_date, next_service_date, description=None):
        """Create a new equipment care record"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO EquipmentCare (EquipmentID, LastServiceDate, NextServiceDate, Description) VALUES (?, ?, ?, ?)',
                (equipment_id, last_service_date, next_service_date, description)
            )
            conn.commit()
            care_id = cursor.lastrowid
            
            care = cls(equipment_id, last_service_date, next_service_date, description)
            care.id = care_id
            return care
        finally:
            conn.close()

    @classmethod
    def get_by_equipment_id(cls, equipment_id):
        """Get all care records for equipment"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM EquipmentCare WHERE EquipmentID = ? ORDER BY NextServiceDate DESC', (equipment_id,)).fetchall()
            care_records = []
            for row in rows:
                care = cls(row['EquipmentID'], row['LastServiceDate'], row['NextServiceDate'], row['Description'])
                care.id = row['CareID']
                care_records.append(care)
            return care_records
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all equipment care records with equipment info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT ec.*, e.Name as EquipmentName
                FROM EquipmentCare ec
                JOIN Equipment e ON ec.EquipmentID = e.EquipmentID
                ORDER BY ec.NextServiceDate
            ''').fetchall()
            care_records = []
            for row in rows:
                care = cls(row['EquipmentID'], row['LastServiceDate'], row['NextServiceDate'], row['Description'])
                care.id = row['CareID']
                care.EquipmentName = row['EquipmentName']
                care_records.append(care)
            return care_records
        finally:
            conn.close()

class GroupFitnessTrainer:
    def __init__(self, trainer_id, specialization):
        self.trainer_id = trainer_id
        self.specialization = specialization
        self.id = None
        
    # Properties to match template expectations
    @property
    def GroupTrainerID(self):
        return self.id
    
    @property
    def TrainerID(self):
        return self.trainer_id
        
    @property
    def Specialization(self):
        return self.specialization

    @classmethod
    def create(cls, trainer_id, specialization):
        """Create a new group fitness trainer record"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO GroupFitnessTrainer (TrainerID, Specialization) VALUES (?, ?)',
                (trainer_id, specialization)
            )
            conn.commit()
            group_trainer_id = cursor.lastrowid
            
            group_trainer = cls(trainer_id, specialization)
            group_trainer.id = group_trainer_id
            return group_trainer
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all group fitness trainers with trainer info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT gft.*, t.FirstName || ' ' || t.LastName as TrainerName
                FROM GroupFitnessTrainer gft
                JOIN Trainer t ON gft.TrainerID = t.TrainerID
                ORDER BY t.FirstName, t.LastName
            ''').fetchall()
            group_trainers = []
            for row in rows:
                trainer = cls(row['TrainerID'], row['Specialization'])
                trainer.id = row['GroupTrainerID']
                trainer.TrainerName = row['TrainerName']
                group_trainers.append(trainer)
            return group_trainers
        finally:
            conn.close()

class PersonalTrainer:
    def __init__(self, trainer_id, max_clients):
        self.trainer_id = trainer_id
        self.max_clients = max_clients
        self.id = None
        
    # Properties to match template expectations
    @property
    def PersonalTrainerID(self):
        return self.id
    
    @property
    def TrainerID(self):
        return self.trainer_id
        
    @property
    def MaxClients(self):
        return self.max_clients

    @classmethod
    def create(cls, trainer_id, max_clients):
        """Create a new personal trainer record"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO PersonalTrainer (TrainerID, MaxClients) VALUES (?, ?)',
                (trainer_id, max_clients)
            )
            conn.commit()
            personal_trainer_id = cursor.lastrowid
            
            personal_trainer = cls(trainer_id, max_clients)
            personal_trainer.id = personal_trainer_id
            return personal_trainer
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all personal trainers with trainer info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT pt.*, t.FirstName || ' ' || t.LastName as TrainerName
                FROM PersonalTrainer pt
                JOIN Trainer t ON pt.TrainerID = t.TrainerID
                ORDER BY t.FirstName, t.LastName
            ''').fetchall()
            personal_trainers = []
            for row in rows:
                trainer = cls(row['TrainerID'], row['MaxClients'])
                trainer.id = row['PersonalTrainerID']
                trainer.TrainerName = row['TrainerName']
                personal_trainers.append(trainer)
            return personal_trainers
        finally:
            conn.close()

class WorkoutSession:
    def __init__(self, member_id, trainer_id=None, session_date=None, duration=None, session_type=None):
        self.member_id = member_id
        self.trainer_id = trainer_id
        self.session_date = session_date
        self.duration = duration
        self.session_type = session_type
        self.id = None
        
    # Properties to match template expectations
    @property
    def SessionID(self):
        return self.id
    
    @property
    def MemberID(self):
        return self.member_id
        
    @property
    def TrainerID(self):
        return self.trainer_id
        
    @property
    def SessionDate(self):
        return self.session_date
        
    @property
    def Duration(self):
        return self.duration
        
    @property
    def SessionType(self):
        return self.session_type

    @classmethod
    def create(cls, member_id, trainer_id=None, session_date=None, duration=None, session_type=None):
        """Create a new workout session in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO WorkoutSession (MemberID, TrainerID, SessionDate, Duration, SessionType) VALUES (?, ?, ?, ?, ?)',
                (member_id, trainer_id, session_date, duration, session_type)
            )
            conn.commit()
            session_id = cursor.lastrowid
            
            session = cls(member_id, trainer_id, session_date, duration, session_type)
            session.id = session_id
            return session
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, session_id):
        """Get workout session by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM WorkoutSession WHERE SessionID = ?', (session_id,)).fetchone()
            if row:
                session = cls(row['MemberID'], row['TrainerID'], row['SessionDate'], row['Duration'], row['SessionType'])
                session.id = row['SessionID']
                return session
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all workout sessions with member and trainer info"""
        conn = get_db_connection()
        try:
            rows = conn.execute('''
                SELECT ws.*, 
                       m.FirstName || ' ' || m.LastName as MemberName,
                       t.FirstName || ' ' || t.LastName as TrainerName
                FROM WorkoutSession ws
                JOIN Member m ON ws.MemberID = m.MemberID
                LEFT JOIN Trainer t ON ws.TrainerID = t.TrainerID
                ORDER BY ws.SessionDate DESC, ws.SessionID DESC
            ''').fetchall()
            sessions = []
            for row in rows:
                session = cls(row['MemberID'], row['TrainerID'], row['SessionDate'], row['Duration'], row['SessionType'])
                session.id = row['SessionID']
                session.MemberName = row['MemberName']
                session.TrainerName = row['TrainerName']
                sessions.append(session)
            return sessions
        finally:
            conn.close()

    def update(self):
        """Update workout session in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE WorkoutSession SET MemberID=?, TrainerID=?, SessionDate=?, Duration=?, SessionType=? WHERE SessionID=?',
                (self.member_id, self.trainer_id, self.session_date, self.duration, self.session_type, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete workout session from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM WorkoutSession WHERE SessionID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()

class Promotion:
    def __init__(self, promotion_name, discount_percentage=None, fixed_discount=None, start_date=None, end_date=None, is_active='Y'):
        self.promotion_name = promotion_name
        self.discount_percentage = discount_percentage
        self.fixed_discount = fixed_discount
        self.start_date = start_date
        self.end_date = end_date
        self.is_active = is_active
        self.id = None
        
    # Properties to match template expectations
    @property
    def PromotionID(self):
        return self.id
    
    @property
    def PromotionName(self):
        return self.promotion_name
        
    @property
    def DiscountPercentage(self):
        return self.discount_percentage
        
    @property
    def FixedDiscount(self):
        return self.fixed_discount
        
    @property
    def StartDate(self):
        return self.start_date
        
    @property
    def EndDate(self):
        return self.end_date
        
    @property
    def IsActive(self):
        return self.is_active

    @classmethod
    def create(cls, promotion_name, discount_percentage=None, fixed_discount=None, start_date=None, end_date=None, is_active='Y'):
        """Create a new promotion in the database"""
        conn = get_db_connection()
        try:
            cursor = conn.execute(
                'INSERT INTO Promotion (PromotionName, DiscountPercentage, FixedDiscount, StartDate, EndDate, IsActive) VALUES (?, ?, ?, ?, ?, ?)',
                (promotion_name, discount_percentage, fixed_discount, start_date, end_date, is_active)
            )
            conn.commit()
            promotion_id = cursor.lastrowid
            
            promotion = cls(promotion_name, discount_percentage, fixed_discount, start_date, end_date, is_active)
            promotion.id = promotion_id
            return promotion
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, promotion_id):
        """Get promotion by ID"""
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM Promotion WHERE PromotionID = ?', (promotion_id,)).fetchone()
            if row:
                promotion = cls(row['PromotionName'], row['DiscountPercentage'], row['FixedDiscount'], 
                              row['StartDate'], row['EndDate'], row['IsActive'])
                promotion.id = row['PromotionID']
                return promotion
            return None
        finally:
            conn.close()

    @classmethod
    def get_all(cls):
        """Get all promotions"""
        conn = get_db_connection()
        try:
            rows = conn.execute('SELECT * FROM Promotion ORDER BY StartDate DESC').fetchall()
            promotions = []
            for row in rows:
                promotion = cls(row['PromotionName'], row['DiscountPercentage'], row['FixedDiscount'],
                              row['StartDate'], row['EndDate'], row['IsActive'])
                promotion.id = row['PromotionID']
                promotions.append(promotion)
            return promotions
        finally:
            conn.close()

    def update(self):
        """Update promotion in database"""
        conn = get_db_connection()
        try:
            conn.execute(
                'UPDATE Promotion SET PromotionName=?, DiscountPercentage=?, FixedDiscount=?, StartDate=?, EndDate=?, IsActive=? WHERE PromotionID=?',
                (self.promotion_name, self.discount_percentage, self.fixed_discount, self.start_date, self.end_date, self.is_active, self.id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self):
        """Delete promotion from database"""
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM Promotion WHERE PromotionID = ?', (self.id,))
            conn.commit()
        finally:
            conn.close()
