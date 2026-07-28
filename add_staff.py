import sqlite3

DB_FILE = 'employee.db'

new_employees = [
    ('RBT-1028', 'Kiran Kumar', 'kiran.k@raybiztech.com', 'Development', 'DevOps Specialist', '9848022338', 'DevOps789', 8),
    ('RBT-1029', 'Meera Nair', 'meera.n@raybiztech.com', 'QA Testing', 'Senior QA Lead', '9848022339', 'QALead2026', 9),
    ('RBT-1030', 'Aditya Verma', 'aditya.v@raybiztech.com', 'UI/UX Design', 'Product Designer', '9848022340', 'DesignPass', 10),
    ('RBT-1031', 'Vikram Malhotra', 'vikram.m@raybiztech.com', 'Development', 'Cloud Solutions Architect', '9848022341', 'CloudArch6', 11),
    ('RBT-1032', 'Sneha Reddy', 'sneha.r@raybiztech.com', 'Data Science', 'AI Research Engineer', '9848022342', 'AIResearcher', 12),
    ('RBT-1033', 'Rahul Joshi', 'rahul.j@raybiztech.com', 'Development', 'Backend Engineer', '9848022343', 'BackendJoshi', 13),
    ('RBT-1034', 'Divya Teja', 'divya.t@raybiztech.com', 'QA Testing', 'Performance Test Engineer', '9848022344', 'PerfTesting', 14),
    ('RBT-1035', 'Rohan Das', 'rohan.d@raybiztech.com', 'UI/UX Design', 'Visual Designer', '9848022345', 'VisualRohan', 15)
]

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

for emp in new_employees:
    try:
        cursor.execute('''
            INSERT INTO employees (employee_id, name, email, department, designation, phone, password, position)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', emp)
    except sqlite3.IntegrityError:
        pass # Already exists

conn.commit()
conn.close()
print("All remaining staff records successfully inserted!")