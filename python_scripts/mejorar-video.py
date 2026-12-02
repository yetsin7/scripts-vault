import os
import re
import subprocess
import tkinter as tk
from tkinter import filedialog
from tqdm import tqdm


# ==========================
# CONFIGURACIÓN EDITABLE
# ==========================

# Resolución de salida:
# 1920:1080 = Full HD
# 1280:720 = HD
# 3840:2160 = 4K
RESOLUCION_SALIDA = "1920:1080"

# Calidad H.264:
# Menor número = mejor calidad y archivo más pesado
# Recomendado:
# 18 = muy alta calidad
# 20 = alta calidad
# 23 = calidad normal
CRF_CALIDAD = "18"

# Velocidad de conversión:
# ultrafast, fast, medium, slow, veryslow
# slower = mejor compresión pero tarda más
PRESET_H264 = "slow"

# Nombre final del video
NOMBRE_SALIDA = "video_mejorado_1080p.mp4"


def seleccionar_video():
    root = tk.Tk()
    root.withdraw()

    archivo = filedialog.askopenfilename(
        title="Selecciona el video que quieres mejorar",
        filetypes=[
            ("Videos", "*.mp4 *.mkv *.avi *.mov *.wmv *.flv *.webm"),
            ("Todos los archivos", "*.*")
        ]
    )

    return archivo


def seleccionar_carpeta_salida():
    root = tk.Tk()
    root.withdraw()

    carpeta = filedialog.askdirectory(
        title="Selecciona la carpeta donde se guardará el video"
    )

    return carpeta


def obtener_duracion(video):
    comando = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video
    ]

    resultado = subprocess.run(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    return float(resultado.stdout.strip())


def convertir_video(video_entrada, video_salida):
    duracion_total = obtener_duracion(video_entrada)

    comando = [
        "ffmpeg",
        "-i", video_entrada,

        # Escalado a la resolución elegida
        "-vf", f"scale={RESOLUCION_SALIDA}:flags=lanczos",

        # Codec H.264
        "-c:v", "libx264",
        "-preset", PRESET_H264,
        "-crf", CRF_CALIDAD,

        # Audio en AAC
        "-c:a", "aac",
        "-b:a", "192k",

        # Mejor compatibilidad con reproductores
        "-movflags", "+faststart",

        # Sobrescribir si ya existe
        "-y",
        video_salida
    ]

    proceso = subprocess.Popen(
        comando,
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
        universal_newlines=True
    )

    barra = tqdm(
        total=duracion_total,
        unit="seg",
        desc="Convirtiendo video",
        ncols=100
    )

    tiempo_anterior = 0

    for linea in proceso.stderr:
        match = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", linea)

        if match:
            horas = int(match.group(1))
            minutos = int(match.group(2))
            segundos = float(match.group(3))

            tiempo_actual = horas * 3600 + minutos * 60 + segundos
            avance = tiempo_actual - tiempo_anterior

            if avance > 0:
                barra.update(avance)
                tiempo_anterior = tiempo_actual

    proceso.wait()
    barra.close()

    if proceso.returncode == 0:
        print("\nConversión terminada correctamente.")
        print(f"Video guardado en:\n{video_salida}")
    else:
        print("\nOcurrió un error durante la conversión.")


def main():
    print("Selecciona el video que quieres mejorar...")
    video_entrada = seleccionar_video()

    if not video_entrada:
        print("No seleccionaste ningún video.")
        return

    print("Selecciona la carpeta de salida...")
    carpeta_salida = seleccionar_carpeta_salida()

    if not carpeta_salida:
        print("No seleccionaste carpeta de salida.")
        return

    video_salida = os.path.join(carpeta_salida, NOMBRE_SALIDA)

    print("\nVideo seleccionado:")
    print(video_entrada)

    print("\nEl video mejorado se guardará en:")
    print(video_salida)

    convertir_video(video_entrada, video_salida)


if __name__ == "__main__":
    main()