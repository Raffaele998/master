#!/usr/bin/env python3
"""
Script per tagliare file LAS e isolare l'albero monumentale
"""
import laspy
import numpy as np
import sys

def print_summary(las):
    """Stampa statistiche del file LAS"""
    print("\n=== INFORMAZIONI FILE LAS ===")
    print(f"Numero totale punti: {len(las.points):,}")
    print(f"\nBounding Box:")
    print(f"  X: {las.header.x_min:.2f} -> {las.header.x_max:.2f} (range: {las.header.x_max - las.header.x_min:.2f}m)")
    print(f"  Y: {las.header.y_min:.2f} -> {las.header.y_max:.2f} (range: {las.header.y_max - las.header.y_min:.2f}m)")
    print(f"  Z: {las.header.z_min:.2f} -> {las.header.z_max:.2f} (range: {las.header.z_max - las.header.z_min:.2f}m)")
    print(f"\nCentro approssimativo:")
    print(f"  X: {(las.header.x_min + las.header.x_max) / 2:.2f}")
    print(f"  Y: {(las.header.y_min + las.header.y_max) / 2:.2f}")
    print(f"  Z: {(las.header.z_min + las.header.z_max) / 2:.2f}")

def crop_las(input_file, output_file, xmin, xmax, ymin, ymax, zmin=None, zmax=None):
    """Taglia il file LAS usando un bounding box"""

    print(f"\n=== CARICAMENTO FILE ===")
    print(f"Input: {input_file}")
    las = laspy.read(input_file)

    print_summary(las)

    # Crea la maschera per filtrare i punti
    print(f"\n=== APPLICAZIONE CROP ===")
    print(f"Bounding box crop:")
    print(f"  X: {xmin} -> {xmax}")
    print(f"  Y: {ymin} -> {ymax}")

    mask = ((las.x >= xmin) & (las.x <= xmax) &
            (las.y >= ymin) & (las.y <= ymax))

    if zmin is not None and zmax is not None:
        print(f"  Z: {zmin} -> {zmax}")
        mask = mask & (las.z >= zmin) & (las.z <= zmax)

    # Applica il filtro
    print(f"\nPunti prima del crop: {len(las.points):,}")
    filtered_points = las.points[mask]
    print(f"Punti dopo il crop: {len(filtered_points):,}")
    print(f"Riduzione: {(1 - len(filtered_points)/len(las.points)) * 100:.1f}%")

    if len(filtered_points) == 0:
        print("\n⚠️  ATTENZIONE: Nessun punto trovato nel bounding box specificato!")
        print("Verifica le coordinate.")
        return False

    # Crea nuovo file LAS
    print(f"\n=== SALVATAGGIO FILE ===")
    las_cropped = laspy.LasData(las.header)
    las_cropped.points = filtered_points
    las_cropped.write(output_file)

    print(f"✓ File salvato: {output_file}")
    print(f"  Dimensione: {len(filtered_points):,} punti")

    return True

def interactive_mode(input_file):
    """Modalità interattiva per definire il bounding box"""

    print("\n" + "="*50)
    print("  CROP INTERATTIVO FILE LAS")
    print("="*50)

    las = laspy.read(input_file)
    print_summary(las)

    print("\n=== DEFINISCI BOUNDING BOX ===")
    print("Inserisci le coordinate del box che contiene l'albero:")

    try:
        xmin = float(input(f"X minimo [{las.header.x_min:.2f}]: ") or las.header.x_min)
        xmax = float(input(f"X massimo [{las.header.x_max:.2f}]: ") or las.header.x_max)
        ymin = float(input(f"Y minimo [{las.header.y_min:.2f}]: ") or las.header.y_min)
        ymax = float(input(f"Y massimo [{las.header.y_max:.2f}]: ") or las.header.y_max)

        use_z = input("Vuoi limitare anche Z? (s/n) [n]: ").lower() == 's'
        zmin, zmax = None, None
        if use_z:
            zmin = float(input(f"Z minimo [{las.header.z_min:.2f}]: ") or las.header.z_min)
            zmax = float(input(f"Z massimo [{las.header.z_max:.2f}]: ") or las.header.z_max)

        output_file = input("Nome file output [albero_tagliato.las]: ") or "albero_tagliato.las"

        # Assicurati che il file di output sia nella stessa directory
        if '/' not in output_file:
            import os
            output_file = os.path.join(os.path.dirname(input_file), output_file)

        crop_las(input_file, output_file, xmin, xmax, ymin, ymax, zmin, zmax)

    except KeyboardInterrupt:
        print("\n\nOperazione annullata.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Errore: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python crop_las.py <file.las> [xmin xmax ymin ymax] [zmin zmax]")
        print("\nEsempi:")
        print("  python crop_las.py input.las                          # Modalità interattiva")
        print("  python crop_las.py input.las 444580 444620 4518105 4518145")
        print("  python crop_las.py input.las 444580 444620 4518105 4518145 95 120")
        sys.exit(1)

    input_file = sys.argv[1]

    if len(sys.argv) == 2:
        # Modalità interattiva
        interactive_mode(input_file)
    elif len(sys.argv) >= 6:
        # Modalità con coordinate
        xmin, xmax = float(sys.argv[2]), float(sys.argv[3])
        ymin, ymax = float(sys.argv[4]), float(sys.argv[5])
        zmin, zmax = None, None

        if len(sys.argv) == 8:
            zmin, zmax = float(sys.argv[6]), float(sys.argv[7])

        output_file = f"pointcloud_las_canfora/albero_tagliato.las"
        crop_las(input_file, output_file, xmin, xmax, ymin, ymax, zmin, zmax)
    else:
        print("❌ Parametri non validi!")
        print("Uso: python crop_las.py <file.las> [xmin xmax ymin ymax] [zmin zmax]")
        sys.exit(1)
