import sqlite3

DATABASE = 'database.db' # Directly target database.db to avoid file copying

def seed_enterprise_data():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    print("Dropping old database structures...")
    cursor.execute("DROP TABLE IF EXISTS project_teams")
    cursor.execute("DROP TABLE IF EXISTS projects")
    cursor.execute("DROP TABLE IF EXISTS employees")
    
    print("Creating updated table structures with all tracking metrics...")
    cursor.execute('''
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rbt_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    ''')
    
    # FIXED: Added progress and completion_metric columns so app.py doesn't crash!
    cursor.execute('''
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL UNIQUE,
            client_entity TEXT NOT NULL,
            status TEXT NOT NULL,
            progress INTEGER DEFAULT 0,
            completion_metric INTEGER DEFAULT 0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE project_teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            employee_id INTEGER,
            team_role TEXT NOT NULL,
            employee_progress INTEGER DEFAULT 0,
            FOREIGN KEY (project_id) REFERENCES projects (id),
            FOREIGN KEY (employee_id) REFERENCES employees (id),
            UNIQUE(project_id, employee_id)
        )
    ''')
    
    print("Seeding regular workforce index...")
    large_workforce = [
        ('RBT_0101', 'V. Somesh', 'v.somesh@raybiztech.com', 'Management', 'Senior Delivery Manager', '+91 98450 11200'),
        ('RBT_0102', 'Alok Mishra', 'alok.m@raybiztech.com', 'Management', 'Delivery Director', '+91 98450 11235'),
        ('RBT_0103', 'Siddharth Rao', 'siddharth.r@raybiztech.com', 'Management', 'Project Manager', '+91 98450 11229'),
        ('RBT_0104', 'Rahul Verma', 'rahul.v@raybiztech.com', 'Management', 'Project Manager', '+91 98450 11236'),
        ('RBT_0201', 'Kavitha Reddy', 'kavitha.r@raybiztech.com', 'Human Resources', 'HR Manager', '+91 98450 11221'),
        ('RBT_0301', 'Rohith Roy', 'rohith.roy@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11225'),
        ('RBT_0302', 'Rohan Das', 'rohan.das@raybiztech.com', 'Development', 'Backend Developer', '+91 98450 11226'),
        ('RBT_0303', 'Ananya Sharma', 'ananya.s@raybiztech.com', 'Design', 'UI/UX Designer', '+91 98450 11227'),
        ('RBT_0304', 'Vikram Malhotra', 'vikram.m@raybiztech.com', 'Quality Assurance', 'QA Tester', '+91 98450 11228'),
        ('RBT_0308', 'Aditya Verma', 'aditya.v@raybiztech.com', 'Development', 'DevOps Engineer', '+91 98450 11233'),
        ('RBT_0309', 'Deepak Joshi', 'deepak.j@raybiztech.com', 'Design', 'UI/UX Designer', '+91 98450 11234'),
        ('RBT_0310', 'Nitin Saxena', 'nitin.s@raybiztech.com', 'Development', 'Principal Backend Engineer', '+91 98450 11237'),
        ('RBT_0311', 'Vijay Kumar', 'vijay.k@raybiztech.com', 'Development', 'Senior Frontend Developer', '+91 98450 11238'),
        ('RBT_0312', 'Harish Pandey', 'harish.p@raybiztech.com', 'Quality Assurance', 'QA Automation Lead', '+91 98450 11239'),
        ('RBT_0314', 'Sunita Choudhary', 'sunita.c@raybiztech.com', 'Development', 'Fullstack Engineer', '+91 98450 11241'),
        ('RBT_0317', 'Kiran Advani', 'kiran.a@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11244')
    ]
    cursor.executemany('INSERT INTO employees (rbt_id, name, email, department, position, phone) VALUES (?,?,?,?,?,?)', large_workforce)

    print("Seeding core projects...")
    # FIXED: Included default progress parameters here matching your dashboard cards
    projects_list = [
        ('Cloud Infrastructure Migration', 'Global Finance Corp', 'Completed', 100, 100),
        ('AI-Powered Supply Chain Analytics', 'Logistics Worldwide', 'In-Progress', 65, 65),
        ('E-Commerce Backend Overhaul', 'Retail Giants Inc', 'In-Progress', 40, 40),
        ('Enterprise HR Portal Update', 'RayBizTech Internals', 'In-Progress', 15, 15)
    ]
    cursor.executemany('INSERT INTO projects (project_name, client_entity, status, progress, completion_metric) VALUES (?, ?, ?, ?, ?)', projects_list)
    
    cursor.execute("SELECT id, name FROM employees")
    emp_map = {row[1]: row[0] for row in cursor.fetchall()}
    cursor.execute("SELECT id, project_name FROM projects")
    proj_map = {row[1]: row[0] for row in cursor.fetchall()}

    print("Allocating specific team progress metrics...")
    teams_assignments = [
        (proj_map['Cloud Infrastructure Migration'], emp_map['V. Somesh'], 'Senior Delivery Oversight', 100),
        (proj_map['Cloud Infrastructure Migration'], emp_map['Siddharth Rao'], 'Project Manager', 100),
        (proj_map['Cloud Infrastructure Migration'], emp_map['Rohan Das'], 'Backend Developer', 100),
        (proj_map['Cloud Infrastructure Migration'], emp_map['Rohith Roy'], 'Frontend Developer', 100),
        (proj_map['Cloud Infrastructure Migration'], emp_map['Vikram Malhotra'], 'QA Tester', 100),
        
        (proj_map['AI-Powered Supply Chain Analytics'], emp_map['Rahul Verma'], 'Project Manager', 90),
        (proj_map['AI-Powered Supply Chain Analytics'], emp_map['Ananya Sharma'], 'UI/UX Designer', 100),
        (proj_map['AI-Powered Supply Chain Analytics'], emp_map['Sunita Choudhary'], 'Fullstack Engineer', 40),
        
        (proj_map['E-Commerce Backend Overhaul'], emp_map['Nitin Saxena'], 'Principal Backend Engineer', 50),
        (proj_map['E-Commerce Backend Overhaul'], emp_map['Vijay Kumar'], 'Senior Frontend Developer', 10),
        
        (proj_map['Enterprise HR Portal Update'], emp_map['Alok Mishra'], 'Delivery Director', 30),
        (proj_map['Enterprise HR Portal Update'], emp_map['Kavitha Reddy'], 'HR Manager Consultation', 0)
    ]
    
    cursor.executemany('''
        INSERT INTO project_teams (project_id, employee_id, team_role, employee_progress) 
        VALUES (?, ?, ?, ?)
    ''', teams_assignments)
    
    conn.commit()
    conn.close()
    print("\nSuccess! Database customized cleanly without query column collisions.")

if __name__ == '__main__':
    seed_enterprise_data()