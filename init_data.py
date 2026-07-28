import sqlite3

DB_FILE = 'database.db'

def reset_and_populate():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. Clear out old entries to avoid conflicts
    cursor.execute("DROP TABLE IF EXISTS project_teams")
    cursor.execute("DROP TABLE IF EXISTS projects")
    cursor.execute("DROP TABLE IF EXISTS employees")
    
    # 2. Re-create clean schemas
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
    cursor.execute('''
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL UNIQUE,
            client_entity TEXT NOT NULL,
            status TEXT NOT NULL,
            progress INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE project_teams (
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
    
    # 3. Always insert the Senior Delivery Manager (V. Somesh) first
    cursor.execute('''
        INSERT INTO employees (rbt_id, name, email, department, position, phone)
        VALUES ('RBT-0101', 'V. Somesh', 'v.somesh@raybiztech.com', 'Management', 'Senior Delivery Manager', '+91 98450 11200')
    ''')
    
    # 4. Insert standard HR resource for directory routing
    cursor.execute('''
        INSERT INTO employees (rbt_id, name, email, department, position, phone)
        VALUES ('RBT-0201', 'Kavitha Reddy', 'kavitha.r@raybiztech.com', 'Human Resources', 'HR Manager', '+91 98450 11221')
    ''')

    # 5. Insert Rohith Roy as a permanent Frontend Developer
    cursor.execute('''
        INSERT INTO employees (rbt_id, name, email, department, position, phone)
        VALUES ('RBT_0301', 'Rohith Roy', 'rohith.roy@raybiztech.com', 'Development', 'Frontend Developer', '+91 98450 11225')
    ''')
    rohith_emp_id = cursor.lastrowid

    # 6. Define 8 standard enterprise portfolios
    projects_list = [
        ("Cloud Infrastructure Migration", "Global Finance Corp"),
        ("AI-Powered Supply Chain Analytics", "Logistics Worldwide"),
        ("E-Commerce Backend Overhaul", "Retail Giants Inc"),
        ("Enterprise HR Portal Update", "RayBizTech Internals"),
        ("Mobile Banking Security Upgrade", "Apex Credit Union"),
        ("Customer Data Platform (CDP)", "MarTech Solutions"),
        ("IoT Asset Tracking System", "Industria Manufacturing"),
        ("Smart Health Patient Dashboard", "MedLife Hospitals")
    ]
    
    project_ids = []
    for proj_name, client in projects_list:
        cursor.execute('''
            INSERT INTO projects (project_name, client_entity, status, progress)
            VALUES (?, ?, 'In-Progress', 0)
        ''', (proj_name, client))
        project_ids.append(cursor.lastrowid)

    # 7. Roster pool of normal, professional Indian names grouped by targeted skill sets
    roles_pool = {
        "Software Developer": [
            ("Arjun Nair", "arjun.n"), ("Deepak Pillai", "deepak.p"), 
            ("Manish Joshi", "manish.j"), ("Srinivas Rao", "srinivas.r"),
            ("Pranav Hegde", "pranav.h"), ("Alok Kulkarni", "alok.k"), 
            ("Nikhil Deshmukh", "nikhil.d"), ("Varun Prabhu", "varun.p")
        ],
        "QA/Test Engineer": [
            ("Anjali Sharma", "anjali.s"), ("Divya Iyer", "divya.i"), 
            ("Neha Saxena", "neha.s"), ("Pooja Mishra", "pooja.m"),
            ("Sneha Patil", "sneha.p"), ("Kriti Malhotra", "kriti.m"), 
            ("Meera Joshi", "meera.j"), ("Swati Verma", "swati.v")
        ],
        "Business Analyst": [
            ("Rohan Das", "rohan.d"), ("Siddharth Rao", "siddharth.r"), 
            ("Aditya Verma", "aditya.v"), ("Rahul Verma", "rahul.v"),
            ("Gaurav Kapoor", "gaurav.k"), ("Amit Tandon", "amit.t"), 
            ("Kiran Advani", "kiran.a"), ("Vivek Khurana", "vivek.k")
        ],
        "UI/UX Designer": [
            ("Ananya Sharma", "ananya.s"), ("Deepak Joshi", "deepak.j"), 
            ("Sunita Choudhary", "sunita.c"), ("Tanvi Shah", "tanvi.s"),
            ("Riya Sen", "riya.s"), ("Isha Gupta", "isha.g"), 
            ("Preeti Jain", "preeti.j"), ("Kavya Menon", "kavya.m")
        ],
        "DevOps Engineer": [
            ("Harish Pandey", "harish.p"), ("Vijay Kumar", "vijay.k"), 
            ("Vikram Malhotra", "vikram.m"), ("Sanjay Dutt", "sanjay.d"),
            ("Rajesh Chauhan", "rajesh.c"), ("Anil Grover", "anil.g"), 
            ("Suresh Raina", "suresh.r"), ("Manoj Tiwari", "manoj.t")
        ],
        "Technical Support Engineer": [
            ("Sandeep Rawat", "sandeep.r"), ("Pankaj Tripathy", "pankaj.t"), 
            ("Rakesh Yadav", "rakesh.y"), ("Vinay Pathak", "vinay.p"),
            ("Dinesh Karthik", "dinesh.k"), ("Ashish Nehra", "ashish.n"), 
            ("Mohit Sharma", "mohit.s"), ("Arvind Swami", "arvind.s")
        ]
    }

    # 8. Loop structurally through all 8 projects and assign one of each role category
    emp_counter = 302  # Baseline starts at 302 since Rohith takes 301
    phone_counter = 11226
    
    for i in range(8):
        proj_id = project_ids[i]
        
        for role_title, profiles in roles_pool.items():
            name, email_prefix = profiles[i]
            rbt_id = f"RBT_{emp_counter}"
            email = f"{email_prefix}@raybiztech.com"
            phone = f"+91 98450 {phone_counter}"
            
            # Map structural department names based on roles
            if "Developer" in role_title or "DevOps" in role_title:
                dept = "Development"
            elif "QA" in role_title:
                dept = "Quality Assurance"
            elif "Analyst" in role_title:
                dept = "Management"
            elif "Designer" in role_title:
                dept = "Design"
            else:
                dept = "Technical Support"

            # Insert new unique employee into staff table
            cursor.execute('''
                INSERT INTO employees (rbt_id, name, email, department, position, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (rbt_id, name, email, dept, role_title, phone))
            
            emp_table_id = cursor.lastrowid
            
            # Formally assign this professional resource into the project team matrix
            cursor.execute('''
                INSERT INTO project_teams (project_id, employee_id, team_role, employee_progress)
                VALUES (?, ?, ?, 0)
            ''', (proj_id, emp_table_id, role_title))
            
            emp_counter += 1
            phone_counter += 1

    # 9. Formally attach Rohith Roy into the first project workspace layout (Cloud Infrastructure Migration)
    cursor.execute('''
        INSERT OR IGNORE INTO project_teams (project_id, employee_id, team_role, employee_progress)
        VALUES (?, ?, 'Frontend Developer', 0)
    ''', (project_ids[0], rohith_emp_id))

    conn.commit()
    conn.close()
    print("Database cleanly reset! Rohith Roy is added, and professional teams are assigned.")

if __name__ == "__main__":
    reset_and_populate()