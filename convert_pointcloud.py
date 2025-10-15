#!/usr/bin/env python3
"""
Script per convertire e ottimizzare file point cloud LAS/PCD per Cesium
Converte i file in formato semplificato e georeferenziato
"""

import os
import sys
import json
import numpy as np
from pathlib import Path

def install_requirements():
    """Installa le librerie necessarie"""
    import subprocess
    packages = ['laspy', 'open3d', 'numpy']

    for package in packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            print(f"Installando {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])

def convert_las_file(input_path, output_dir, center_lat=40.8521, center_lon=14.2685):
    """Converte file LAS in formato JSON semplificato per Cesium"""
    try:
        import laspy
    except ImportError:
        print("Errore: laspy non installato. Esegui: pip install laspy")
        return None

    print(f"Convertendo {input_path}...")

    # Leggi file LAS
    las_file = laspy.read(input_path)

    # Estrai coordinate e attributi
    x = las_file.x
    y = las_file.y
    z = las_file.z

    # Attributi opzionali
    intensity = getattr(las_file, 'intensity', None)
    classification = getattr(las_file, 'classification', None)

    print(f"Punti originali: {len(x):,}")

    # Calcola bounds originali
    bounds = {
        'min_x': float(np.min(x)),
        'max_x': float(np.max(x)),
        'min_y': float(np.min(y)),
        'max_y': float(np.max(y)),
        'min_z': float(np.min(z)),
        'max_z': float(np.max(z))
    }

    # Normalizza coordinate al centro del dataset
    center_x = (bounds['min_x'] + bounds['max_x']) / 2
    center_y = (bounds['min_y'] + bounds['max_y']) / 2
    center_z = bounds['min_z']  # Base al terreno

    # Calcola scala automatica
    range_x = bounds['max_x'] - bounds['min_x']
    range_y = bounds['max_y'] - bounds['min_y']
    max_range = max(range_x, range_y)
    scale = 0.0001 / max_range if max_range > 0 else 0.000001

    # Sottocampiona MOLTO per test (max 1000 punti)
    max_points = 1000  # MOLTO ridotto per test veloce
    step = max(1, len(x) // max_points)

    # Crea dataset convertito
    converted_points = []

    for i in range(0, len(x), step):
        # Normalizza coordinate
        norm_x = x[i] - center_x
        norm_y = y[i] - center_y
        height = max(0, z[i] - center_z)

        # Converti in coordinate geografiche
        lon = center_lon + (norm_x * scale)
        lat = center_lat + (norm_y * scale)

        point = {
            'lon': float(lon),
            'lat': float(lat),
            'height': float(height),
        }

        # Aggiungi attributi se disponibili
        if intensity is not None:
            point['intensity'] = int(intensity[i])

        if classification is not None:
            point['classification'] = int(classification[i])

        converted_points.append(point)

    # Crea metadati
    metadata = {
        'source_file': os.path.basename(input_path),
        'total_points': len(x),
        'converted_points': len(converted_points),
        'original_bounds': bounds,
        'geographic_center': {'lat': center_lat, 'lon': center_lon},
        'scale_factor': scale,
        'max_height': float(np.max(z) - center_z)
    }

    # Salva file convertito
    output_file = output_dir / f"{Path(input_path).stem}_converted.json"

    output_data = {
        'metadata': metadata,
        'points': converted_points
    }

    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"✅ Convertito: {len(converted_points):,} punti salvati in {output_file}")
    return output_file

def convert_pcd_file(input_path, output_dir, center_lat=40.8521, center_lon=14.2685):
    """Converte file PCD in formato JSON per Cesium"""
    try:
        import open3d as o3d
    except ImportError:
        print("Errore: open3d non installato. Esegui: pip install open3d")
        return None

    print(f"Convertendo {input_path}...")

    # Leggi file PCD
    pcd = o3d.io.read_point_cloud(str(input_path))
    points = np.asarray(pcd.points)
    colors = np.asarray(pcd.colors) if pcd.has_colors() else None

    print(f"Punti originali: {len(points):,}")

    if len(points) == 0:
        print("❌ Nessun punto trovato nel file PCD")
        return None

    # Calcola bounds
    bounds = {
        'min_x': float(np.min(points[:, 0])),
        'max_x': float(np.max(points[:, 0])),
        'min_y': float(np.min(points[:, 1])),
        'max_y': float(np.max(points[:, 1])),
        'min_z': float(np.min(points[:, 2])),
        'max_z': float(np.max(points[:, 2]))
    }

    # Normalizza
    center_x = (bounds['min_x'] + bounds['max_x']) / 2
    center_y = (bounds['min_y'] + bounds['max_y']) / 2
    center_z = bounds['min_z']

    # Scala
    range_x = bounds['max_x'] - bounds['min_x']
    range_y = bounds['max_y'] - bounds['min_y']
    max_range = max(range_x, range_y)
    scale = 0.0001 / max_range if max_range > 0 else 0.000001

    # Sottocampiona
    max_points = 50000
    step = max(1, len(points) // max_points)

    converted_points = []

    for i in range(0, len(points), step):
        point = points[i]

        # Normalizza e converti
        norm_x = point[0] - center_x
        norm_y = point[1] - center_y
        height = max(0, point[2] - center_z)

        lon = center_lon + (norm_x * scale)
        lat = center_lat + (norm_y * scale)

        converted_point = {
            'lon': float(lon),
            'lat': float(lat),
            'height': float(height),
        }

        # Aggiungi colori se disponibili
        if colors is not None:
            converted_point['r'] = float(colors[i][0])
            converted_point['g'] = float(colors[i][1])
            converted_point['b'] = float(colors[i][2])

        converted_points.append(converted_point)

    # Metadati
    metadata = {
        'source_file': os.path.basename(input_path),
        'total_points': len(points),
        'converted_points': len(converted_points),
        'original_bounds': bounds,
        'geographic_center': {'lat': center_lat, 'lon': center_lon},
        'scale_factor': scale,
        'max_height': float(bounds['max_z'] - center_z),
        'has_colors': colors is not None
    }

    # Salva
    output_file = output_dir / f"{Path(input_path).stem}_converted.json"

    output_data = {
        'metadata': metadata,
        'points': converted_points
    }

    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"✅ Convertito: {len(converted_points):,} punti salvati in {output_file}")
    return output_file

def main():
    """Funzione principale"""
    print("=== CONVERTITORE POINT CLOUD PER CESIUM ===\n")

    # Installa dipendenze se necessario
    install_requirements()

    # Directory di input (modifica se necessario)
    input_dir = Path("OneDrive_1_09-09-2025")
    output_dir = Path("converted_pointclouds")

    if not input_dir.exists():
        print(f"❌ Cartella {input_dir} non trovata!")
        print("Modifica il percorso nel file o sposta i file LAS/PCD qui.")
        return

    # Crea directory output
    output_dir.mkdir(exist_ok=True)

    # Coordinate centro (modifica per la tua area)
    center_lat = 40.8521  # Latitudine centro
    center_lon = 14.2685  # Longitudine centro

    print(f"Directory input: {input_dir}")
    print(f"Directory output: {output_dir}")
    print(f"Centro geografico: {center_lat}, {center_lon}")
    print()

    # Trova file da convertire
    las_files = list(input_dir.rglob("*.las")) + list(input_dir.rglob("*.laz"))
    pcd_files = list(input_dir.rglob("*.pcd"))

    print(f"Trovati {len(las_files)} file LAS/LAZ e {len(pcd_files)} file PCD")
    print()

    converted_files = []

    # Converti file LAS/LAZ
    for las_file in las_files:
        try:
            output_file = convert_las_file(las_file, output_dir, center_lat, center_lon)
            if output_file:
                converted_files.append(output_file)
        except Exception as e:
            print(f"❌ Errore convertendo {las_file}: {e}")

    # Converti file PCD
    for pcd_file in pcd_files:
        try:
            output_file = convert_pcd_file(pcd_file, output_dir, center_lat, center_lon)
            if output_file:
                converted_files.append(output_file)
        except Exception as e:
            print(f"❌ Errore convertendo {pcd_file}: {e}")

    print(f"\n=== CONVERSIONE COMPLETATA ===")
    print(f"File convertiti: {len(converted_files)}")

    if converted_files:
        print(f"File salvati in: {output_dir}")
        print("\nPer usare i file convertiti:")
        print("1. Carica i file .json invece dei .las/.pcd")
        print("2. Modifica index-alberi.html per leggere JSON")
        print("3. I file JSON sono già ottimizzati e geo-referenziati")

if __name__ == "__main__":
    main()