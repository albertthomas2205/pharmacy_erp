import os
import pymysql
import shutil
from django.conf import settings
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pharmacy.settings')
django.setup()

# Get DB settings
db = settings.DATABASES['default']
host = db['HOST']
user = db['USER']
password = db['PASSWORD']
name = db['NAME']

# 1️⃣ Connect to MySQL
print("Connecting to database...")
conn = pymysql.connect(
    host=host,
    user=user,
    password=password,
    database=name,
    port=int(db.get('PORT', 3306))
)
cursor = conn.cursor()

# 2️⃣ Drop all tables
print("Dropping all tables...")
cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
cursor.execute("SHOW TABLES;")
tables = cursor.fetchall()

for (table_name,) in tables:
    print(f"Dropping table: {table_name}")
    cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`;")

cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
conn.commit()

print("✅ All tables dropped successfully.")

# 3️⃣ Remove all migration files from apps
apps = [
    'accounts', 'module', 'privillage', 'category', 'drug', 'file_module',
    'city', 'company', 'employee', 'statetax', 'division', 'bank'
]

print("\nRemoving migration files...")
for app in apps:
    migrations_dir = os.path.join(app, 'migrations')
    if os.path.exists(migrations_dir):
        for filename in os.listdir(migrations_dir):
            if filename != "__init__.py" and filename.endswith(".py"):
                file_path = os.path.join(migrations_dir, filename)
                os.remove(file_path)
                print(f"🗑️ Removed: {file_path}")
            elif filename.endswith(".pyc"):
                os.remove(os.path.join(migrations_dir, filename))
    else:
        print(f"⚠️ No migrations folder found in {app}")

print("✅ All migration files removed.")

# 4️⃣ Delete migration records in django_migrations
try:
    cursor.execute("DELETE FROM django_migrations;")
    conn.commit()
    print("✅ Cleared django_migrations table.")
except Exception as e:
    print("⚠️ Could not clear django_migrations (might already be dropped).", e)

# 5️⃣ Close DB connection
cursor.close()
conn.close()
print("\n🎯 Database and migrations fully reset.")