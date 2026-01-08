# MasterManager - Project Management System

MasterManager is a web-based project management system built with Django that allows small teams to collaborate on projects, manage tasks, and share knowledge efficiently.

## Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture Overview](#architecture-overview)
- [Setup Instructions](#setup-instructions)
- [Usage Guide](#usage-guide)
- [Role-Based Permissions](#role-based-permissions)
- [Trade-offs & Assumptions](#trade-offs--assumptions)

## Features

- **User Authentication**: Secure registration, login, and account management
- **Role-Based Permissions**: Admin and Member roles with different privileges
- **Project Management**: Create, view, and manage projects with team members
- **Task Management**: Create tasks with title, description, status, priority, and due dates
- **Notes System**: Add notes to tasks for knowledge sharing and documentation
- **Collaboration**: Work together with team members on projects
- **Search & Filtering**: Comprehensive search functionality across projects, tasks, and notes
- **Activity Feed**: Real-time tracking of all user actions across the platform

## Tech Stack

### Backend
- **Django 5.0.6**: Python web framework for rapid development and clean design
- **SQLite**: Lightweight database for development (can be migrated to PostgreSQL for production)
- **Django ORM**: Object-Relational Mapping for database interactions
- **Django Template Engine**: Server-side rendering of HTML templates

### Frontend
- **HTML/CSS**: Standard markup and styling
- **JavaScript**: Minimal client-side interactions
- **CSS Grid/Flexbox**: Modern layout techniques for responsive design
- **Custom CSS**: Hand-crafted styling without external frameworks

### Authentication & Security
- **Django Authentication System**: Built-in user authentication
- **Custom Role-Based Access Control**: Extended Django's permission system
- **CSRF Protection**: Cross-Site Request Forgery protection
- **Form Validation**: Server-side validation of all inputs

### Development Tools
- **Django Management Commands**: Custom commands for administrative tasks
- **Django Debug Toolbar**: For development debugging (optional)

## Architecture Overview

MasterManager follows a Model-View-Template (MVT) architecture, Django's variation of the MVC pattern:

### Core Components

1. **Models** (`models.py`):
   - Define data structures and relationships
   - Key models: User, Project, Task, Note, Activity, UserProfile
   - Implement business logic and data validation

2. **Views** (`views.py`):
   - Handle HTTP requests and generate responses
   - Implement application logic
   - Apply authorization checks using decorators
   - Return rendered templates or redirects

3. **Templates** (`templates/`):
   - Define the HTML structure and presentation
   - Use template inheritance for consistent layout
   - Implement conditional rendering based on user roles

4. **URLs** (`urls.py`):
   - Define routing for the application
   - Map URLs to view functions

### Key Subsystems

1. **Authentication Subsystem**:
   - User registration, login, logout
   - Profile management
   - Role assignment and verification

2. **Project Management Subsystem**:
   - Project CRUD operations
   - Member management
   - Project-level permissions

3. **Task Management Subsystem**:
   - Task CRUD operations
   - Status tracking (To Do, In Progress, Done)
   - Priority and due date management
   - Assignment to team members

4. **Activity Tracking Subsystem**:
   - Event recording via signals
   - Activity feed generation
   - Filtering and display of activities

5. **Search Subsystem**:
   - Cross-model search functionality
   - Advanced filtering options
   - Permission-aware results

### Data Flow

1. User makes a request to a specific URL
2. URL router maps the request to a view function
3. View function:
   - Authenticates and authorizes the user
   - Processes form data if applicable
   - Queries or updates the database via models
   - Renders a template with context data
4. Response is returned to the user

## Setup Instructions

### Prerequisites
- Python 3.8+ installed
- pip (Python package manager)
- Git

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd MasterManager
   ```

2. **Create and activate a virtual environment** (recommended)
   ```bash
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   
   # On Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root with the following variables:
   ```
   # Django Settings
   SECRET_KEY=your_secret_key_here
   DEBUG=True

   # Database Settings (Optional - defaults to SQLite)
   DATABASE_URL=postgres://user:password@host:port/dbname?sslmode=require

   # Email Settings
   EMAIL_HOST_USER=your_email@example.com
   EMAIL_HOST_PASSWORD=your_email_password
   ```

6. **Apply database migrations**
   ```bash
   python3 manage.py migrate
   ```

7. **Create a superuser** (for admin access)
   ```bash
   python3 manage.py createsuperuser
   ```

8. **Set up initial admin user** (optional)
   ```bash
   python3 manage.py set_admin <username>
   ```

9. **Run the development server**
   ```bash
   python3 manage.py runserver
   ```

10. **Access the application**
   Open your browser and navigate to `http://127.0.0.1:8000/`

### Troubleshooting

If you encounter issues with user profiles:
```bash
python3 manage.py fix_userprofile
```

If project titles are not displaying correctly:
```bash
python3 manage.py fix_all_projects
```

## Usage Guide

1. **Registration and Login**
   - Register a new account or log in with existing credentials
   - Admin users can create and manage all projects
   - Regular members can only access projects they're invited to

2. **Dashboard**
   - View all your projects
   - See recent activity across your projects
   - Access the search functionality

3. **Project Management**
   - Create new projects (admin only)
   - Add team members to projects
   - View project details and task boards

4. **Task Management**
   - Create tasks with descriptions, priorities, and due dates
   - Assign tasks to team members
   - Update task status (To Do → In Progress → Done)
   - Add notes to tasks for documentation

5. **Search & Filtering**
   - Use the search bar for quick searches
   - Access advanced search for detailed filtering
   - Filter by status, priority, assignment, and due dates

6. **Activity Tracking**
   - Monitor recent activities on the dashboard
   - View project-specific activities
   - Access the full activity feed with filtering options

## Role-Based Permissions

MasterManager implements a role-based permission system with two roles:

### Admin Role

Admins have full access to the system and can:
- Create new projects
- Delete any project (even if they're not the owner)
- Manage all tasks and notes
- Access all projects in the system

### Member Role

Members have limited permissions and can:
- View projects they are assigned to
- Create and manage tasks in projects they are members of
- Add notes to tasks
- Delete their own notes

### Setting Up User Roles

To set a user as an admin:
```bash
python3 manage.py set_admin <username>
```

To change a user's role back to a regular member:
```bash
python3 manage.py set_admin <username> --remove
```

## Trade-offs & Assumptions

### Design Trade-offs

1. **Server-Side Rendering vs SPA**
   - We chose server-side rendering with Django templates instead of a Single Page Application (SPA) architecture
   - **Pro**: Faster initial load, simpler development, better SEO
   - **Con**: Less fluid user experience for complex interactions

2. **SQLite vs PostgreSQL**
   - We used SQLite for simplicity and ease of setup
   - **Pro**: Zero configuration, portable, easy to set up
   - **Con**: Limited concurrency, not suitable for high traffic production use

3. **Custom CSS vs CSS Framework**
   - We implemented custom CSS instead of using a framework like Bootstrap
   - **Pro**: Smaller footprint, more control over design
   - **Con**: More development effort, potential inconsistencies

4. **Monolithic vs Microservices**
   - We chose a monolithic architecture for simplicity
   - **Pro**: Easier development and deployment, simpler debugging
   - **Con**: Less scalable for very large applications

### Assumptions

1. **User Base**
   - The application is designed for small to medium-sized teams (5-20 users)
   - Not optimized for thousands of concurrent users

2. **Project Complexity**
   - Projects are assumed to have a manageable number of tasks (<100 per project)
   - The system is not optimized for extremely large projects

3. **Deployment Environment**
   - Assumed to be deployed on a standard web server with Python support
   - Not specifically optimized for containerized environments

4. **Browser Support**
   - Designed for modern browsers (Chrome, Firefox, Safari, Edge)
   - May not work optimally on older browsers

5. **Network Connectivity**
   - Assumes users have stable internet connections
   - No offline functionality is implemented

### Future Considerations

1. **Database Migration**
   - For production use, consider migrating from SQLite to PostgreSQL

2. **API Development**
   - Implementing a REST API would enable mobile app development

3. **Frontend Enhancement**
   - Adding a modern JavaScript framework could improve interactivity

4. **Real-time Collaboration**
   - WebSockets could be implemented for real-time updates

5. **File Attachments**
   - Adding support for file uploads would enhance collaboration