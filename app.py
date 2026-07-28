import csv
import os
import sqlite3
from io import StringIO
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'ray_business_technologies_secret_key'

DB_FILE = 'database.db'


def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rbt_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            phone TEXT NOT NULL,
            password_hash TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL UNIQUE,
            client_entity TEXT NOT NULL,
            status TEXT NOT NULL,
            progress INTEGER DEFAULT 0,
            completion_metric INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS project_teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            employee_id INTEGER,
            team_role TEXT NOT NULL,
            employee_progress INTEGER DEFAULT 0,
            FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE,
            FOREIGN KEY (employee_id) REFERENCES employees (id) ON DELETE CASCADE,
            UNIQUE(project_id, employee_id)
        )
    ''')
    conn.commit()
    conn.close()


def auto_seed_unique_passwords():
    conn = get_db_connection()
    employees = conn.execute('SELECT id, rbt_id, name, password_hash FROM employees').fetchall()

    updated_count = 0
    for emp in employees:
        if not emp['password_hash'] or not str(emp['password_hash']).startswith('scrypt:'):
            clean_name = "".join(c for c in emp['name'] if c.isalnum())
            clean_id = "".join(c for c in emp['rbt_id'] if c.isdigit())
            if not clean_id:
                clean_id = str(emp['id'])

            unique_plain_password = f"{clean_name}@{clean_id}"
            hashed_password = generate_password_hash(unique_plain_password)

            conn.execute('UPDATE employees SET password_hash = ? WHERE id = ?', (hashed_password, emp['id']))
            updated_count += 1

    if updated_count > 0:
        conn.commit()
        print(f"[SECURITY] Successfully generated unique hashed passwords for {updated_count} employees.")
    conn.close()


init_db()


@app.route('/')
def login():
    if 'employee_id' in session:
        return redirect(url_for('dashboard_view'))
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def handle_login():
    employee_id = request.form.get('employee_id', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()

    if not employee_id or not email or not password:
        return "<script>alert('All fields are required!'); window.location.href='/';</script>"

    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM employees WHERE LOWER(TRIM(rbt_id)) = LOWER(?) AND LOWER(TRIM(email)) = LOWER(?)',
        (employee_id, email)
    ).fetchone()
    conn.close()

    if user and user['password_hash'] and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['employee_id'] = user['rbt_id']
        session['name'] = user['name']
        return redirect(url_for('dashboard_view'))

    return "<script>alert('Authentication Failed: Invalid ID, Email, or Password.'); window.location.href='/';</script>"


@app.route('/register', methods=['GET', 'POST'])
@app.route('/create-account', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    employee_id = request.form.get('employee_id', '').strip()
    full_name = request.form.get('full_name', '').strip() or request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    department = request.form.get('department', 'Engineering').strip()
    position = request.form.get('position', 'Software Engineer').strip()
    phone = request.form.get('phone', 'N/A').strip()

    if not employee_id or not full_name or not email or not password:
        flash("All required fields must be filled out.", "error")
        return redirect(url_for('register'))

    conn = get_db_connection()
    try:
        existing_emp = conn.execute('''
            SELECT rbt_id, email FROM employees 
            WHERE LOWER(TRIM(rbt_id)) = LOWER(?) OR LOWER(TRIM(email)) = LOWER(?)
        ''', (employee_id, email)).fetchone()

        if existing_emp:
            conn.close()
            if existing_emp['rbt_id'].lower() == employee_id.lower():
                flash(f"Employee ID '{employee_id}' is already registered in the directory.", "error")
            else:
                flash(f"Email address '{email}' is already registered in the directory.", "error")
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)
        conn.execute('''
            INSERT INTO employees (rbt_id, name, email, department, position, phone, password_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (employee_id, full_name, email, department, position, phone, hashed_password))
        
        conn.commit()
        conn.close()

        flash("Account created successfully! You are now added to the Employee Directory.", "success")
        return redirect(url_for('login'))

    except sqlite3.IntegrityError:
        conn.close()
        flash("Error: Duplicate record detected in the database.", "error")
        return redirect(url_for('register'))
    except sqlite3.Error as e:
        conn.close()
        flash(f"Database Error: {str(e)}", "error")
        return redirect(url_for('register'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard_view():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    try:
        total_staff = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        total_projects = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]

        projects_check = conn.execute('SELECT id, progress FROM projects').fetchall()
        for p in projects_check:
            current_status = 'Completed' if p['progress'] == 100 else 'In-Progress'
            conn.execute('UPDATE projects SET status = ? WHERE id = ?', (current_status, p['id']))
        conn.commit()

        completed_count = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'Completed'").fetchone()[0]
        ongoing_count = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'In-Progress'").fetchone()[0]

        avg_progress_row = conn.execute("SELECT AVG(progress) FROM projects").fetchone()
        avg_progress = round(avg_progress_row[0], 1) if avg_progress_row[0] is not None else 0.0

        dept_distribution = conn.execute('''
            SELECT department, COUNT(*) as count
            FROM employees
            GROUP BY department
        ''').fetchall()

        dept_labels = [row['department'] for row in dept_distribution]
        dept_counts = [row['count'] for row in dept_distribution]

        active_assignments = conn.execute('''
            SELECT p.id, p.project_name, p.client_entity, p.status, p.progress as overall_completion
            FROM projects p
            ORDER BY p.id ASC
        ''').fetchall()
    except sqlite3.Error:
        total_staff, total_projects, completed_count, ongoing_count, avg_progress = 0, 0, 0, 0, 0.0
        dept_labels, dept_counts, active_assignments = [], [], []
    finally:
        conn.close()

    return render_template(
        'dashboard.html',
        total_staff=total_staff,
        total_projects=total_projects,
        completed_count=completed_count,
        ongoing_count=ongoing_count,
        avg_progress=avg_progress,
        dept_labels=dept_labels,
        dept_counts=dept_counts,
        active_assignments=active_assignments,
        name=session.get('name', 'User')
    )


@app.route('/projects/add', methods=['POST'])
def add_project():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    project_name = request.form.get('project_name', '').strip()
    client_entity = request.form.get('client_entity', '').strip()

    if not project_name or not client_entity:
        flash("Project name and client entity are required.", "error")
        return redirect(url_for('projects_view'))

    conn = get_db_connection()
    try:
        existing_project = conn.execute(
            'SELECT id FROM projects WHERE LOWER(project_name) = LOWER(?)',
            (project_name,)
        ).fetchone()

        if existing_project:
            flash("Error: A project with this name already exists in the enterprise registry.", "error")
            return redirect(url_for('projects_view'))

        conn.execute(
            'INSERT INTO projects (project_name, client_entity, status, progress) VALUES (?, ?, ?, ?)',
            (project_name, client_entity, 'In-Progress', 0)
        )
        conn.commit()
        flash("Project added successfully!", "success")
    except sqlite3.Error as e:
        conn.rollback()
        flash(f"Database Error: {str(e)}", "error")
    finally:
        conn.close()

    return redirect(url_for('projects_view'))


@app.route('/register-project', methods=['POST'])
@app.route('/projects', methods=['GET', 'POST'])
def projects_view():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    current_user_id = session.get('employee_id')

    if request.method == 'POST':
        project_name = request.form.get('project_name', '').strip()
        client_entity = request.form.get('client_entity', '').strip()
        completion_metric = int(request.form.get('completion_metric', 0))
        status = 'Completed' if completion_metric == 100 else 'In-Progress'

        if project_name and client_entity:
            try:
                existing_project = conn.execute(
                    'SELECT id FROM projects WHERE LOWER(project_name) = LOWER(?)',
                    (project_name,)
                ).fetchone()

                if existing_project:
                    flash("Error: A project with this name already exists in the enterprise registry.", "error")
                else:
                    conn.execute('''
                        INSERT INTO projects (project_name, client_entity, status, progress)
                        VALUES (?, ?, ?, ?)
                    ''', (project_name, client_entity, status, completion_metric))
                    conn.commit()
                    flash("Project registered successfully!", "success")
            except sqlite3.Error as e:
                conn.rollback()
                flash(f"Database Error: {str(e)}", "error")

    raw_projects = conn.execute('''
        SELECT p.id, p.project_name, p.client_entity, p.status,
               COALESCE(
                   (SELECT COUNT(pt.id) FROM project_teams pt WHERE pt.project_id = p.id), 0
               ) as total_team_count,
               COALESCE(
                   (SELECT CAST(SUM(CASE WHEN pt.employee_progress > 0 THEN 1 ELSE 0 END) * 100 / COUNT(pt.id) AS INTEGER)
                    FROM project_teams pt
                    WHERE pt.project_id = p.id), -1
               ) as calculated_completion,
               p.progress as saved_progress
        FROM projects p
    ''').fetchall()

    for proj in raw_projects:
        final_progress = proj['calculated_completion'] if proj['total_team_count'] > 0 else proj['saved_progress']
        if final_progress < 0:
            final_progress = 0

        dynamic_status = 'Completed' if final_progress == 100 else 'In-Progress'
        conn.execute('UPDATE projects SET progress = ?, status = ? WHERE id = ?',
                     (final_progress, dynamic_status, proj['id']))
    conn.commit()

    projects = conn.execute('''
        SELECT p.id, p.project_name, p.client_entity, p.status, p.progress as overall_completion
        FROM projects p
        ORDER BY p.id ASC
    ''').fetchall()

    employees = conn.execute('''
        SELECT rbt_id as employee_id, name FROM employees
        ORDER BY
            CASE
                WHEN rbt_id = 'RBT-0101' OR rbt_id = 'RBT_0101' THEN 1
                WHEN department = 'Human Resources' THEN 2
                ELSE 3
            END ASC, name ASC
    ''').fetchall()
    conn.close()

    return render_template('projects.html', projects=projects, employees=employees, current_user=current_user_id)


# FIXED DELETE PROJECT ROUTE USING SQLITE3
@app.route('/delete_project/<int:project_id>', methods=['POST', 'GET'])
def delete_project(project_id):
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    try:
        project = conn.execute('SELECT id FROM projects WHERE id = ?', (project_id,)).fetchone()
        if project:
            conn.execute('DELETE FROM projects WHERE id = ?', (project_id,))
            conn.commit()
            flash('Project deleted successfully!', 'success')
        else:
            flash('Project not found.', 'error')
    except sqlite3.Error as e:
        conn.rollback()
        flash(f'Database Error: {str(e)}', 'error')
    finally:
        conn.close()

    return redirect(url_for('projects_view'))


@app.route('/projects/<int:project_id>', methods=['GET', 'POST'])
def project_detail(project_id):
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    current_user_id = session.get('employee_id')

    if request.method == 'POST':
        if current_user_id not in ['RBT-0101', 'RBT_0101']:
            flash("Unauthorized Operation: Only V. Somesh can modify resource allocations.", "error")
            conn.close()
            return redirect(url_for('project_detail', project_id=project_id))

        action = request.form.get('action')

        if action == 'update_tasks':
            completed_employee_ids = request.form.getlist('task_status')
            try:
                conn.execute('UPDATE project_teams SET employee_progress = 0 WHERE project_id = ?', (project_id,))
                for emp_rbt_id in completed_employee_ids:
                    conn.execute('''
                        UPDATE project_teams
                        SET employee_progress = 1
                        WHERE project_id = ? AND employee_id = (SELECT id FROM employees WHERE rbt_id = ?)
                    ''', (project_id, emp_rbt_id))

                stats = conn.execute('''
                    SELECT COUNT(id) as total, SUM(CASE WHEN employee_progress > 0 THEN 1 ELSE 0 END) as done
                    FROM project_teams WHERE project_id = ?
                ''', (project_id,)).fetchone()

                new_progress = 0
                if stats and stats['total'] > 0:
                    new_progress = int((stats['done'] or 0) * 100 / stats['total'])

                dynamic_status = 'Completed' if new_progress == 100 else 'In-Progress'
                conn.execute('UPDATE projects SET progress = ?, status = ? WHERE id = ?', (new_progress, dynamic_status, project_id))
                conn.commit()
                flash("Team task milestones updated successfully!", "success")
            except sqlite3.Error as e:
                conn.rollback()
                flash(f"Database Error: {str(e)}", "error")

        elif action == 'manage_team':
            allocated_employee_ids = request.form.getlist('allocated_employees')

            try:
                if allocated_employee_ids:
                    placeholders = ','.join('?' for _ in allocated_employee_ids)
                    conn.execute(f'''
                        DELETE FROM project_teams
                        WHERE project_id = ? AND employee_id NOT IN (
                            SELECT id FROM employees WHERE rbt_id IN ({placeholders})
                        )
                    ''', (project_id, *allocated_employee_ids))
                else:
                    conn.execute('DELETE FROM project_teams WHERE project_id = ?', (project_id,))

                for emp_rbt_id in allocated_employee_ids:
                    role = request.form.get(f'role_{emp_rbt_id}', 'Project Associate').strip()
                    emp_row = conn.execute('SELECT id FROM employees WHERE rbt_id = ?', (emp_rbt_id,)).fetchone()

                    if emp_row:
                        emp_id = emp_row['id']
                        existing = conn.execute(
                            'SELECT id FROM project_teams WHERE project_id = ? AND employee_id = ?',
                            (project_id, emp_id)
                        ).fetchone()
                        if existing:
                            conn.execute('UPDATE project_teams SET team_role = ? WHERE id = ?', (role, existing['id']))
                        else:
                            conn.execute('''
                                INSERT INTO project_teams (project_id, employee_id, team_role, employee_progress)
                                VALUES (?, ?, ?, 0)
                            ''', (project_id, emp_id, role))

                stats = conn.execute('''
                    SELECT COUNT(id) as total, SUM(CASE WHEN employee_progress > 0 THEN 1 ELSE 0 END) as done
                    FROM project_teams WHERE project_id = ?
                ''', (project_id,)).fetchone()

                new_progress = 0
                if stats and stats['total'] > 0:
                    new_progress = int((stats['done'] or 0) * 100 / stats['total'])

                dynamic_status = 'Completed' if new_progress == 100 else 'In-Progress'
                conn.execute('UPDATE projects SET progress = ?, status = ? WHERE id = ?', (new_progress, dynamic_status, project_id))

                conn.commit()
                flash("Project team resources synchronized successfully!", "success")
            except sqlite3.Error as e:
                conn.rollback()
                flash(f"Database Error: {str(e)}", "error")

        conn.close()
        return redirect(url_for('project_detail', project_id=project_id))

    project_info = conn.execute('''
        SELECT p.id, p.project_name, p.client_entity, p.status, p.progress as overall_completion
        FROM projects p
        WHERE p.id = ?
    ''', (project_id,)).fetchone()

    if not project_info:
        conn.close()
        return "Project Record Not Found", 404

    team_members = conn.execute('''
        SELECT e.rbt_id, e.name, e.email, pt.team_role, (pt.employee_progress * 100) as employee_progress
        FROM project_teams pt
        JOIN employees e ON pt.employee_id = e.id
        WHERE pt.project_id = ?
        ORDER BY e.name ASC
    ''', (project_id,)).fetchall()

    bench_members = conn.execute('''
        SELECT e.rbt_id, e.name, e.department, e.position
        FROM employees e
        WHERE e.id NOT IN (
            SELECT pt.employee_id
            FROM project_teams pt
            JOIN projects p ON pt.project_id = p.id
            WHERE p.status = 'In-Progress' AND p.id != ?
        )
        ORDER BY e.name ASC
    ''', (project_id,)).fetchall()

    conn.close()
    return render_template(
        'project_detail.html',
        project=project_info,
        team=team_members,
        bench=bench_members,
        current_user=current_user_id
    )


@app.route('/employees')
def employees_view():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    employees = conn.execute('''
        SELECT rbt_id as employee_id, name as full_name, email as official_email,
               department, position as designation, phone as contact_number
        FROM employees
        ORDER BY
            CASE
                WHEN rbt_id = 'RBT-0101' OR rbt_id = 'RBT_0101' THEN 1
                WHEN department = 'Human Resources' THEN 2
                ELSE 3
            END ASC, name ASC
    ''').fetchall()
    conn.close()

    return render_template('employees.html', employees=employees)


@app.route('/download/employees')
@app.route('/download_employees')
@app.route('/employees/download')
@app.route('/employees/export')
def download_employees():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    employees = conn.execute('''
        SELECT rbt_id as employee_id, name, email, department, position as role
        FROM employees
    ''').fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Employee ID', 'Full Name', 'Official Email', 'Department', 'Role'])

    for emp in employees:
        writer.writerow([emp['employee_id'], emp['name'], emp['email'], emp['department'], emp['role']])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=raybiztech_employees.csv"}
    )


