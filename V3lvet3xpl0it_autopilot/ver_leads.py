import sqlite3

conn = sqlite3.connect("leads.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM leads")
leads = cursor.fetchall()

print("Leads guardados en la base de datos:")
for lead in leads:
    print(lead)

conn.close()