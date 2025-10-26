import pymysql
import time

# === MySQL Configuration ===
MYSQL_HOST = "ihubrobotics.mysql.pythonanywhere-services.com"
MYSQL_USER = "ihubrobotics"
MYSQL_PASSWORD = "Pharmaproject@2025"
MYSQL_PORT = 3306

def kill_all_mysql_processes():
    try:
        print("🔗 Connecting to MySQL...")
        conn = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            port=MYSQL_PORT
        )
        cursor = conn.cursor()
        print("✅ Connected successfully!\n")

        # Show all processes
        cursor.execute("SHOW PROCESSLIST;")
        processes = cursor.fetchall()

        if not processes:
            print("⚙️ No active MySQL processes found.")
            return

        print(f"🧠 Found {len(processes)} processes. Killing them...\n")

        killed_count = 0
        for process in processes:
            process_id = process[0]
            user = process[1]

            # Kill only your own user's processes
            if user == MYSQL_USER:
                try:
                    cursor.execute(f"KILL {process_id};")
                    killed_count += 1
                    print(f"💀 Killed process ID: {process_id}")
                except Exception as e:
                    print(f"⚠️ Could not kill process {process_id}: {e}")

        conn.commit()
        print(f"\n✅ Successfully killed {killed_count} processes for user '{MYSQL_USER}'.")
        cursor.close()
        conn.close()

    except pymysql.err.OperationalError as e:
        if e.args[0] == 1226:
            print("❌ Cannot connect: max_user_connections reached (error 1226).")
            print("➡️ Try reloading your web app from PythonAnywhere’s Web tab to force-close all connections.")
        else:
            print(f"❌ MySQL OperationalError: {e}")
    except Exception as ex:
        print(f"⚠️ Unexpected error: {ex}")

if __name__ == "__main__":
    kill_all_mysql_processes()