#!/usr/bin/env python3
"""
Estrae un piccolo campione dal file LAS per test rapidi
"""

import laspy
import numpy as np
from pathlib import Path

def create_small_sample(input_las, output_las, max_points=10000):
    """Estrae un piccolo campione dal file LAS"""

    print(f"📂 Leggendo {input_las}...")
    las_file = laspy.read(input_las)

    total_points = len(las_file.x)
    print(f"📊 Punti totali: {total_points:,}")

    if total_points <= max_points:
        print(f"✅ File già piccolo, copio tutto")
        step = 1
    else:
        step = max(1, total_points // max_points)
        print(f"🎯 Campionamento: 1 ogni {step} punti")

    # Estrai campione
    sample_indices = np.arange(0, total_points, step)
    sample_size = len(sample_indices)

    print(f"✂️ Creando campione di {sample_size:,} punti...")

    # Crea nuovo file LAS
    header = laspy.LasHeader(point_format=las_file.header.point_format, version=las_file.header.version)
    header.scales = las_file.header.scales
    header.offsets = las_file.header.offsets

    # Crea nuovo LAS con campione
    new_las = laspy.LasData(header)

    # Ridimensiona agli indici campione
    new_las.resize(sample_size)

    # Copia coordinate campionate
    new_las.x = las_file.x[sample_indices]
    new_las.y = las_file.y[sample_indices]
    new_las.z = las_file.z[sample_indices]

    # Copia attributi se presenti
    if hasattr(las_file, 'intensity'):
        new_las.intensity = las_file.intensity[sample_indices]

    if hasattr(las_file, 'classification'):
        new_las.classification = las_file.classification[sample_indices]

    if hasattr(las_file, 'red'):
        new_las.red = las_file.red[sample_indices]
        new_las.green = las_file.green[sample_indices]
        new_las.blue = las_file.blue[sample_indices]

    # Salva
    print(f"💾 Salvando in {output_las}...")
    new_las.write(output_las)

    print(f"✅ Campione creato: {sample_size:,} punti in {output_las}")
    return output_las

def main():
    input_file = "OneDrive_1_09-09-2025/GEMMA - RGB - 5 Giugno - GINKGO - Agraria-pc/pointcloud_las/cloud_merged.las"
    output_file = "ginkgo_sample_10k.las"

    if not Path(input_file).exists():
        print(f"❌ File {input_file} non trovato!")
        return

    try:
        create_small_sample(input_file, output_file, max_points=10000)
        print(f"\n🎯 Test ora con: py3dtiles convert {output_file}")
    except Exception as e:
        print(f"❌ Errore: {e}")

if __name__ == "__main__":
    main()