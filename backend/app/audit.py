from database import get_db_connection

def log_system_action(admin_id: int, action: str, details: str, ip_address: str = "Sistem"):
    """Sistemdeki her bir xirda emeliyyati bazaya yazir"""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO system_audit_logs (admin_id, action, details, ip_address) 
            VALUES (%s, %s, %s, %s)
        """, (admin_id, action, details, ip_address))
        conn.commit()
    except Exception as e:
        print(f"Audit Log xetasi: {e}")
    finally:
        cur.close()
        conn.close()
