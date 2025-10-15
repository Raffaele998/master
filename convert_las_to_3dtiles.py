#!/usr/bin/env python3
"""
Convertitore LAS → 3D Tiles ottimizzato per Cesium
Usa py3dtiles per creare veri tileset .pnts
"""

import os
import sys
import subprocess
from pathlib import Path

def install_requirements():
    """Installa py3dtiles e dipendenze"""
    packages = ['py3dtiles[las]', 'laspy', 'numpy']

    for package in packages:
        try:
            if package == 'py3dtiles[las]':
                import py3dtiles
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package} già installato")
        except ImportError:
            print(f"📦 Installando {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])

def convert_las_to_3dtiles(las_file_path, output_dir):
    """Converte file LAS in 3D Tiles usando py3dtiles"""

    las_file = Path(las_file_path)
    output_path = Path(output_dir)

    if not las_file.exists():
        print(f"❌ File {las_file} non trovato!")
        return False

    # Crea directory output
    output_path.mkdir(exist_ok=True)

    print(f"🔄 Convertendo {las_file.name} → 3D Tiles...")
    print(f"📁 Input: {las_file}")
    print(f"📁 Output: {output_path}")

    try:
        # Comando py3dtiles per conversione LAS
        py3dtiles_bin = Path(sys.executable).parent / 'py3dtiles'
        cmd = [
            str(py3dtiles_bin), 'convert',
            str(las_file),
            '--out', str(output_path),
            '--srs_in', '32633',  # UTM zone 33N
            '--srs_out', '4978',  # ECEF per Cesium
            '--verbose'
        ]

        print(f"🚀 Comando: {' '.join(cmd)}")

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print(f"✅ Conversione completata!")
            print(f"📄 Output:\n{result.stdout}")

            # Verifica tileset.json creato
            tileset_file = output_path / "tileset.json"
            if tileset_file.exists():
                print(f"✅ Tileset creato: {tileset_file}")
                return True
            else:
                print(f"⚠️ tileset.json non trovato in {output_path}")
                return False

        else:
            print(f"❌ Errore conversione:")
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ Errore: {e}")
        return False

def main():
    print("=== CONVERTITORE LAS → 3D TILES ===\n")

    # Installa dipendenze
    install_requirements()

    # File LAS da convertire
    if len(sys.argv) > 1:
        # Usa il file passato come argomento
        las_files = [sys.argv[1]]
    else:
        las_files = [
            "OneDrive_1_09-09-2025/GEMMA - RGB - 5 Giugno - GINKGO - Agraria-pc/pointcloud_las/cloud_merged.las",
            # "OneDrive_1_09-09-2025/GEMMA - RGB - 5 Giugno - GINKGO - Agraria-pc/pointcloud_las/cloud0.las"  # Commenta se troppo grande
        ]

    for las_file in las_files:
        las_path = Path(las_file)

        if not las_path.exists():
            print(f"⚠️ File {las_file} non trovato, salto...")
            continue

        # Directory output
        output_name = f"3dtiles_{las_path.stem}"
        output_dir = Path("converted_3dtiles") / output_name

        print(f"\n🎯 Processando: {las_path.name}")
        success = convert_las_to_3dtiles(las_path, output_dir)

        if success:
            print(f"✅ {las_path.name} convertito con successo!")
            print(f"📂 Tileset disponibile in: {output_dir}/tileset.json")
        else:
            print(f"❌ Conversione fallita per {las_path.name}")

    print("\n=== CONVERSIONE COMPLETATA ===")
    print("💡 Per usare i tileset:")
    print("1. Modifica index-simple.html per puntare al nuovo tileset.json")
    print("2. I nuovi 3D Tiles dovrebbero essere più compatibili con Cesium")

if __name__ == "__main__":
    main()