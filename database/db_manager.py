import sqlite3
import hashlib

class DatabaseManager:
    def __init__(self, db_name="parking_system.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pricing_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_type TEXT UNIQUE NOT NULL,
                first_hour_rate REAL NOT NULL,
                extra_hour_rate REAL NOT NULL,
                daily_max_rate REAL NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parking_spots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                spot_code TEXT UNIQUE NOT NULL,
                zone TEXT NOT NULL,
                vehicle_type TEXT NOT NULL,
                status TEXT DEFAULT 'Available'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bank_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bank_name TEXT NOT NULL,
                beneficiary_name TEXT NOT NULL,
                account_number TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate_number TEXT UNIQUE NOT NULL,
                owner_name TEXT NOT NULL,
                phone TEXT,
                spot_id INTEGER,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (spot_id) REFERENCES parking_spots(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_code TEXT UNIQUE NOT NULL,
                plate_number TEXT NOT NULL,
                vehicle_type TEXT NOT NULL,
                spot_id INTEGER NOT NULL,
                entry_time TEXT NOT NULL,
                exit_time TEXT,
                total_amount REAL DEFAULT 0.0,
                payment_status TEXT DEFAULT 'Pending',
                payment_method TEXT DEFAULT 'Cash',
                transaction_id TEXT UNIQUE,
                receipt_image_path TEXT,
                cashier_id INTEGER NOT NULL,
                FOREIGN KEY (spot_id) REFERENCES parking_spots(id),
                FOREIGN KEY (cashier_id) REFERENCES users(id)
            )
        """)

        conn.commit()
        self._seed_initial_data(cursor, conn)
        conn.close()

    def _seed_initial_data(self, cursor, conn):
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, full_name) VALUES (?, ?, ?, ?)",
                ("admin", admin_pass, "Admin", "System Administrator")
            )

        cursor.execute("SELECT COUNT(*) FROM bank_settings")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO bank_settings (bank_name, beneficiary_name, account_number, is_active) VALUES (?, ?, ?, ?)",
                ("Bank of Khartoum (Bankak)", "Smart Parking Co.", "1234567", 1)
            )

        cursor.execute("SELECT COUNT(*) FROM pricing_rules")
        if cursor.fetchone()[0] == 0:
            rules = [
                ("Sedan", 1000.0, 500.0, 5000.0),
                ("SUV", 1500.0, 800.0, 7500.0),
                ("Truck", 2500.0, 1500.0, 12000.0)
            ]
            cursor.executemany(
                "INSERT INTO pricing_rules (vehicle_type, first_hour_rate, extra_hour_rate, daily_max_rate) VALUES (?, ?, ?, ?)",
                rules
            )

        cursor.execute("SELECT COUNT(*) FROM parking_spots")
        if cursor.fetchone()[0] == 0:
            spots = []
            for i in range(1, 11):
                spots.append((f"A-{i:02d}", "Zone A", "Sedan", "Available"))
            for i in range(1, 11):
                spots.append((f"B-{i:02d}", "Zone B", "SUV", "Available"))
            cursor.executemany(
                "INSERT INTO parking_spots (spot_code, zone, vehicle_type, status) VALUES (?, ?, ?, ?)",
                spots
            )
        conn.commit()

    def verify_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        pass_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username, pass_hash)
        )
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None

    def get_dashboard_stats(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM parking_spots")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM parking_spots WHERE status = 'Available'")
        available = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM parking_spots WHERE status = 'Occupied'")
        occupied = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) 
            FROM tickets 
            WHERE payment_status = 'Paid' AND date(exit_time) = date('now', 'localtime')
        """)
        revenue = cursor.fetchone()[0]
        
        conn.close()
        return {
            "total": total,
            "available": available,
            "occupied": occupied,
            "revenue": revenue
        }

    def get_all_spots_with_active_tickets(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.*, t.plate_number, t.ticket_code, t.entry_time
            FROM parking_spots s
            LEFT JOIN tickets t ON s.id = t.spot_id AND t.payment_status = 'Pending'
            ORDER BY s.zone, s.spot_code
        """)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
