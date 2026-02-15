import subprocess
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

scripts = [
    "scripts/03_export_fact_bi.py",
    "scripts/05_export_dim_ejecutivo.py",
    "scripts/07_export_dim_usuarios.py"
]

for script in scripts:
    print(f"\nEjecutando {script}...")
    subprocess.run(["python", script], check=True)

print("\nETL finalizado correctamente.")