@app.route('/profile')
def profile_view():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    session_id = str(session.get('employee_id', '')).strip()
    session_name = str(session.get('name', '')).strip()
    session_uid = session.get('user_id')

    id_hyphen = session_id.replace('_', '-')
    id_underscore = session_id.replace('-', '_')

    conn = get_db_connection()

    user_data = conn.execute('''
        SELECT * FROM employees
        WHERE LOWER(TRIM(rbt_id)) = LOWER(?)
           OR LOWER(TRIM(rbt_id)) = LOWER(?)
           OR LOWER(TRIM(rbt_id)) = LOWER(?)
           OR id = ?
    ''', (session_id, id_hyphen, id_underscore, session_uid)).fetchone()

    if not user_data and session_name:
        user_data = conn.execute(
            'SELECT * FROM employees WHERE LOWER(name) = LOWER(?)',
            (session_name,)
        ).fetchone()

    conn.close()

    if user_data is None:
        user_data = {
            'rbt_id': session_id if session_id else "RBT-UNKNOWN",
            'name': session_name if session_name else "Employee Workspace User",
            'email': session.get('email', 'not-configured@raybiztech.com'),
            'department': 'Operations & Systems',
            'position': 'Associate Professional',
            'phone': 'N/A'
        }

    return render_template('profile.html', user=user_data)


