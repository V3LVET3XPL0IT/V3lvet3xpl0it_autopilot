import sqlite3

conn = sqlite3.connect("leads.db")
cursor = conn.cursor()

# Borramos todos los datos de la tabla leads
cursor.execute("DELETE FROM leads")
conn.commit()

# Revisamos que esté vacía
cursor.execute("SELECT COUNT(*) FROM leads")
count = cursor.fetchone()[0]
conn.close()

print(f"✅ Base de datos limpiada. Ahora tienes {count} leads registrados.")