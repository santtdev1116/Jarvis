import os
import sys
import json
import requests
import tkinter as tk
from tkinter import filedialog, messagebox
import winreg as reg # Nativo, no falla

CARPETA_DESTINO = r"C:\Program Files\Jarvis"
ARCHIVO_CONFIG = os.path.join(CARPETA_DESTINO, "settings.inf")
URL_DRIVE_EXE = "https://drive.google.com/file/d/1wqEjSjU56WwBgEoLT79AeF9nCOpp0-_a/view?usp=drive_link"

def crear_acceso_directo_win8(ruta_exe):
    """Crea un acceso directo usando un pequeño script de VBScript (Nativo de Win8)"""
    ruta_lnks = os.path.join(os.path.expanduser("~"), "Desktop", "Jarvis.lnk")
    vbs_script = f'''
    Set oWS = WScript.CreateObject("WScript.Shell")
    sLinkFile = "{ruta_lnks}"
    Set oLink = oWS.CreateShortcut(sLinkFile)
    oLink.TargetPath = "{ruta_exe}"
    oLink.WorkingDirectory = "{CARPETA_DESTINO}"
    oLink.Save
    '''
    temp_vbs = "temp_shortcut.vbs"
    with open(temp_vbs, "w") as f:
        f.write(vbs_script)
    os.system(f"cscript //nologo {temp_vbs}")
    os.remove(temp_vbs)

def configurar_inicio_win8(ruta_exe, activar):
    """Escribe directamente en el Registro de Windows 8"""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    try:
        key = reg.OpenKey(reg.HKEY_CURRENT_USER, key_path, 0, reg.KEY_SET_VALUE)
        if activar:
            # En Win8 es mejor poner la ruta entre comillas por los espacios
            reg.SetValueEx(key, "JarvisSystem", 0, reg.REG_SZ, f'"{ruta_exe}"')
        else:
            try:
                reg.DeleteValue(key, "JarvisSystem")
            except: pass
        reg.CloseKey(key)
    except Exception as e:
        print(f"Error de Registro: {e}")

def instalar():
    if not os.path.exists(CARPETA_DESTINO):
        try:
            os.makedirs(CARPETA_DESTINO)
        except:
            messagebox.showerror("Error", "¡Necesitas ejecutar como ADMINISTRADOR!")
            return

    exe_path = os.path.join(CARPETA_DESTINO, "jarvis.exe")

    try:
        # Descarga (Asegúrate de tener instalada la librería 'requests')
        r = requests.get(URL_DRIVE_EXE, stream=True)
        with open(exe_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

        # Configuración
        config = {
            "URL1": entry_u1.get(),
            "URL2": entry_u2.get(),
            "APP": entry_app.get().replace("/", "\\")
        }
        with open(ARCHIVO_CONFIG, "w") as f:
            json.dump(config, f)

        # Acciones de Sistema
        crear_acceso_directo_win8(exe_path)
        if var_inicio.get():
            configurar_inicio_win8(exe_path, True)

        messagebox.showinfo("Jarvis", "Instalación completada en Windows 8.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# --- Interfaz Simple ---
root = tk.Tk()
root.title("Instalador Jarvis (Especial Win 8)")
root.geometry("400x400")

tk.Label(root, text="URL 1:").pack()
entry_u1 = tk.Entry(root, width=40); entry_u1.pack()

tk.Label(root, text="URL 2:").pack()
entry_u2 = tk.Entry(root, width=40); entry_u2.pack()

tk.Label(root, text="App Path:").pack()
entry_app = tk.Entry(root, width=40); entry_app.pack()

var_inicio = tk.BooleanVar()
tk.Checkbutton(root, text="Iniciar con Windows 8", variable=var_inicio).pack(pady=10)

tk.Button(root, text="INSTALAR AHORA", command=instalar, bg="navy", fg="white").pack(pady=20)

root.mainloop()