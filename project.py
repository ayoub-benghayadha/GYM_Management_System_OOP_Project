from datetime import datetime, date
from abc import ABC, abstractmethod

# Abstract Base Classes
class Person(ABC):
    def __init__(self, first_name, last_name, date_birth, gender, email, phone):
        self.id = self._generate_id()
        self.first_name = first_name
        self.last_name = last_name
        self.date_birth = date_birth
        self.gender = gender
        self.email = email
        self.phone = phone

    @abstractmethod
    def _generate_id(self):
        pass

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_age(self):
        today = date.today()
        return today.year - self.date_birth.year - ((today.month, today.day) < (self.date_birth.month, self.date_birth.day))

    def __str__(self):
        return f"{self.__class__.__name__}: {self.get_full_name()} (ID: {self.id})"

class Trainer(Person):
    _trainer_counter = 1000

    def __init__(self, first_name, last_name, date_birth, gender, email, phone):
        super().__init__(first_name, last_name, date_birth, gender, email, phone)

    def _generate_id(self):
        Trainer._trainer_counter += 1
        return f"T{Trainer._trainer_counter}"

    @abstractmethod
    def get_workload(self):
        pass

class Member(Person):
    _member_counter = 2000

    def __init__(self, first_name, last_name, date_birth, gender, email, phone):
        super().__init__(first_name, last_name, date_birth, gender, email, phone)
        self.memberships = []
        self.bookings = []
        self.enrollments = []
        self.personal_trainers = []

    def _generate_id(self):
        Member._member_counter += 1
        return f"M{Member._member_counter}"

    def add_membership(self, membership_plan):
        membership = Membership(self, membership_plan)
        self.memberships.append(membership)
        return membership

    def book_locker(self, locker, booking_date, start_time, end_time):
        booking = Booking(booking_date, start_time, end_time)
        booking.member = self
        booking.locker = locker
        self.bookings.append(booking)
        locker.bookings.append(booking)
        return booking

    def enroll_in_class(self, fitness_class):
        enrollment = Enrollment()
        enrollment.member = self
        enrollment.fitness_class = fitness_class
        self.enrollments.append(enrollment)
        fitness_class.enrollments.append(enrollment)
        return enrollment

    def assign_personal_trainer(self, trainer):
        if isinstance(trainer, PersonalTrainer):
            if trainer not in self.personal_trainers and len(self.personal_trainers) < trainer.max_clients_assigned:
                self.personal_trainers.append(trainer)
                trainer.assigned_members.append(self)

class MembershipPlan:
    _plan_counter = 3000

    def __init__(self, plan_name, start_date, end_date, price):
        self.plan_id = self._generate_id()
        self.plan_name = plan_name
        self.start_date = start_date
        self.end_date = end_date
        self.price = price
        self.memberships = []

    def _generate_id(self):
        MembershipPlan._plan_counter += 1
        return f"P{MembershipPlan._plan_counter}"

    def is_active(self):
        today = date.today()
        return self.start_date <= today <= self.end_date

    def __str__(self):
        return f"Plan: {self.plan_name} (${self.price})"

class Membership:
    def __init__(self, member, membership_plan):
        self.member = member
        self.membership_plan = membership_plan
        self.payments = []
        membership_plan.memberships.append(self)

    def make_payment(self, amount, payment_method, description=""):
        payment = Payment(amount, payment_method, description)
        payment.membership = self
        self.payments.append(payment)
        return payment

    def get_total_payments(self):
        return sum(payment.amount for payment in self.payments)

    def is_fully_paid(self):
        return self.get_total_payments() >= self.membership_plan.price

class Payment:
    _payment_counter = 4000

    def __init__(self, amount, payment_method, description=""):
        self.payment_id = self._generate_id()
        self.amount = amount
        self.payment_method = payment_method
        self.payment_date = datetime.now()
        self.description = description
        self.membership = None

    def _generate_id(self):
        Payment._payment_counter += 1
        return f"PAY{Payment._payment_counter}"

    def __str__(self):
        return f"Payment: ${self.amount} via {self.payment_method} on {self.payment_date.strftime('%Y-%m-%d')}"

class GroupFitnessTrainer(Trainer):
    def __init__(self, first_name, last_name, date_birth, gender, email, phone, specialization):
        super().__init__(first_name, last_name, date_birth, gender, email, phone)
        self.specialization = specialization
        self.fitness_classes = []

    def add_fitness_class(self, fitness_class):
        if fitness_class not in self.fitness_classes:
            self.fitness_classes.append(fitness_class)
            fitness_class.trainer = self

    def get_workload(self):
        return sum(fc.get_enrolled_count() for fc in self.fitness_classes)

class PersonalTrainer(Trainer):
    def __init__(self, first_name, last_name, date_birth, gender, email, phone, max_clients_assigned):
        super().__init__(first_name, last_name, date_birth, gender, email, phone)
        self.max_clients_assigned = max_clients_assigned
        self.assigned_members = []

    def can_take_more_clients(self):
        return len(self.assigned_members) < self.max_clients_assigned

    def get_available_slots(self):
        return self.max_clients_assigned - len(self.assigned_members)

    def get_workload(self):
        return len(self.assigned_members)

