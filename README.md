# Gym Management System

A comprehensive web-based gym management system built with Flask, Bootstrap, and SQLite. This application integrates the existing Python class structure with a modern, responsive web interface.

## Features

- **Dashboard**: Overview of key metrics and quick actions
- **Member Management**: Add, view, and manage gym members
- **Trainer Management**: Manage personal and group fitness trainers
- **Class Management**: Schedule and manage fitness classes
- **Equipment Tracking**: Monitor gym equipment and maintenance status
- **Payment Tracking**: View payment history and records
- **Attendance Monitoring**: Track member check-ins and check-outs

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Icons**: Font Awesome 6

## Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Access the Application**:
   Open your browser and navigate to `http://localhost:5000`

## Project Structure

```
gym-management-system/
├── app.py                 # Main Flask application
├── project.py            # Original Python classes
├── db.sql                # Original database schema
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── members.html
│   ├── add_member.html
│   ├── trainers.html
│   ├── add_trainer.html
│   ├── classes.html
│   ├── add_class.html
│   ├── equipment.html
│   ├── add_equipment.html
│   ├── payments.html
│   └── attendance.html
└── static/
    ├── css/
    │   └── style.css     # Custom styles
    └── js/
        └── main.js       # JavaScript functionality
```

## Database

The application automatically creates a SQLite database (`gym.db`) with sample data on first run. The database includes:

- Members and membership plans
- Trainers (personal and group)
- Fitness classes
- Equipment and maintenance records
- Payment history
- Attendance tracking

## Key Features

### Responsive Design
- Mobile-first approach using Bootstrap 5
- Responsive navigation and tables
- Touch-friendly interface

### Interactive Elements
- Modal dialogs for detailed views
- Form validation
- Auto-hiding alerts
- Loading states for buttons

### Data Management
- CRUD operations for all entities
- Relationship management between tables
- Sample data for testing

## API Endpoints

- `GET /api/member/<id>` - Get member details

## Usage

1. **Dashboard**: View system overview and quick metrics
2. **Add Members**: Register new gym members with membership plans
3. **Manage Trainers**: Add personal and group fitness trainers
4. **Schedule Classes**: Create fitness classes and assign trainers
5. **Track Equipment**: Monitor equipment status and maintenance
6. **View Reports**: Check payments and attendance records

## Development

The application integrates the existing `project.py` class structure with a web interface, maintaining the original business logic while providing a user-friendly interface.

## License

This project is for educational and demonstration purposes.
