import pymysql
import time

MYSQL_HOST = "ihubrobotics.mysql.pythonanywhere-services.com"
MYSQL_USER = "ihubrobotics"
MYSQL_PASSWORD = "Pharmaproject@2025"
MYSQL_PORT = 3306

def force_kill_all_connections():
    print("🔄 Attempting to free all MySQL connections...")
    try:
        # Connect to MySQL information_schema to view all processes
        connection = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            port=MYSQL_PORT,
            database='information_schema',
            connect_timeout=10
        )

        cursor = connection.cursor()
        cursor.execute("SHOW FULL PROCESSLIST;")
        processes = cursor.fetchall()

        if not processes:
            print("✅ No active processes found.")
            return

        killed = 0
        for proc in processes:
            pid = proc[0]
            user = proc[1]
            command = proc[4]
            if user == MYSQL_USER and command != 'Sleep':
                try:
                    cursor.execute(f"KILL {pid};")
                    print(f"💀 Killed process ID {pid}")
                    killed += 1
                except Exception as e:
                    print(f"⚠️ Failed to kill process {pid}: {e}")

        connection.commit()
        print(f"✅ Killed {killed} active MySQL processes.")
        cursor.close()
        connection.close()

    except pymysql.err.OperationalError as e:
        print(f"❌ Operational Error: {e}")
        if "max_user_connections" in str(e):
            print("\n⚠️ MySQL has reached the connection limit.")
            print("Try these steps manually:")
            print("1️⃣ Go to PythonAnywhere Dashboard → Consoles tab.")
            print("2️⃣ Manually stop all active consoles.")
            print("3️⃣ Go to Web tab → Reload your app.")
            print("4️⃣ Run this script again after 2-3 minutes.")
    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")

if __name__ == "__main__":
    force_kill_all_connections()