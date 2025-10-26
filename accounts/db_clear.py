import os
import sys
import pymysql
import shutil

# 🧩 Step 1: Set up Django environment
# Dynamically find project root (one folder up from current)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pharmacy.settings')

import django
django.setup()

from django.conf import settings

# 🧩 Step 2: Database connection info
db = settings.DATABASES['default']
host = db['HOST']
user = db['USER']
password = db['PASSWORD']
name = db['NAME']

# 🧩 Step 3: Connect to MySQL
print("🔗 Connecting to MySQL database...")
conn = pymysql.connect(
    host=host,
    user=user,
    password=password,
    database=name,
    port=int(db.get('PORT', 3306))
)
cursor = conn.cursor()

# 🧩 Step 4: Drop all tables
print("🚮 Dropping all tables...")
cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
cursor.execute("SHOW TABLES;")
tables = cursor.fetchall()

for (table_name,) in tables:
    print(f"   - Dropping: {table_name}")
    cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`;")

cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
conn.commit()
print("✅ All tables dropped successfully.")

# 🧩 Step 5: Remove migration files
apps = [
    'accounts', 'module', 'privillage', 'category', 'drug', 'file_module',
    'city', 'company', 'employee', 'statetax', 'division', 'bank'
]

print("\n🧹 Removing migration files...")
for app in apps:
    migrations_dir = os.path.join(BASE_DIR, app, 'migrations')
    if os.path.exists(migrations_dir):
        for filename in os.listdir(migrations_dir):
            if filename != "__init__.py" and filename.endswith(".py"):
                file_path = os.path.join(migrations_dir, filename)
                os.remove(file_path)
                print(f"   - Deleted: {file_path}")
            elif filename.endswith(".pyc"):
                os.remove(os.path.join(migrations_dir, filename))
    else:
        print(f"   ⚠️ No migrations folder found in {app}")

print("✅ All migration files removed.")

# 🧩 Step 6: Try to clear migration history (if table exists)
try:
    cursor.execute("DELETE FROM django_migrations;")
    conn.commit()
    print("✅ Cleared django_migrations table.")
except Exception as e:
    print(f"⚠️ Skipped clearing django_migrations: {e}")

cursor.close()
conn.close()
print("\n🎯 Database and migrations fully reset.")