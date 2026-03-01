"""
Database Setup Script
Creates the database and imports the schema
"""
import mysql.connector
import sys
import os

def setup_database(password=None):
    print("╔══════════════════════════════════════════════════════╗")
    print("║   Smart Bus Attendance - Database Setup             ║")
    print("╚══════════════════════════════════════════════════════╝\n")
    
    # Get MySQL root password from argument or environment
    if password is None:
        password = os.environ.get('MYSQL_ROOT_PASSWORD', '')
        if not password:
            password = input("Enter MySQL root password (press Enter if no password): ").strip()
    
    try:
        # Connect to MySQL server (without specifying database)
        print("\n[1/4] Connecting to MySQL server...")
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password=password
        )
        cursor = conn.cursor()
        print("✓ Connected to MySQL server")
        
        # Create database
        print("\n[2/4] Creating database 'smart_bus_attendance'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS smart_bus_attendance CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute("USE smart_bus_attendance;")
        print("✓ Database created")
        
        # Read and execute schema file
        print("\n[3/4] Creating tables and inserting sample data...")
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Remove comments and split by semicolons
        lines = []
        for line in sql_script.split('\n'):
            line = line.strip()
            # Skip comments and empty lines
            if not line or line.startswith('--'):
                continue
            # Skip DELIMITER commands
            if line.upper().startswith('DELIMITER'):
                continue
            lines.append(line)
        
        # Join and split by semicolons
        full_script = ' '.join(lines)
        statements = [stmt.strip() for stmt in full_script.split(';') if stmt.strip()]
        
        # Execute each statement
        for stmt in statements:
            try:
                cursor.execute(stmt)
                conn.commit()
            except mysql.connector.Error as e:
                # Ignore some errors (like duplicate key on sample data)
                if e.errno not in [1050, 1062, 1304]:  # Table exists, Duplicate entry, Procedure/function exists
                    print(f"Warning: {e}")
        
        print("✓ Tables created and sample data inserted")
        
        # Create .env file
        print("\n[4/4] Creating .env configuration file...")
        env_content = f"""# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD={password}
DB_NAME=smart_bus_attendance

# JWT Configuration
JWT_SECRET_KEY=smart-bus-secret-key-change-in-production

# Feature Toggles
FACE_RECOGNITION_ENABLED=false
SMS_ENABLED=false

# Twilio SMS (optional - only needed if SMS_ENABLED=true)
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ Configuration file created")
        
        # Display sample credentials
        print("\n╔══════════════════════════════════════════════════════╗")
        print("║   Database Setup Complete!                           ║")
        print("╚══════════════════════════════════════════════════════╝\n")
        
        print("Sample Login Credentials:")
        print("\n📚 STUDENT LOGIN:")
        print("   Student ID: STU001")
        print("   Password:   student123")
        print("\n   Other students: STU002, STU003, STU004, STU005")
        print("   All use password: student123")
        
        print("\n🔐 ADMIN LOGIN:")
        print("   Username: admin")
        print("   Password: admin123")
        
        print("\n✓ You can now start the backend server!")
        print("  Run: python app.py\n")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"\n✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Verify the root password is correct")
        print("3. Try running: Get-Service MySQL*")
        sys.exit(1)
    except FileNotFoundError:
        print("\n✗ Error: Could not find database/schema.sql")
        print("Make sure you're running this from the backend directory")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    # Allow password as command line argument
    password = sys.argv[1] if len(sys.argv) > 1 else None
    setup_database(password)
