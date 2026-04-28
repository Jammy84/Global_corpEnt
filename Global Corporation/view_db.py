import sqlite3

conn = sqlite3.connect('instance/database.db')
cursor = conn.cursor()

# Liste des tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("=== TABLES ===")
for table in tables:
    print(f"\n--- {table[0]} ---")
    # Escape table names with reserved keywords
    table_name = f'"{table[0]}"' if table[0].lower() in ['transaction', 'user', 'order'] else table[0]
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    # Obtenir les noms des colonnes
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]
    print(f"Colonnes: {columns}")
    for row in rows:
        print(row)

conn.close()