@app.route('/reports')
def reports_view():
    if 'employee_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    try:
        total_staff = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        total_projects = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]

        projects_check = conn.execute('SELECT id, progress FROM projects').fetchall()
        for p in projects_check:
            current_status = 'Completed' if p['progress'] == 100 else 'In-Progress'
            conn.execute('UPDATE projects SET status = ? WHERE id = ?', (current_status, p['id']))
        conn.commit()

        completed_count = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'Completed'").fetchone()[0]
        ongoing_count = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'In-Progress'").fetchone()[0]

        avg_progress_row = conn.execute("SELECT AVG(progress) FROM projects").fetchone()
        avg_progress = round(avg_progress_row[0], 1) if avg_progress_row[0] is not None else 0.0

        report_data = conn.execute('''
            SELECT p.id, p.project_name, p.client_entity, p.status, p.progress as completion_metric,
                   COUNT(pt.employee_id) as assigned_team_count
            FROM projects p
            LEFT JOIN project_teams pt ON p.id = pt.project_id
            GROUP BY p.id
            ORDER BY p.id ASC
        ''').fetchall()
    except sqlite3.Error:
        total_staff, total_projects, completed_count, ongoing_count, report_data, avg_progress = 0, 0, 0, 0, [], 0.0
    finally:
        conn.close()

    return render_template(
        'reports.html',
        total_staff=total_staff,
        total_projects=total_projects,
        completed_count=completed_count,
        ongoing_count=ongoing_count,
        avg_progress=avg_progress,
        report_data=report_data
    )


if __name__ == '__main__':
    if os.path.exists(DB_FILE):
        try:
            c = sqlite3.connect(DB_FILE)
            c.execute("ALTER TABLE employees ADD COLUMN password_hash TEXT")
            c.commit()
            c.close()
        except sqlite3.OperationalError:
            pass

    auto_seed_unique_passwords()
    app.run(debug=True)