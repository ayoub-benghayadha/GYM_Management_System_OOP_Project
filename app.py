from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os
from datetime import datetime
from models import Member, Trainer, FitnessClass, Equipment, MembershipPlan, WorkoutSession, Promotion

app = Flask(__name__)
app.secret_key = 'gym_management_secret_key'

# Database connection
def get_db_connection():
    conn = sqlite3.connect('gym.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize SQLite database from SQL file"""
    conn = get_db_connection()
    
    # Read and execute the SQL file
    with open('db_sqlite.sql', 'r') as sql_file:
        sql_script = sql_file.read()
        conn.executescript(sql_script)
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Dashboard with key metrics"""
    conn = get_db_connection()
    
    # Get key metrics
    total_members = conn.execute('SELECT COUNT(*) as count FROM Member').fetchone()['count']
    total_trainers = conn.execute('SELECT COUNT(*) as count FROM Trainer').fetchone()['count']
    total_classes = conn.execute('SELECT COUNT(*) as count FROM FitnessClass').fetchone()['count']
    equipment_maintenance = conn.execute('SELECT COUNT(*) as count FROM Equipment WHERE Status = "Maintenance"').fetchone()['count']
    
    # Recent members
    recent_members = conn.execute('''
        SELECT FirstName, LastName, Email, JoinDate 
        FROM Member 
        ORDER BY JoinDate DESC 
        LIMIT 5
    ''').fetchall()
    
    # Upcoming classes
    upcoming_classes = conn.execute('''
        SELECT fc.ClassName, fc.Schedule, fc.RoomNumber, 
               t.FirstName || ' ' || t.LastName as TrainerName
        FROM FitnessClass fc
        JOIN Trainer t ON fc.TrainerID = t.TrainerID
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                         total_members=total_members,
                         total_trainers=total_trainers,
                         total_classes=total_classes,
                         equipment_maintenance=equipment_maintenance,
                         recent_members=recent_members,
                         upcoming_classes=upcoming_classes)

@app.route('/members')
def members():
    """View all members"""
    members = Member.get_all()
    return render_template('members.html', members=members)

@app.route('/members/add', methods=['GET', 'POST'])
def add_member():
    """Add new member using OOP"""
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone_number', '').strip()
        gender = request.form.get('gender', '')
        dob = request.form.get('date_of_birth', '')
        membership_id = request.form.get('membership_id', '')
        
        # Basic validation
        if not first_name:
            flash('First name is required', 'error')
            return redirect(url_for('add_member'))
        if not last_name:
            flash('Last name is required', 'error')
            return redirect(url_for('add_member'))
        if not email:
            flash('Email is required', 'error')
            return redirect(url_for('add_member'))
        if not dob:
            flash('Date of birth is required', 'error')
            return redirect(url_for('add_member'))
        
        # Handle membership ID
        if membership_id == '' or membership_id == 'none':
            membership_id = None
        else:
            try:
                membership_id = int(membership_id)
            except:
                membership_id = None
        
        try:
            # Create member using OOP
            member = Member.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone,
                gender=gender,
                date_birth=dob,
                membership_id=membership_id,
                join_date=datetime.now().strftime('%Y-%m-%d')
            )
            flash('Member added successfully!', 'success')
            return redirect(url_for('members'))
        except Exception as e:
            print(f"Error adding member: {str(e)}")  # Debug logging
            flash(f'Error adding member: {str(e)}', 'error')
            return redirect(url_for('add_member'))
    
    # GET request - show form
    membership_plans = MembershipPlan.get_all()
    return render_template('add_member.html', membership_plans=membership_plans)

@app.route('/trainers')
def trainers():
    """View all trainers using OOP"""
    trainers = Trainer.get_all()
    return render_template('trainers.html', trainers=trainers)

@app.route('/trainers/add', methods=['GET', 'POST'])
def add_trainer():
    """Add new trainer using OOP"""
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone_number', '').strip()
        specialty = request.form.get('specialty', '').strip()
        trainer_type = request.form.get('trainer_type', '')
        max_clients = request.form.get('max_clients', '')
        
        # Basic validation
        if not first_name:
            flash('First name is required', 'error')
            return redirect(url_for('add_trainer'))
        if not last_name:
            flash('Last name is required', 'error')
            return redirect(url_for('add_trainer'))
        if not email:
            flash('Email is required', 'error')
            return redirect(url_for('add_trainer'))
        if not trainer_type:
            flash('Trainer type is required', 'error')
            return redirect(url_for('add_trainer'))
        
        # Handle max clients
        if max_clients == '' or trainer_type != 'Personal':
            max_clients = None
        else:
            try:
                max_clients = int(max_clients)
            except:
                max_clients = None
        
        # Create trainer using OOP
        try:
            trainer = Trainer.create(
                first_name=first_name,
                last_name=last_name,
                specialty=specialty or None,
                phone_number=phone or None,
                email=email,
                trainer_type=trainer_type,
                max_clients=max_clients
            )
            flash(f'Trainer {first_name} {last_name} added successfully!', 'success')
            return redirect(url_for('trainers'))
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_trainer'))
    
    return render_template('add_trainer.html')

@app.route('/trainers/edit/<int:trainer_id>', methods=['GET', 'POST'])
def edit_trainer(trainer_id):
    """Edit trainer using OOP"""
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone_number', '').strip()
        specialty = request.form.get('specialty', '').strip()
        trainer_type = request.form.get('trainer_type', '')
        max_clients = request.form.get('max_clients', '')
        
        # Basic validation
        if not first_name:
            flash('First name is required', 'error')
            return redirect(url_for('edit_trainer', trainer_id=trainer_id))
        if not last_name:
            flash('Last name is required', 'error')
            return redirect(url_for('edit_trainer', trainer_id=trainer_id))
        if not email:
            flash('Email is required', 'error')
            return redirect(url_for('edit_trainer', trainer_id=trainer_id))
        if not trainer_type:
            flash('Trainer type is required', 'error')
            return redirect(url_for('edit_trainer', trainer_id=trainer_id))
        
        # Handle max clients
        if max_clients == '' or trainer_type != 'Personal':
            max_clients = None
        else:
            try:
                max_clients = int(max_clients)
            except:
                max_clients = None
        
        # Update trainer using OOP
        try:
            trainer = Trainer.get_by_id(trainer_id)
            if not trainer:
                flash('Trainer not found', 'error')
                return redirect(url_for('trainers'))
            
            # Update trainer attributes
            trainer.first_name = first_name
            trainer.last_name = last_name
            trainer.specialty = specialty or None
            trainer.phone = phone or None
            trainer.email = email
            trainer.trainer_type = trainer_type
            trainer.max_clients = max_clients
            trainer.update()
            flash(f'Trainer {first_name} {last_name} updated successfully!', 'success')
            return redirect(url_for('trainers'))
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('edit_trainer', trainer_id=trainer_id))
    
    # GET request - show form with current data
    trainer = Trainer.get_by_id(trainer_id)
    if not trainer:
        flash('Trainer not found', 'error')
        return redirect(url_for('trainers'))
    
    return render_template('edit_trainer.html', trainer=trainer)

@app.route('/trainers/delete/<int:trainer_id>', methods=['POST'])
def delete_trainer(trainer_id):
    """Delete trainer using OOP"""
    try:
        trainer = Trainer.get_by_id(trainer_id)
        if not trainer:
            flash('Trainer not found', 'error')
        else:
            trainer_name = f"{trainer.first_name} {trainer.last_name}"
            trainer.delete()
            flash(f'Trainer {trainer_name} deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting trainer: {str(e)}', 'error')
    
    return redirect(url_for('trainers'))

@app.route('/classes')
def classes():
    """View all fitness classes using OOP"""
    classes = FitnessClass.get_all()
    return render_template('classes.html', classes=classes)

@app.route('/classes/add', methods=['GET', 'POST'])
def add_class():
    """Add new fitness class using OOP"""
    if request.method == 'POST':
        # Get form data
        class_name = request.form.get('class_name', '').strip()
        trainer_id = request.form.get('trainer_id', '')
        schedule = request.form.get('schedule', '').strip()
        room_number = request.form.get('room_number', '').strip()
        max_capacity = request.form.get('max_capacity', '')
        
        # Basic validation
        if not class_name:
            flash('Class name is required', 'error')
            return redirect(url_for('add_class'))
        if not max_capacity:
            flash('Max capacity is required', 'error')
            return redirect(url_for('add_class'))
        
        # Handle trainer ID
        if trainer_id == '' or trainer_id == 'none':
            trainer_id = None
        else:
            try:
                trainer_id = int(trainer_id)
            except:
                trainer_id = None
        
        # Handle max capacity
        try:
            max_capacity = int(max_capacity)
        except:
            flash('Max capacity must be a valid number', 'error')
            return redirect(url_for('add_class'))
        
        # Create class using OOP
        try:
            fitness_class = FitnessClass.create(
                class_name=class_name,
                trainer_id=trainer_id,
                schedule=schedule or None,
                room_number=room_number or None,
                max_capacity=max_capacity
            )
            flash(f'Class {class_name} added successfully!', 'success')
            return redirect(url_for('classes'))
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_class'))
    
    # GET request - show form
    trainers = Trainer.get_all()
    return render_template('add_class.html', trainers=trainers)

@app.route('/classes/edit/<int:class_id>', methods=['GET', 'POST'])
def edit_class(class_id):
    """Edit fitness class using OOP"""
    if request.method == 'POST':
        # Get form data
        class_name = request.form.get('class_name', '').strip()
        trainer_id = request.form.get('trainer_id', '')
        schedule = request.form.get('schedule', '').strip()
        room_number = request.form.get('room_number', '').strip()
        max_capacity = request.form.get('max_capacity', '')
        
        # Basic validation
        if not class_name:
            flash('Class name is required', 'error')
            return redirect(url_for('edit_class', class_id=class_id))
        if not max_capacity:
            flash('Max capacity is required', 'error')
            return redirect(url_for('edit_class', class_id=class_id))
        
        # Handle trainer ID
        if trainer_id == '' or trainer_id == 'none':
            trainer_id = None
        else:
            try:
                trainer_id = int(trainer_id)
            except:
                trainer_id = None
        
        # Handle max capacity
        try:
            max_capacity = int(max_capacity)
        except:
            flash('Max capacity must be a valid number', 'error')
            return redirect(url_for('edit_class', class_id=class_id))
        
        # Update class using OOP
        try:
            fitness_class = FitnessClass.get_by_id(class_id)
            if not fitness_class:
                flash('Class not found', 'error')
                return redirect(url_for('classes'))
            
            # Update fitness class attributes
            fitness_class.class_name = class_name
            fitness_class.trainer_id = trainer_id
            fitness_class.schedule = schedule or None
            fitness_class.room_number = room_number or None
            fitness_class.max_capacity = max_capacity
            fitness_class.update()
            flash(f'Class {class_name} updated successfully!', 'success')
            return redirect(url_for('classes'))
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('edit_class', class_id=class_id))
    
    # GET request - show form with current data
    fitness_class = FitnessClass.get_by_id(class_id)
    if not fitness_class:
        flash('Class not found', 'error')
        return redirect(url_for('classes'))
    
    trainers = Trainer.get_all()
    return render_template('edit_class.html', fitness_class=fitness_class, trainers=trainers)

@app.route('/classes/delete/<int:class_id>', methods=['POST'])
def delete_class(class_id):
    """Delete fitness class using OOP"""
    try:
        fitness_class = FitnessClass.get_by_id(class_id)
        if not fitness_class:
            flash('Class not found', 'error')
        else:
            class_name = fitness_class.class_name
            fitness_class.delete()
            flash(f'Class {class_name} deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting class: {str(e)}', 'error')
    
    return redirect(url_for('classes'))

@app.route('/equipment')
def equipment():
    """View all equipment using OOP"""
    equipment = Equipment.get_all()
    return render_template('equipment.html', equipment=equipment)

@app.route('/equipment/add', methods=['GET', 'POST'])
def add_equipment():
    """Add new equipment using OOP"""
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        purchase_date = request.form.get('purchase_date', '')
        status = request.form.get('status', '')
        
        # Basic validation
        if not name:
            flash('Equipment name is required', 'error')
            return redirect(url_for('add_equipment'))
        if not status:
            flash('Status is required', 'error')
            return redirect(url_for('add_equipment'))
        
        # Handle purchase date
        if purchase_date == '':
            purchase_date = None
        
        # Create equipment using OOP
        try:
            equipment = Equipment.create(
                name=name,
                category=category or None,
                purchase_date=purchase_date,
                status=status
            )
            flash(f'Equipment {name} added successfully!', 'success')
            return redirect(url_for('equipment'))
            
        except Exception as e:
            print(f"Error adding equipment: {str(e)}")  # Debug logging
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_equipment'))
    
    return render_template('add_equipment.html')

@app.route('/equipment/edit/<int:equipment_id>', methods=['GET', 'POST'])
def edit_equipment(equipment_id):
    """Edit equipment using OOP"""
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        purchase_date = request.form.get('purchase_date', '')
        status = request.form.get('status', '')
        
        # Basic validation
        if not name:
            flash('Equipment name is required', 'error')
            return redirect(url_for('edit_equipment', equipment_id=equipment_id))
        if not status:
            flash('Status is required', 'error')
            return redirect(url_for('edit_equipment', equipment_id=equipment_id))
        
        # Handle purchase date
        if purchase_date == '':
            purchase_date = None
        
        # Update equipment using OOP
        try:
            equipment_item = Equipment.get_by_id(equipment_id)
            if not equipment_item:
                flash('Equipment not found', 'error')
                return redirect(url_for('equipment'))
            
            # Update equipment attributes
            equipment_item.name = name
            equipment_item.category = category or None
            equipment_item.purchase_date = purchase_date
            equipment_item.status = status
            equipment_item.update()
            flash(f'Equipment {name} updated successfully!', 'success')
            return redirect(url_for('equipment'))
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('edit_equipment', equipment_id=equipment_id))
    
    # GET request - show form with current data
    equipment_item = Equipment.get_by_id(equipment_id)
    if not equipment_item:
        flash('Equipment not found', 'error')
        return redirect(url_for('equipment'))
    
    return render_template('edit_equipment.html', equipment=equipment_item)

@app.route('/equipment/delete/<int:equipment_id>', methods=['POST'])
def delete_equipment(equipment_id):
    """Delete equipment using OOP"""
    try:
        equipment_item = Equipment.get_by_id(equipment_id)
        if not equipment_item:
            flash('Equipment not found', 'error')
        else:
            equipment_name = equipment_item.name
            equipment_item.delete()
            flash(f'Equipment {equipment_name} deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting equipment: {str(e)}', 'error')
    
    return redirect(url_for('equipment'))

@app.route('/payments')
def payments():
    """View all payments"""
    conn = get_db_connection()
    payments = conn.execute('''
        SELECT p.*, m.FirstName || ' ' || m.LastName as MemberName
        FROM Payment p
        JOIN Member m ON p.MemberID = m.MemberID
        ORDER BY p.PaymentDate DESC
    ''').fetchall()
    conn.close()
    return render_template('payments.html', payments=payments)

@app.route('/attendance')
def attendance():
    """View attendance records"""
    conn = get_db_connection()
    attendance = conn.execute('''
        SELECT a.*, m.FirstName || ' ' || m.LastName as MemberName
        FROM Attendance a
        JOIN Member m ON a.MemberID = m.MemberID
        ORDER BY a.AttendanceDate DESC, a.CheckInTime DESC
        LIMIT 50
    ''').fetchall()
    conn.close()
    return render_template('attendance.html', attendance=attendance)

# Delete and Edit Routes for Members
@app.route('/members/edit/<int:member_id>', methods=['GET', 'POST'])
def edit_member(member_id):
    """Edit existing member using OOP"""
    if request.method == 'POST':
        try:
            membership_id = request.form.get('membership_id')
            if membership_id == '' or membership_id == 'None':
                membership_id = None
            else:
                membership_id = int(membership_id) if membership_id else None
            
            # Get member and update using OOP
            member = Member.get_by_id(member_id)
            if not member:
                flash('Member not found!', 'error')
                return redirect(url_for('members'))
            
            # Update member attributes
            member.first_name = request.form['first_name']
            member.last_name = request.form['last_name']
            member.gender = request.form['gender'] if request.form['gender'] else None
            member.date_birth = request.form['date_of_birth']
            member.phone = request.form['phone_number'] if request.form['phone_number'] else None
            member.email = request.form['email']
            member.membership_id = membership_id
            member.update()
            flash('Member updated successfully!', 'success')
            return redirect(url_for('members'))
        except Exception as e:
            flash(f'Error updating member: {str(e)}', 'error')
    
    # GET request - show form with current data
    member = Member.get_by_id(member_id)
    if not member:
        flash('Member not found!', 'error')
        return redirect(url_for('members'))
    
    membership_plans = MembershipPlan.get_all()
    return render_template('edit_member.html', member=member, membership_plans=membership_plans)

@app.route('/members/delete/<int:member_id>', methods=['POST'])
def delete_member(member_id):
    """Delete member using OOP"""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            flash('Member not found!', 'error')
        else:
            member.delete()
            flash('Member deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting member: {str(e)}', 'error')
    return redirect(url_for('members'))


@app.route('/api/member/<int:member_id>')
def api_member(member_id):
    """API endpoint to get member details"""
    conn = get_db_connection()
    member = conn.execute('''
        SELECT m.*, mp.PlanName, mp.Price
        FROM Member m
        LEFT JOIN MembershipPlan mp ON m.MembershipID = mp.MembershipID
        WHERE m.MemberID = ?
    ''', (member_id,)).fetchone()
    conn.close()
    
    if member:
        return jsonify(dict(member))
    return jsonify({'error': 'Member not found'}), 404

# Workout Sessions Routes
@app.route('/sessions')
def sessions():
    """View all workout sessions using OOP"""
    sessions = WorkoutSession.get_all()
    return render_template('sessions.html', sessions=sessions)

@app.route('/sessions/add', methods=['GET', 'POST'])
def add_session():
    """Add new workout session"""
    if request.method == 'POST':
        member_id = request.form.get('member_id')
        trainer_id = request.form.get('trainer_id')
        session_date = request.form.get('session_date')
        duration = request.form.get('duration')
        session_type = request.form.get('session_type', '').strip()
        
        # Basic validation
        if not member_id:
            flash('Member is required', 'error')
            return redirect(url_for('add_session'))
        if not duration:
            flash('Duration is required', 'error')
            return redirect(url_for('add_session'))
        
        # Handle trainer ID
        if trainer_id == '' or trainer_id == 'none':
            trainer_id = None
        else:
            try:
                trainer_id = int(trainer_id)
            except:
                trainer_id = None
        
        # Handle duration
        try:
            duration = int(duration)
        except:
            flash('Duration must be a valid number', 'error')
            return redirect(url_for('add_session'))
        
        # Create session using OOP
        try:
            session = WorkoutSession.create(
                member_id=int(member_id),
                trainer_id=trainer_id,
                session_date=session_date or None,
                duration=duration,
                session_type=session_type or None
            )
            flash('Workout session added successfully!', 'success')
            return redirect(url_for('sessions'))
            
        except Exception as e:
            print(f"Error adding session: {str(e)}")  # Debug logging
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_session'))
    
    # GET request - show form
    members = Member.get_all()
    trainers = Trainer.get_all()
    return render_template('add_session.html', members=members, trainers=trainers)

@app.route('/sessions/edit/<int:session_id>', methods=['GET', 'POST'])
def edit_session(session_id):
    """Edit workout session"""
    if request.method == 'POST':
        member_id = request.form.get('member_id')
        trainer_id = request.form.get('trainer_id')
        session_date = request.form.get('session_date')
        duration = request.form.get('duration')
        session_type = request.form.get('session_type', '').strip()
        
        # Basic validation
        if not member_id:
            flash('Member is required', 'error')
            return redirect(url_for('edit_session', session_id=session_id))
        if not duration:
            flash('Duration is required', 'error')
            return redirect(url_for('edit_session', session_id=session_id))
        
        # Handle trainer ID
        if trainer_id == '' or trainer_id == 'none':
            trainer_id = None
        else:
            try:
                trainer_id = int(trainer_id)
            except:
                trainer_id = None
        
        # Handle duration
        try:
            duration = int(duration)
        except:
            flash('Duration must be a valid number', 'error')
            return redirect(url_for('edit_session', session_id=session_id))
        
        # Update session using OOP
        try:
            session = WorkoutSession.get_by_id(session_id)
            if not session:
                flash('Session not found', 'error')
                return redirect(url_for('sessions'))
            
            # Update session attributes
            session.member_id = int(member_id)
            session.trainer_id = trainer_id
            session.session_date = session_date or None
            session.duration = duration
            session.session_type = session_type or None
            session.update()
            
            flash('Workout session updated successfully!', 'success')
            return redirect(url_for('sessions'))
            
        except Exception as e:
            print(f"Error updating session: {str(e)}")  # Debug logging
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('edit_session', session_id=session_id))
    
    # GET request - show form with current data
    session = WorkoutSession.get_by_id(session_id)
    members = Member.get_all()
    trainers = Trainer.get_all()
    
    if not session:
        flash('Session not found', 'error')
        return redirect(url_for('sessions'))
    
    return render_template('edit_session.html', session=session, members=members, trainers=trainers)

@app.route('/sessions/delete/<int:session_id>', methods=['POST'])
def delete_session(session_id):
    """Delete workout session using OOP"""
    try:
        session = WorkoutSession.get_by_id(session_id)
        
        if not session:
            flash('Session not found', 'error')
        else:
            session.delete()
            flash('Workout session deleted successfully!', 'success')
        
    except Exception as e:
        print(f"Error deleting session: {str(e)}")  # Debug logging
        flash(f'Error deleting session: {str(e)}', 'error')
    
    return redirect(url_for('sessions'))

# Promotions Routes
@app.route('/promotions')
def promotions():
    """View all promotions using OOP"""
    promotions = Promotion.get_all()
    return render_template('promotions.html', promotions=promotions)

@app.route('/promotions/add', methods=['GET', 'POST'])
def add_promotion():
    """Add new promotion"""
    if request.method == 'POST':
        promotion_name = request.form.get('promotion_name', '').strip()
        discount_percentage = request.form.get('discount_percentage', '')
        fixed_discount = request.form.get('fixed_discount', '')
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        is_active = request.form.get('is_active', 'Y')
        
        # Basic validation
        if not promotion_name:
            flash('Promotion name is required', 'error')
            return redirect(url_for('add_promotion'))
        if not end_date:
            flash('End date is required', 'error')
            return redirect(url_for('add_promotion'))
        
        # Handle discount values
        if discount_percentage and fixed_discount:
            flash('Please specify either percentage or fixed discount, not both', 'error')
            return redirect(url_for('add_promotion'))
        
        if not discount_percentage and not fixed_discount:
            flash('Please specify either percentage or fixed discount', 'error')
            return redirect(url_for('add_promotion'))
        
        # Convert discount values
        try:
            if discount_percentage:
                discount_percentage = float(discount_percentage)
                fixed_discount = None
            else:
                fixed_discount = float(fixed_discount)
                discount_percentage = None
        except:
            flash('Invalid discount value', 'error')
            return redirect(url_for('add_promotion'))
        
        # Create promotion using OOP
        try:
            promotion = Promotion.create(
                promotion_name=promotion_name,
                discount_percentage=discount_percentage,
                fixed_discount=fixed_discount,
                start_date=start_date or None,
                end_date=end_date,
                is_active=is_active
            )
            flash(f'Promotion {promotion_name} added successfully!', 'success')
            return redirect(url_for('promotions'))
            
        except Exception as e:
            print(f"Error adding promotion: {str(e)}")  # Debug logging
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_promotion'))
    
    return render_template('add_promotion.html')

@app.route('/promotions/edit/<int:promotion_id>', methods=['GET', 'POST'])
def edit_promotion(promotion_id):
    """Edit promotion"""
    if request.method == 'POST':
        promotion_name = request.form.get('promotion_name', '').strip()
        discount_percentage = request.form.get('discount_percentage', '')
        fixed_discount = request.form.get('fixed_discount', '')
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        is_active = request.form.get('is_active', 'Y')
        
        # Basic validation
        if not promotion_name:
            flash('Promotion name is required', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
        if not end_date:
            flash('End date is required', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
        
        # Handle discount values
        if discount_percentage and fixed_discount:
            flash('Please specify either percentage or fixed discount, not both', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
        
        if not discount_percentage and not fixed_discount:
            flash('Please specify either percentage or fixed discount', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
        
        # Convert discount values
        try:
            if discount_percentage:
                discount_percentage = float(discount_percentage)
                fixed_discount = None
            else:
                fixed_discount = float(fixed_discount)
                discount_percentage = None
        except:
            flash('Invalid discount value', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
        
        # Update promotion using OOP
        try:
            promotion = Promotion.get_by_id(promotion_id)
            if not promotion:
                flash('Promotion not found', 'error')
                return redirect(url_for('promotions'))
            
            # Update promotion attributes
            promotion.promotion_name = promotion_name
            promotion.discount_percentage = discount_percentage
            promotion.fixed_discount = fixed_discount
            promotion.start_date = start_date or None
            promotion.end_date = end_date
            promotion.is_active = is_active
            promotion.update()
            
            flash(f'Promotion {promotion_name} updated successfully!', 'success')
            return redirect(url_for('promotions'))
            
        except Exception as e:
            print(f"Error updating promotion: {str(e)}")  # Debug logging
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('edit_promotion', promotion_id=promotion_id))
    
    # GET request - show form with current data
    promotion = Promotion.get_by_id(promotion_id)
    
    if not promotion:
        flash('Promotion not found', 'error')
        return redirect(url_for('promotions'))
    
    return render_template('edit_promotion.html', promotion=promotion)

@app.route('/promotions/delete/<int:promotion_id>', methods=['POST'])
def delete_promotion(promotion_id):
    """Delete promotion using OOP"""
    try:
        promotion = Promotion.get_by_id(promotion_id)
        
        if not promotion:
            flash('Promotion not found', 'error')
        else:
            promotion_name = promotion.promotion_name
            promotion.delete()
            flash(f'Promotion {promotion_name} deleted successfully!', 'success')
        
    except Exception as e:
        print(f"Error deleting promotion: {str(e)}")  # Debug logging
        flash(f'Error deleting promotion: {str(e)}', 'error')
    
    return redirect(url_for('promotions'))

if __name__ == '__main__':
    if not os.path.exists('gym.db'):
        init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
