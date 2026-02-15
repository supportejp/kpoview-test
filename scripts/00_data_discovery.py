import pymysql
import os
from pathlib import Path
from datetime import datetime

# ==================================================
# CONFIGURACIÓN CONEXIÓN (AJUSTAR)
# ==================================================

DB_CONFIG = {
    "host": "localhost",        # cambiar si no es local
    "user": "root",             # tu usuario
    "password": "Agus0408$.",  # tu password
    "database": "kposervicesprod",      # nombre base datos
    "port": 3306,
    "cursorclass": pymysql.cursors.Cursor
}

# ==================================================
# CREAR ARCHIVO DE SALIDA
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data_discovery_output.txt"

def main():

    print("Conectando a MariaDB...")
    connection = pymysql.connect(**DB_CONFIG)

    try:
        with connection.cursor() as cursor:

            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

                f.write(f"DATA DISCOVERY - {datetime.now()}\n")
                f.write("=" * 60 + "\n\n")

                # ==================================================
                # LISTAR TABLAS
                # ==================================================
                cursor.execute("SHOW TABLES;")
                tables = cursor.fetchall()

                f.write("TABLAS EN BASE DE DATOS:\n")
                f.write("-" * 40 + "\n")

                table_list = [table[0] for table in tables]

                for table in table_list:
                    f.write(f"{table}\n")

                f.write("\n\n")

                # ==================================================
                # DESCRIBIR CADA TABLA
                # ==================================================
                for table in table_list:

                    f.write("=" * 60 + "\n")
                    f.write(f"ESTRUCTURA TABLA: {table}\n")
                    f.write("=" * 60 + "\n")

                    cursor.execute(f"DESCRIBE {table};")
                    columns = cursor.fetchall()

                    f.write(f"{'Field':25} {'Type':20} {'Null':5} {'Key':5} {'Default':10} {'Extra':10}\n")
                    f.write("-" * 90 + "\n")

                    for col in columns:
                        f.write(f"{col[0]:25} {col[1]:20} {col[2]:5} {col[3]:5} {str(col[4]):10} {col[5]:10}\n")

                    f.write("\n\n")

                print("Data discovery completado.")
                print(f"Archivo generado en: {OUTPUT_FILE}")

    finally:
        connection.close()

if __name__ == "__main__":
    main()
