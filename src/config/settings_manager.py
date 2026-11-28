"""
src/config/settings_manager.py
Módulo responsable de la persistencia local de configuraciones (settings.json)
y catálogo de formatos de archivos fotográficos (formats.json).
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any


def _get_project_root() -> Path:
    """
    Determina la ruta base para la carpeta config/.
    Compatible tanto con ejecución en código fuente como con ejecutable PyInstaller (--onefile / --onedir).
    """
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        if exe_dir.name.lower() == "dist" and (exe_dir.parent / "config").exists():
            return exe_dir.parent
        return exe_dir
    return Path(__file__).resolve().parent.parent.parent


# Rutas de los archivos de configuración
PROJECT_ROOT = _get_project_root()
CONFIG_DIR = PROJECT_ROOT / "config"
SETTINGS_FILE = CONFIG_DIR / "settings.json"
FORMATS_FILE = CONFIG_DIR / "formats.json"


def get_icon_path() -> Path:
    """
    Devuelve la ruta al icono de la aplicación (assets/icon.ico),
    compatible con ejecución desde código fuente y PyInstaller (--onefile).
    """
    if hasattr(sys, "_MEIPASS"):
        bundled_icon = Path(getattr(sys, "_MEIPASS")) / "assets" / "icon.ico"
        if bundled_icon.exists():
            return bundled_icon
    return PROJECT_ROOT / "assets" / "icon.ico"


def apply_window_icon(window) -> None:
    """
    Aplica el icono de la aplicación a una ventana Tkinter/CustomTkinter
    usando las métricas nativas High-DPI de Windows (WM_SETICON) para evitar que se vea borroso.
    """
    icon_path = get_icon_path()
    if not icon_path.exists():
        return

    try:
        window.iconbitmap(str(icon_path))
    except Exception:
        pass

    if sys.platform == "win32":
        try:
            import ctypes
            user32 = ctypes.windll.user32
            window.update_idletasks()
            hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()

            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x0010

            sm_cxsmicon = user32.GetSystemMetrics(49) or 24
            sm_cysmicon = user32.GetSystemMetrics(50) or 24
            sm_cxicon = user32.GetSystemMetrics(11) or 48
            sm_cyicon = user32.GetSystemMetrics(12) or 48

            hicon_small = user32.LoadImageW(0, str(icon_path), IMAGE_ICON, sm_cxsmicon, sm_cysmicon, LR_LOADFROMFILE)
            hicon_big = user32.LoadImageW(0, str(icon_path), IMAGE_ICON, sm_cxicon, sm_cyicon, LR_LOADFROMFILE)

            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
            if hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_big)
        except Exception:
            pass

DEFAULT_SETTINGS = {
    "last_directory": "",
    "selected_extensions": ["CR3", "XMP"],
    "default_action": "copy",
    "appearance_mode": "Light"
}

DEFAULT_FORMATS = {
    "available_formats": [
        "CR3", "CR2", "NEF", "ARW", "RAF", "DNG",
        "ORF", "RW2", "PEF", "SRW", "RAW", "XMP", "JPG", "JPEG"
    ]
}


def _ensure_config_dir_exists():
    """Crea la carpeta /config si no existe."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_settings() -> Dict[str, Any]:
    """
    Carga las preferencias del usuario desde settings.json.
    Si el archivo no existe o se corrompe, retorna los valores por defecto.
    """
    _ensure_config_dir_exists()
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Combinar con valores por defecto por si falta alguna clave
            settings = DEFAULT_SETTINGS.copy()
            settings.update(data)
            return settings
    except Exception:
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: Dict[str, Any]) -> bool:
    """
    Guarda las preferencias del usuario en settings.json.
    """
    _ensure_config_dir_exists()
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def load_formats() -> List[str]:
    """
    Carga la lista de formatos disponibles desde formats.json.
    """
    _ensure_config_dir_exists()
    if not FORMATS_FILE.exists():
        save_formats(DEFAULT_FORMATS["available_formats"])
        return DEFAULT_FORMATS["available_formats"].copy()

    try:
        with open(FORMATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("available_formats", DEFAULT_FORMATS["available_formats"].copy())
    except Exception:
        return DEFAULT_FORMATS["available_formats"].copy()


def save_formats(formats_list: List[str]) -> bool:
    """
    Guarda la lista de formatos disponibles en formats.json.
    """
    _ensure_config_dir_exists()
    try:
        # Normalizar a mayúsculas sin duplicados manteniendo el orden
        clean_formats = []
        seen = set()
        for fmt in formats_list:
            fmt_clean = fmt.strip().lstrip(".").upper()
            if fmt_clean and fmt_clean not in seen:
                seen.add(fmt_clean)
                clean_formats.append(fmt_clean)

        data = {"available_formats": clean_formats}
        with open(FORMATS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def add_custom_format(new_format: str) -> List[str]:
    """
    Añade un nuevo formato personalizado (ej: 'PSD') a formats.json.
    """
    formats = load_formats()
    clean_fmt = new_format.strip().lstrip(".").upper()
    if clean_fmt and clean_fmt not in formats:
        formats.append(clean_fmt)
        save_formats(formats)
    return formats