class FitnessClass:
    _class_counter = 5000

    def __init__(self, class_name, schedule, room_nb):
        self.class_id = self._generate_id()
        self.class_name = class_name
        self.schedule = schedule
        self.room_nb = room_nb
        self.trainer = None
        self.enrollments = []

    def _generate_id(self):
        FitnessClass._class_counter += 1
        return f"C{FitnessClass._class_counter}"

    def get_enrolled_count(self):
        return len(self.enrollments)

    def get_enrolled_members(self):
        return [enrollment.member for enrollment in self.enrollments]

    def __str__(self):
        return f"Class: {self.class_name} in Room {self.room_nb} ({self.schedule})"

class Enrollment:
    def __init__(self):
        self.member = None
        self.fitness_class = None
        self.enrollment_date = datetime.now()

    def __str__(self):
        if self.member and self.fitness_class:
            return f"Enrollment: {self.member.get_full_name()} in {self.fitness_class.class_name}"
        return "Enrollment: Incomplete"

class Equipment:
    _equipment_counter = 6000

    def __init__(self, name, category, purchase_date):
        self.equipment_id = self._generate_id()
        self.name = name
        self.category = category
        self.purchase_date = purchase_date
        self.equipment_care = []

    def _generate_id(self):
        Equipment._equipment_counter += 1
        return f"E{Equipment._equipment_counter}"

    def add_maintenance(self, last_service_date, next_service_date):
        care = EquipmentCare(last_service_date, next_service_date)
        care.equipment = self
        self.equipment_care.append(care)
        return care

    def needs_maintenance(self):
        if not self.equipment_care:
            return True
        latest_care = max(self.equipment_care, key=lambda c: c.next_service_date)
        return latest_care.next_service_date <= date.today()

    def __str__(self):
        return f"Equipment: {self.name} ({self.category})"

class EquipmentCare:
    _care_counter = 7000

    def __init__(self, last_service_date, next_service_date):
        self.care_id = self._generate_id()
        self.last_service_date = last_service_date
        self.next_service_date = next_service_date
        self.equipment = None

    def _generate_id(self):
        EquipmentCare._care_counter += 1
        return f"CARE{EquipmentCare._care_counter}"

    def is_overdue(self):
        return self.next_service_date < date.today()

    def days_until_service(self):
        return (self.next_service_date - date.today()).days

class Locker:
    _locker_counter = 8000

    def __init__(self, location, size):
        self.locker_id = self._generate_id()
        self.location = location
        self.size = size
        self.bookings = []

    def _generate_id(self):
        Locker._locker_counter += 1
        return f"L{Locker._locker_counter}"

    def is_available(self, booking_date, start_time, end_time):
        for booking in self.bookings:
            if (booking.booking_date == booking_date and 
                not (end_time <= booking.start_time or start_time >= booking.end_time)):
                return False
        return True

    def get_bookings_for_date(self, booking_date):
        return [booking for booking in self.bookings if booking.booking_date == booking_date]

    def __str__(self):
        return f"Locker: {self.location} ({self.size})"

class Booking:
    def __init__(self, booking_date, start_time, end_time):
        self.booking_date = booking_date
        self.start_time = start_time
        self.end_time = end_time
        self.member = None
        self.locker = None

    def get_duration(self):
        return (self.end_time - self.start_time).total_seconds() / 3600  # hours

    def __str__(self):
        if self.member and self.locker:
            return f"Booking: {self.member.get_full_name()} - {self.locker.location} on {self.booking_date}"
        return "Booking: Incomplete"

class GymDatabase:
    def __init__(self):
        self.members = []
        self.membership_plans = []
        self.trainers = []
        self.fitness_classes = []
        self.equipment = []
        self.lockers = []

    def add_member(self, member):
        self.members.append(member)

    def add_membership_plan(self, plan):
        self.membership_plans.append(plan)

    def add_trainer(self, trainer):
        self.trainers.append(trainer)

    def add_fitness_class(self, fitness_class):
        self.fitness_classes.append(fitness_class)

    def add_equipment(self, equipment):
        self.equipment.append(equipment)

    def add_locker(self, locker):
        self.lockers.append(locker)

    def find_member_by_id(self, member_id):
        for member in self.members:
            if member.id == member_id:
                return member
        return None

    def find_member_by_email(self, email):
        for member in self.members:
            if member.email == email:
                return member
        return None

    def get_active_memberships(self):
        active_memberships = []
        for member in self.members:
            for membership in member.memberships:
                if membership.membership_plan.is_active():
                    active_memberships.append(membership)
        return active_memberships

    def get_equipment_needing_maintenance(self):
        return [eq for eq in self.equipment if eq.needs_maintenance()]

    def get_available_lockers(self, booking_date, start_time, end_time):
        available_lockers = []
        for locker in self.lockers:
            if locker.is_available(booking_date, start_time, end_time):
                available_lockers.append(locker)
        return available_lockers

    def get_trainer_workload_report(self):
        report = {}
        for trainer in self.trainers:
            report[trainer.get_full_name()] = trainer.get_workload()
        return report

    def get_personal_trainers(self):
        return [trainer for trainer in self.trainers if isinstance(trainer, PersonalTrainer)]

    def get_group_fitness_trainers(self):
        return [trainer for trainer in self.trainers if isinstance(trainer, GroupFitnessTrainer)]
