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

DEFAULT_SETTINGS = {
    "last_directory": "",
    "selected_extensions": ["CR3", "XMP"],
    "default_action": "copy"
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
