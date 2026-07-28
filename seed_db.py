import sqlite3

def seed_database():
    # Connects to your database file
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    print("Checking and creating missing schema structures...")

    # 1. Create the employees table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            department TEXT,
            designation TEXT,
            contact TEXT
        )
    ''')

    # 2. Create the projects table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            client_entity TEXT,
            status TEXT DEFAULT 'In-Progress',
            progress INTEGER DEFAULT 0,
            completion_metric INTEGER DEFAULT 0
        )
    ''')

    print("Populating corporate database tables...")

    # Employee Matrix Dataset
    employees = [
        ('#EMP023', 'Abhishek Joshi', 'abhishek.j@raybiztech.com', 'Design', 'Visual Designer', '+91 98450 11243'),
        ('#EMP007', 'Ananya Sharma', 'ananya.s@raybiztech.com', 'Design', 'UI/UX Designer', '+91 98450 11227'),
        ('#EMP014', 'Deepak Joshi', 'deepak.j@raybiztech.com', 'Design', 'UI/UX Designer', '+91 98450 11234'),
        ('#EMP013', 'Aditya Verma', 'aditya.v@raybiztech.com', 'Development', 'DevOps Engineer', '+91 98450 11233'),
        ('#EMP011', 'Arjun Mehta', 'arjun.m@raybiztech.com', 'Development', 'Backend Developer', '+91 98450 11231'),
        ('#EMP020', 'Jaspreet Gill', 'jaspreet.g@raybiztech.com', 'Development', 'DevOps Specialist', '+91 98450 11240'),
        ('#EMP024', 'Kiran Advani', 'kiran.a@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11244'),
        ('#EMP010', 'Neha Kapoor', 'neha.k@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11230'),
        ('#EMP017', 'Nitin Saxena', 'nitin.s@raybiztech.com', 'Development', 'Principal Backend Engineer', '+91 98450 11237'),
        ('#EMP006', 'Rohan Das', 'rohan.das@raybiztech.com', 'Development', 'Backend Developer', '+91 98450 11226'),
        ('#EMP005', 'Rohith Roy', 'rohith.roy@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11225'),
        ('#EMP021', 'Sunita Choudhary', 'sunita.c@raybiztech.com', 'Development', 'Fullstack Engineer', '+91 98450 11241'),
        ('#EMP018', 'Vijay Kumar', 'vijay.k@raybiztech.com', 'Development', 'Senior Frontend Developer', '+91 98450 11238'),
        ('#EMP001', 'Kavitha Reddy', 'kavitha.r@raybiztech.com', 'Human Resources', 'HR Manager', '+91 98450 11221'),
        ('#EMP003', 'Meera Nair', 'meera.n@raybiztech.com', 'Human Resources', 'HR Operations Lead', '+91 98450 11223'),
        ('#EMP004', 'Rajesh Sharma', 'rajesh.s@raybiztech.com', 'Human Resources', 'Employee Relations Specialist', '+91 98450 11224'),
        ('#EMP002', 'Sanjay Kumar', 'sanjay.k@raybiztech.com', 'Human Resources', 'Talent Acquisition Specialist', '+91 98450 11222'),
        ('#EMP015', 'Alok Mishra', 'alok.m@raybiztech.com', 'Management', 'Delivery Director', '+91 98450 11235'),
        ('#EMP016', 'Rahul Verma', 'rahul.v@raybiztech.com', 'Management', 'Project Manager', '+91 98450 11236'),
        ('#EMP009', 'Siddharth Rao', 'siddharth.r@raybiztech.com', 'Management', 'Project Manager', '+91 98450 11229'),
        ('#EMP019', 'Harish Pandey', 'harish.p@raybiztech.com', 'Quality Assurance', 'QA Automation Lead', '+91 98450 11239'),
        ('#EMP022', 'Madhavi Iyer', 'madhavi.i@raybiztech.com', 'Quality Assurance', 'Security QA Analyst', '+91 98450 11242'),
        ('#EMP012', 'Pooja Hegde', 'pooja.h@raybiztech.com', 'Quality Assurance', 'QA Tester', '+91 98450 11232'),
        ('#EMP008', 'Vikram Malhotra', 'vikram.m@raybiztech.com', 'Quality Assurance', 'QA Tester', '+91 98450 11228')
    ]

    cursor.executemany('''
        INSERT OR IGNORE INTO employees (employee_id, name, email, department, designation, contact)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', employees)

    # Project Registry Dataset
    projects = [
        (4, 'Enterprise HR Portal Update', 'RayBizTech Internals', 'In-Progress', 15, 15),
        (3, 'E-Commerce Backend Overhaul', 'Retail Giants Inc', 'In-Progress', 40, 40),
        (2, 'AI-Powered Supply Chain Analytics', 'Logistics Worldwide', 'In-Progress', 65, 65),
        (1, 'Cloud Infrastructure Migration', 'Global Finance Corp', 'Completed', 100, 100)
    ]

    cursor.executemany('''
        INSERT OR IGNORE INTO projects (id, project_name, client_entity, status, progress, completion_metric)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', projects)

    conn.commit()
    conn.close()
    print("\nSuccess! Database initialization and seeding completed successfully.")

if __name__ == '__main__':
    seed_database()