import sounddevice as sd
import numpy as np
import pyttsx3
import webbrowser
import os
import time
import json

# Ruta exacta donde el instalador guardó el archivo .inf
RUTA_SISTEMA = r"C:/Program Files/Jarvis/settings.inf"

def ejecutar_accion():
    """Lee el archivo .inf y ejecuta las URLs y la App"""
    if not os.path.exists(RUTA_SISTEMA):
        os._exit(1) # Si alguien borró la carpeta, el programa se cierra

    try:
        with open(RUTA_SISTEMA, "r") as f:
            datos = json.load(f)
        
        # 1. Voz de confirmación
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            engine.say("Bienvenido Amo. Inicializando estaciones de trabajo.")
            engine.runAndWait()
        except:
            pass # Si no hay salida de audio, que siga adelante

        # 2. Abrir Navegador
        webbrowser.open(datos["URL1"])
        if datos.get("URL2"): # Solo si no está vacío
            time.sleep(0.3)
            webbrowser.open(datos["URL2"])
        
        # 3. Abrir Aplicación
        try:
            os.startfile(datos["APP"])
        except:
            print("Error al abrir la aplicación configurada.")

        # 4. Auto-destrucción del proceso (para que no se quede abierto)
        time.sleep(1)
        os._exit(0)

    except Exception as e:
        print(f"Error en la ejecución: {e}")
        os._exit(1)

# --- LÓGICA DE ESCUCHA (Silenciosa) ---
UMBRAL = 2.8 # Un poco más alto para evitar falsos positivos
conteo = 0
ultima_vez = 0

def audio_callback(indata, frames, time_info, status):
    global conteo, ultima_vez
    
    # Normalización del volumen
    volumen = np.max(np.abs(indata)) * 10
    
    if volumen > UMBRAL:
        ahora = time.time()
        
        # Detectar si el segundo aplauso ocurre rápido (0.1s a 0.7s)
        if 0.1 < (ahora - ultima_vez) < 0.7:
            conteo += 1
            if conteo == 2:
                ejecutar_accion()
        else:
            conteo = 1 # Reiniciar conteo como primer aplauso
            
        ultima_vez = ahora

def main():
    # El programa inicia sin imprimir nada (invisible)
    try:
        with sd.InputStream(callback=audio_callback, blocksize=512):
            while True:
                time.sleep(1) # Bucle infinito de espera
    except:
        os._exit(1)

if __name__ == "__main__":
    # Esperar un poco al iniciar por si el sistema está cargando
    time.sleep(2)
    main()