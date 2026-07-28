import sqlite3

DB_FILE = 'employee.db'

def upgrade_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        # 1. Safely inject the position column without touching your data
        cursor.execute("ALTER TABLE employees ADD COLUMN position INTEGER DEFAULT 99")
        print("Successfully added 'position' column to database.")
    except sqlite3.OperationalError:
        print("Column 'position' already exists.")

    # 2. Assign default position values to the existing base team so it loads correctly
    positions = {
        'RBT-0101': 1,  # V.Somesh (Senior Manager)
        'RBT-0204': 2,  # Neha Sharma (HR)
        'RBT-0205': 3,  # Arjun Kapoor (HR)
        'RBT-1024': 4,  # Rohith Roy
        'RBT-1025': 5,  # Priya Patel
        'RBT-1026': 6,  # Siddharth Rao
        'RBT-1027': 7   # Anjali Desai
    }
    
    for emp_id, pos_num in positions.items():
        cursor.execute("UPDATE employees SET position = ? WHERE employee_id = ?", (pos_num, emp_id))
        
    conn.commit()
    conn.close()
    print("Database structure successfully updated! You can now safely delete migrate.py.")

if __name__ == '__main__':
    upgrade_database()