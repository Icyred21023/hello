

import math
import threading
import tkinter as tk
from tkinter import ttk
import config
import tkinter.font as tkFont
from PIL import Image, ImageGrab,  ImageDraw, ImageChops
import os
import random
from RDMO import Match, RivalsDataMatchHistory as MatchHistory, Role, MatchHero
import sys
from fGui_Ui import SuperFrame, HeroImager
USED_HERO_BGS = []
DB = None
icon_idx =0
MANUAL_DEBUG = 1
import helpers
if not config.mobile_mode:
    from fonts_registry import register_ttf_private
#from main3 import HeroMatch
#import numpy as np
import config
bLiveDebug = False
bLiveDebug = config.debug_mode
print(f"\n⚠️ Debug Mode Enabled") if bLiveDebug else print("\n🛜  Live Lookup Mode")
bTrackerDebug = False
bTrackerNames = ["EyeingFlux", "AtlasCarried", "BicZilla", "Kaes", "ProfChloroform"]
bUseRivalsDataNames = True
#if bUseRivalsDataNames:
#    import curlRivals

RANK_FG = {
    "eternity": "#FAC4FF",
    "celestial": "#FAA141",
    "grandmaster": "#D3A7FB",
    "diamond": "#73b7fe",
    "platinum": "#3ABCD5",
    "gold": "#FCDA30",
    "silver": "#BBD5E1",
    "bronze": "#D98B6D",

}

HERO_SHORTNAME = {
    "Gorr The God Butcher": "Gorr God-Butcher",
    "Devil Dinosaur": "Devil Dinosaur",
    "Black Cat": "Black Cat",
    "White Fox": "White Fox",
    "Elsa Bloodstone": "Elsa Bloodstone",
    "Deadpool": "Deadpool",
    "Rogue": "Rogue",
    "Gambit": "Gambit",
    "Daredevil": "Daredevil",
    "Angela": "Angela",
    "Blade": "Blade",
    "Phoenix": "Phoenix",
    "Ultron": "Ultron",
    "Emma Frost": "Emma Frost",
    "The Thing": "The Thing",
    "Human Torch": "Human Torch",
    "Invisible Woman": "Invisible Woman",
    "Mister Fantastic": "Mister Fantastic",
    "Hawkeye": "Hawkeye",
    "Psylocke": "Psylocke",
    "Iron Fist": "Iron Fist",
    "Wolverine": "Wolverine",
    "Moon Knight": "Moon Knight",
    "Black Widow": "Black Widow",
    "Squirrel Girl": "Squirrel Girl",
    "Winter Soldier": "Winter Soldier",
    "Cloak & Dagger": "Cloak & Dagger",
    "Captain America": "Captain America",
    "Thor": "Thor",
    "Jeff the Land Shark": "Jeff",
    "Venom": "Venom",
    "Adam Warlock": "Adam Warlock",
    "Hela": "Hela",
    "Bruce Banner": "The Hulk",
    "Loki": "Loki",
    "Magik": "Magik",
    "Namor": "Namor",
    "Storm": "Storm",
    "Groot": "Groot",
    "Mantis": "Mantis",
    "Iron Man": "Iron Man",
    "Magneto": "Magneto",
    "Star-Lord": "Star-Lord",
    "Luna Snow": "Luna Snow",
    "Spider-Man": "Spider-Man",
    "Peni Parker": "Peni Parker",
    "The Punisher": "The Punisher",
    "Black Panther": "Black Panther",
    "Scarlet Witch": "Scarlet Witch",
    "Doctor Strange": "Doctor Strange",
    "Rocket Raccoon": "Rocket Raccoon",
    "Cyclops": "Cyclops",
    "Jubilee": "Jubilee",
    "The Hood": "The Hood",
    "Unknown": "Unknown",
}

HERO_ANIMATION_DATA = {
    "Gorr The God Butcher": {"fps": 38, "sheets": 1},
    "Devil Dinosaur": {"fps": 26, "sheets": 1},
    "Dracula": {"fps": 32, "sheets": 1},
    "Black Cat": {"fps": 30, "sheets": 1},
    "White Fox": {"fps": 30, "sheets": 2},
    "Elsa Bloodstone": {"fps": 30, "sheets": 1},
    "Deadpool": {"fps": 30, "sheets": 1},
    "Rogue": {"fps": 30, "sheets": 1},
    "Gambit": {"fps": 30, "sheets": 1},
    "Daredevil": {"fps": 30, "sheets": 1},
    "Angela": {"fps": 30, "sheets": 1},
    "Blade": {"fps": 30, "sheets": 1},
    "Phoenix": {"fps": 30, "sheets": 1},
    "Ultron": {"fps": 30, "sheets": 1},
    "Emma Frost": {"fps": 30, "sheets": 1},
    "The Thing": {"fps": 30, "sheets": 1},
    "Human Torch": {"fps": 30, "sheets": 1},
    "Invisible Woman": {"fps": 30, "sheets": 1},
    "Mister Fantastic": {"fps": 30, "sheets": 1},
    "Hawkeye": {"fps": 30, "sheets": 1},
    "Psylocke": {"fps": 30, "sheets": 1},
    "Iron Fist": {"fps": 30, "sheets": 1},
    "Wolverine": {"fps": 30, "sheets": 1},
    "Moon Knight": {"fps": 30, "sheets": 1},
    "Black Widow": {"fps": 30, "sheets": 1},
    "Squirrel Girl": {"fps": 30, "sheets": 1},
    "Winter Soldier": {"fps": 30, "sheets": 1},
    "Cloak & Dagger": {"fps": 30, "sheets": 1},
    "Captain America": {"fps": 30, "sheets": 1},
    "Thor": {"fps": 30, "sheets": 1},
    "Jeff the Land Shark": {"fps": 30, "sheets": 1},
    "Venom": {"fps": 30, "sheets": 1},
    "Adam Warlock": {"fps": 30, "sheets": 1},
    "Hela": {"fps": 30, "sheets": 1},
    "Bruce Banner": {"fps": 30, "sheets": 1},
    "Loki": {"fps": 30, "sheets": 2},
    "Magik": {"fps": 30, "sheets": 2},
    "Namor": {"fps": 30, "sheets": 1},
    "Storm": {"fps": 30, "sheets": 1},
    "Groot": {"fps": 30, "sheets": 1},
    "Mantis": {"fps": 30, "sheets": 1},
    "Iron Man": {"fps": 30, "sheets": 1},
    "Magneto": {"fps": 30, "sheets": 1},
    "Star-Lord": {"fps": 30, "sheets": 1},
    "Luna Snow": {"fps": 30, "sheets": 1},
    "Spider-Man": {"fps": 30, "sheets": 1},
    "Peni Parker": {"fps": 30, "sheets": 1},
    "The Punisher": {"fps": 30, "sheets": 1},
    "Black Panther": {"fps": 30, "sheets": 1},
    "Scarlet Witch": {"fps": 30, "sheets": 1},
    "Doctor Strange": {"fps": 30, "sheets": 1},
    "Rocket Raccoon": {"fps": 30, "sheets": 1},
    "Cyclops": {"fps": 30, "sheets": 1},
    "Jubilee": {"fps": 30, "sheets": 1},
    "The Hood": {"fps": 30, "sheets": 2},
    "Unknown": {"fps": 30, "sheets": 1},
}

def get_mastery_fps(hero_name):
    import random
    fps, qty = HERO_ANIMATION_DATA.get(hero_name, {}).get("fps", 30), HERO_ANIMATION_DATA.get(hero_name, {}).get("sheets", 1)
    if qty > 1:
        rng = random.randint(0, 100)
        qty = 1 if rng >97 else 0
        

        return fps, qty
    return fps , 0

if not config.mobile_mode:
    
    import win32gui
    import win32con
    import win32api
    # import win32process
    # import win32com.client
    # import ctypes
    import keyboard

    import ctypes
    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    BASE_DPI = 96
    dpi = user32.GetDpiForSystem()

# =========================
# Monitor selection helpers (Windows desktop)
# =========================
MONITOR_CONFIG_PATH = os.path.join(config.script_dir, "monitor_selection.json")


def get_monitors():
    """Return all Windows monitors in virtual-desktop coordinates."""
    if config.mobile_mode:
        return []

    monitors = []
    try:
        for index, (handle, _hdc, _rect) in enumerate(win32api.EnumDisplayMonitors()):
            info = win32api.GetMonitorInfo(handle)
            left, top, right, bottom = info["Monitor"]
            monitors.append({
                "index": index,
                "handle": handle,
                "device": info.get("Device", f"DISPLAY{index + 1}"),
                "left": int(left),
                "top": int(top),
                "right": int(right),
                "bottom": int(bottom),
                "width": int(right - left),
                "height": int(bottom - top),
                "primary": bool(info.get("Flags", 0) & 1),
            })
    except Exception as e:
        print(f"Monitor enumeration failed: {e}")

    return monitors


def load_monitor_selection(monitors):
    """Load saved monitor. Prefer device name so monitor ordering can change."""
    if not monitors:
        return 0

    try:
        with open(MONITOR_CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        saved_device = data.get("device")
        if saved_device:
            for i, mon in enumerate(monitors):
                if mon.get("device") == saved_device:
                    return i

        saved_index = int(data.get("index", 0))
        if 0 <= saved_index < len(monitors):
            return saved_index
    except Exception:
        pass

    # Default to the first non-primary monitor when one exists.
    for i, mon in enumerate(monitors):
        if not mon.get("primary"):
            return i
    return 0


def save_monitor_selection(index, monitors):
    if not monitors:
        return
    index = max(0, min(int(index), len(monitors) - 1))
    mon = monitors[index]
    try:
        with open(MONITOR_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump({
                "index": index,
                "device": mon.get("device"),
            }, f, indent=4)
    except Exception as e:
        print(f"Could not save monitor selection: {e}")


#SHEETS_DIR = os.path.join(config.script_dir, "assets_match_hd")
#CROP_CACHE_PATH = os.path.join(SHEETS_DIR, "_mastery_crop_cache.json")
#import _Mastery_Sheet_Editor 
#crop_cache = _Mastery_Sheet_Editor.load_crop_cache(CROP_CACHE_PATH) if os.path.exists(CROP_CACHE_PATH) else {}
bTest = True
bSpecialBG = False
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageChops

def punch_text_out_of_image(
    img_rgba: Image.Image,
    text: str,
    xy: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    fill: int = 255,
    text_anchor: str = "lt",
) -> Image.Image:
    """
    Returns a new RGBA image where alpha is cleared (transparent)
    ONLY where the text is drawn.
    """
    img = img_rgba.convert("RGBA")
    w, h = img.size

    # 1) Build a text mask (white text on black background)
    text_mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(text_mask)
    d.text(xy, text, fill=fill, font=font, anchor=text_anchor)

    # 2) Subtract text mask from existing alpha
    r, g, b, a = img.split()
    new_a = ImageChops.subtract(a, text_mask)  # alpha reduced where text is
    img.putalpha(new_a)
    return img
def split_edges(total: int, parts: int) -> list[int]:
        base = total // parts
        rem = total % parts
        edges = [0]
        acc = 0
        for i in range(parts):
            acc += base + (1 if i < rem else 0)
            edges.append(acc)
        return edges



script_dir = os.path.dirname(os.path.abspath(__file__))
assets_nameplates = os.path.join(script_dir, "assets_nameplates")
assets_lords = os.path.join(script_dir, "assets_match_hd")
assets_chars = os.path.join(script_dir, "assets_characters_hd")
assets_ui = os.path.join(script_dir, "assets_ui")

CACHED_IMGS = {}


import time
t = time.perf_counter()
# for path_folder in [assets_chars, assets_ui]:
#     for filename in os.listdir(path_folder):
#         if filename.lower().endswith(".png"):
#             key = os.path.splitext(filename)[0]
#             path = os.path.join(path_folder, filename)
#             CACHED_IMGS[key] = Image.open(path)
            


def image_loader(img_key):
    img_raw = CACHED_IMGS.get(img_key) or CACHED_IMGS.get("Default")
    if not img_raw:

        for directory in [assets_nameplates,assets_lords]:

            try:
                img_path = os.path.join(directory, f"{img_key}.png")
                img_raw = Image.open(img_path)
                
                CACHED_IMGS[img_key] = img_raw  # Cache it

            except FileNotFoundError:
                #print(f"Image not found: {img_key} in {directory}")
                continue

        if not img_raw:
            return False
    return img_raw

    
            



dpi = 120
BASE_DPI = 96
NAMEPLATES = []
BASE_DPI_SCALE = 96 / 72  # 96 DPI = 1.333 scaling internally





SPECIAL_IMAGE_MAP = None
root = tk.Tk()

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
w2 = screen_w
h2 = screen_h
if config.mobile_mode:
    if w2 < h2:
        screen_w = h2
        screen_h = w2
#print(f'screen w: {screen_w}')
#print(f'screen h: {screen_h}')
BASE_W, BASE_H = 2440, 1440  # whatever resolution you originally designed for
scale_x = screen_w / BASE_W
scale_y = screen_h / BASE_H
SCALE = min(scale_x, scale_y)  # preserve aspect ratio
root.destroy()
TARGET_DPI_SCALE = (SCALE * 96) / 72 
#print(SCALE)
if config.mobile_mode:
   
    SCALE =TARGET_DPI_SCALE
def s(v):
    if isinstance(v, (tuple, list)):
        return tuple(int(x * SCALE) for x in v)
    return int(v * SCALE)

def create_root(scale=None):
    if scale:
        s = scale
    else:
        s = TARGET_DPI_SCALE
    root = tk.Tk()
    root.tk.call('tk', 'scaling', s)
    return root
font_families = set()
hide_function, debug_frame_global, main_frame_global, hide_button_global = None, None, None, None
#BG_PATH = helpers.create_path("season_bg2.png", 'gui_assets')
#BG_IMG = Image.open(BG_PATH)
hotkeyoo = None
NAME_BANNER = "#2D304B"
SEASON_BANNER = "#1F252B"
HERO_BG = "#1C2126"   #"#1C2126"
HERO_STATS_BG = "#2E3643"   
def create_teamup_image_map(icon_folder):
    image_map = {}
    for filename in os.listdir(icon_folder):
        if filename.lower().endswith(".png"):
            key = os.path.splitext(filename)[0]
            path = os.path.join(icon_folder, filename)
            image_map[key] = Image.open(path)  # Store PIL images instead
    return image_map
def list_fonts(filename=helpers.create_path("__FONTS.txt", "debug")):

    families = sorted(set(tkFont.families(root)))
    weights = ["normal", "bold"]
    slants = ["roman", "italic"]

    with open(filename, "w", encoding="utf-8") as f:

        for fam in families:
            

            f.write(f"\nFamily: {fam}\n")

            for w in weights:
                for s in slants:
                    try:
                        font_obj = tkFont.Font(family=fam, size=12, weight=w, slant=s)

                        # Tk falls back silently if style doesn't exist
                        actual = font_obj.actual()

                        f.write(
                            f"  Style: weight={actual['weight']}, slant={actual['slant']}\n"
                        )

                    except tk.TclError:
                        pass
def list_fonts2():

    families = sorted(set(tkFont.families(root)))
    weights = ["normal", "bold"]
    slants = ["roman", "italic"]

    for fam in families:
        if "tt" not in fam.lower():
            continue
        print(f"\nFamily: {fam}")
        for w in weights:
            for s in slants:
                try:
                    f = tkFont.Font(family=fam, size=12, weight=w, slant=s)
                    # Tk falls back silently if the combo doesn’t exist, so check actual font info
                    actual = f.actual()
                    print(f"  Style: weight={actual['weight']}, slant={actual['slant']}")
                except tk.TclError:
                    pass

def load_font(family_name, font_file_name):
    font_path = os.path.join(os.path.dirname(__file__), "fonts", font_file_name)

    if not os.path.exists(font_path):
        raise FileNotFoundError(f"Font file not found: {font_path}")

    # On Tkinter, you can load a TTF directly with @path
    return f"@{font_path}"
    #font_families.add(family_name)

# fonts_list = ["apotek-comp-bold.ttf","apotek-bold.ttf","Rajdhani.ttf", "Rajdhani Medium.ttf", 'Rajdhani SemiBold.ttf',"Rajdhani Bold.ttf",
#               "Saira Semi Condensed Medium.ttf",
#               'SairaCondensed-Medium.ttf','SairaCondensed-Bold.ttf','SairaCondensed-Regular.ttf','SairaCondensed-SemiBold.ttf','SairaCondensed-Thin.ttf','SairaCondensed-ExtraBold.ttf',
#               "Saira Thin Medium.ttf",'SairaExtraCondensed-Medium.ttf','SairaExtraCondensed-Bold.ttf','SairaExtraCondensed-Regular.ttf','SairaExtraCondensed-SemiBold.ttf','SairaExtraCondensed-Thin.ttf',
#               'Saira_SemiCondensed-Medium.ttf','Saira_SemiCondensed-Black.ttf', 'Saira_SemiCondensed-Bold.ttf','Saira_SemiCondensed-ExtraBold.ttf','Saira_SemiCondensed-Medium.ttf','Saira_SemiCondensed-Regular.ttf', 'Saira_SemiCondensed-SemiBold.ttf','Saira_SemiCondensed-Thin.ttf',
#               'Saira-Black.ttf','Saira-Bold.ttf','Saira-ExtraBold.ttf','Saira-Light.ttf','Saira-Medium.ttf','Saira-Regular.ttf','Saira-SemiBold.ttf','Saira-Thin.ttf',
#               "Refrigerator-Deluxe-Bold.ttf","Refrigerator-Deluxe-Heavy.ttf", 'Refrigerator-Deluxe-Extrabold.ttf', 'Refrigerator-Deluxe.ttf','Refrigerator-Deluxe-Light.ttf',
#               'KelsonSans.ttf','KelsonSansBold.ttf',
#               "Exo Demi Bold.ttf","Exo Light.ttf",
#               "Roboto_SemiCondensed-Bold.ttf","Roboto_SemiCondensed-Medium.ttf","Roboto_SemiCondensed-Regular.ttf","Roboto_SemiCondensed-SemiBold.ttf",
#               "Roboto-Regular.ttf","Roboto-Bold.ttf","Roboto-Medium.ttf","Roboto-SemiBold.ttf",
#               "CarbonRegular.ttf","CarbonBold Italic.ttf","CarbonRegular Italic.ttf",
#               "Cairo Black.ttf","Cairo Bold.ttf",
#               'TT_Supermolot_Neue_Bold.ttf','TT_Supermolot_Neue_Bold_Italic.ttf', 
#               'TT_Supermolot_Neue_DemiBold_Italic.ttf','TT_Supermolot_Neue_DemiBold.ttf',
#               'TT_Supermolot_Neue_Medium.ttf','TT_Supermolot_Neue_Medium_Italic.ttf',
#               'TT_Supermolot_Neue_Condensed_ExtraBold.ttf',
#               'Neue_Condensed_Bold.ttf', 'S.ttf','TTSCMD.ttf','Neue_Condensed_Medium.ttf', 'Neue_Condensed_DemiBold.ttf','Neue_Condensed_DemiBold_Italic.ttf', 'Neue_Condensed_Bold_Italic.ttf',
#               'TT_Supermolot_Neue_Italic.ttf', 'TT_Supermolot_Neue_Regular.ttf','TTSupermolotCondensed-ThinItalic.ttf','TTSupermolotCondensed-Thin.ttf','TTSupermolotCondensed-LightItalic.ttf','TTSupermolotCondensed-Light.ttf','TTSupermolotCondensed-Italic.ttf',
#               'TT-Supermolot-Neue-Trial-Condensed-Thin-BF65fcfb4d4e8d0.ttf','TT-Supermolot-Neue-Trial-Condensed-Thin-Italic-BF65fcfb4d47398.ttf','TT-Supermolot-Neue-Trial-Condensed-Medium-Italic-BF65fcfb4d300d5.ttf','TT-Supermolot-Neue-Trial-Condensed-Light-BF65fcfb4d352d8.ttf','TT-Supermolot-Neue-Trial-Condensed-Italic-BF65fcfb4d44da1.ttf','TT-Supermolot-Neue-Trial-Condensed-Light-Italic-BF65fcfb4d453ff.ttf',]

fonts_list = ["apotek-comp-bold.ttf","apotek-bold.ttf","Rajdhani.ttf", "Rajdhani Medium.ttf","CarbonRegular.ttf","CarbonBold Italic.ttf","CarbonRegular Italic.ttf", 'Rajdhani SemiBold.ttf',"Rajdhani Bold.ttf","Refrigerator-Deluxe-Bold.ttf","Refrigerator-Deluxe-Heavy.ttf", 'Refrigerator-Deluxe-Extrabold.ttf', 'Refrigerator-Deluxe.ttf','Refrigerator-Deluxe-Light.ttf','SairaCondensed-Medium.ttf','SairaCondensed-Bold.ttf','SairaCondensed-Regular.ttf','SairaCondensed-SemiBold.ttf','SairaCondensed-Thin.ttf','SairaCondensed-ExtraBold.ttf','Saira_SemiCondensed-Medium.ttf','Saira_SemiCondensed-Black.ttf', 'Saira_SemiCondensed-Bold.ttf','Saira_SemiCondensed-ExtraBold.ttf','Saira_SemiCondensed-Medium.ttf','Saira_SemiCondensed-Regular.ttf', 'Saira_SemiCondensed-SemiBold.ttf']
font_names = [os.path.splitext(f)[0] for f in fonts_list]
rajdhani = font_names[0] # Normal or Bold
rajdhani_medium = font_names[1] # Normal or Bold
saira_semi = 'Saira SemiCondensed Medium' # Normal or Bold
saira_thin = 'Saira Thin Medium' # Normal or Bold
refrig_bold = 'Refrigerator Deluxe' # Bold
refrig_heavy = 'Refrigerator Deluxe Heavy' # Bold
exo = 'Exo' # Normal or Bold
carbon = 'CarbonRegular' # Normal or Bold
carbon_italic = 'CarbonRegular Italic' # Normal or Bold
carbon_bold_italic = 'CarbonBold Italic' # Normal or Bold

def fonttk_obj(family, size=12, weight="normal", **kwargs):
    font = tkFont.Font(family=family, size=size, weight=weight)
    if "linespace" in kwargs:
        font.configure(linespace=kwargs["linespace"])
    return font


def fonttk(family, *args, size=None, weight="normal",
           italic=False, underline=False, overstrike=False):
    """Flexible Tk font tuple builder."""
    if args:
        if len(args) == 1:
            a = args[0]
            if isinstance(a, str):
                weight = a
            else:
                size = s(a)
        elif len(args) >= 2:
            a, b = args[0], args[1]
            if isinstance(a, str):
                weight, size = a, s(b)
            elif isinstance(b, str):
                size, weight = s(a), b
            else:
                size = s(a)

    if size is None:
        size = s(12)

    # Normalize
    w = (str(weight).lower() if isinstance(weight, str) else weight)
    weight_map = {
        "regular": "normal", "normal": "normal", "book": "normal",
        "light": "normal", "thin": "normal", "medium": "normal",
        "demi": "bold", "demibold": "bold", "semibold": "bold",
        "bold": "bold", "heavy": "bold", "black": "bold", "extrabold": "bold",
    }
    if isinstance(w, (int, float)):
        w = "bold" if w >= 600 else "normal"
    w = weight_map.get(w, "bold" if w in ("700", "800", "900") else "normal")

    # Adjust for internal naming
    family_lower = family.lower()
    if "bd" in family_lower or "bold" in family_lower:
        w = "normal"
    if "it" in family_lower or "italic" in family_lower:
        italic = False  # already italic face

    styles = []
    if w == "bold":
        styles.append("bold")
    if italic:
        styles.append("italic")
    if underline:
        styles.append("underline")
    if overstrike:
        styles.append("overstrike")

    return (family, int(size), *styles)




_registered_fonts = set()
def call_register_fonts(root: tk.Tk, fonts_list=fonts_list):
    """Load TTFs privately for this process and refresh Tk once.
    Returns (loaded_paths, available_families_set)."""
    #print("Registering fonts...")
    if fonts_list is None:
        fonts_list = []  # or provide your default list here

    base = os.path.join(os.path.dirname(__file__), "fonts")
    loaded = []

    for font_file in fonts_list:
        path = os.path.join(base, font_file)

        if not os.path.exists(path):
            print(f"Font file not found: {path}")
            continue

        if path in _registered_fonts:
            # Already loaded once in this process
            #print(f"Font file already registed: {font_file}")
            continue

        try:
            ok = register_ttf_private(path)  # should return True if OS accepted the font
            if ok:
                _registered_fonts.add(path)
                loaded.append(path)
                num = len(loaded)
                #print(f"{num}: {font_file} registered.")
        except Exception as e:
            print(f"Error loading font {font_file}: {e}")

    # Refresh Tk’s font list once after batch
    if loaded:
        root.update_idletasks()

    families = set(tkFont.families(root))
    return loaded, families

lock = None
bhidden = False
bHide = False
bdebug_menu = False
is_clickthrough = False
indicator_label = None
hwnd = None
global_random_matchup = False
global_random_ban = False
global_dex = False
global_debugmode = False
global_debugflag = False
main = None
var1 = None
var2 = None
trigger2_func = None
trigger_func = None
root = None
cb1 = None
cb2 = None
cb3 = None


fonts = {}



def handle_f8():
    global main, var1, trigger_func, root, is_clickthrough, indicator_label
    try:

        if is_clickthrough:
                    make_interactive()
                    is_clickthrough = False
                    if indicator_label:
                        indicator_label.config(text="", bg="#1C2026")
                        indicator_label.update_idletasks()

        if main and main.winfo_ismapped() and root and root.winfo_exists():
            # Schedule both actions in the Tkinter main thread
            root.after(0, lambda: (root.destroy(), trigger_func(var1.get())))
    except Exception as e:
        print(f"F8 error: {e}")

def toggle_lock(lock_button):
    current = lock_button.cget("text")

    print(current)
    lock_button.config(text="Unlock(F6)" if current == "Lock(F6)" else "Lock(F6)")
    toggle_clickthrough()
        
def make_clickthrough():
    global hwnd
    if not config.mobile_mode:
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        style |= win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style)
    print("LOCKED")

def make_interactive():
    global hwnd
    if not config.mobile_mode:
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        style &= ~win32con.WS_EX_TRANSPARENT
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style)
    print("UNLOCKED")

def widget_exists(widget):
    try:
        return bool(widget.winfo_exists())
    except:
        return False

def toggle_clickthrough(hide_function1=None, debug_frame=None, main_frame=None, hide_button=None):
    global is_clickthrough, indicator_label, lock, bhidden, hide_function, debug_frame_global, main_frame_global, hide_button_global
    if is_clickthrough:

        make_interactive()
        if hide_function and debug_frame_global and main_frame_global and hide_button_global:
            if bhidden:
                hide_function(debug_frame_global, main_frame_global, hide_button_global)
            #hide_function(debug_frame_global, main_frame_global, hide_button_global)
        if indicator_label:
            indicator_label.config(text="")
            indicator_label.update_idletasks()
            indicator_label.update()
        if widget_exists(lock):
            
        
            current = lock.cget("text")

            
            lock.config(
                    text="Unlock(F6)" if current == "Lock(F6)" else "Lock(F6)",
                    fg="#ffa0a0" if current == "Lock(F6)" else "#ffffff",
                )
    else:
        make_clickthrough()
        if indicator_label:
            indicator_label.config(text="🔒", fg="red")
            indicator_label.update_idletasks()
            indicator_label.update()
        if widget_exists(lock):
            
            current = lock.cget("text")

            
            lock.config(
                    text="Unlock(F6)" if current == "Lock(F6)" else "Lock(F6)",
                    fg="#ffa0a0" if current == "Lock(F6)" else "#ffffff",
                )
            
    is_clickthrough = not is_clickthrough


def scale_font(scale, size):
    return int(size / scale)                            
def change_color(value):
    value = int(value)
    if value > 2:
        return "#3ecbff"
    elif value > 0:
        return "#5de791"
    elif value == 0:
        return "white"
    elif value  > -3:
        return "#FFA800"
    else:
        return "#FF3737"
    
def _grid_bounds(parent):
    """Return (max_row, max_col) considering row/col spans, or (-1,-1) if empty."""
    max_row = -1
    max_col = -1
    for w in parent.grid_slaves():
        info = w.grid_info()
        r  = int(info["row"])
        rs = int(info.get("rowspan", 1))
        c  = int(info["column"])
        cs = int(info.get("columnspan", 1))
        max_row = max(max_row, r + rs - 1)
        max_col = max(max_col, c + cs - 1)
    return max_row, max_col

def add_separator_grid(parent, sides, thickness=1, color=None, adjust_color_fn=None):
    """
    Add a 1D border strip to a grid-managed parent on any of: 'top','bottom','left','right'.
    - thickness: pixels
    - color: explicit color string; if None and adjust_color_fn provided, uses that to darken bg.
    - adjust_color_fn: callable(parent, bg, factor)->color (to mimic your adjust_color)
    """
    # sanity: don't mix managers in same parent
    if any(ch.winfo_manager() == "pack" for ch in parent.winfo_children()):
        raise RuntimeError("Parent already uses pack; can't add grid separators here.")

    bg = parent.cget("bg")
    sep_color = color or (adjust_color_fn(parent, bg, 0.4) if adjust_color_fn else bg)

    for side in sides:
        side = side.lower()
        max_row, max_col = _grid_bounds(parent)

        if side == "top":
            # shift all existing rows down by '1'
            for w in parent.grid_slaves():
                w.grid_configure(row=int(w.grid_info()["row"]) + 1)

            strip = tk.Frame(parent, bg=sep_color, height=thickness)
            strip.grid(row=0, column=0, columnspan=(max_col + 1 if max_col >= 0 else 1), sticky="ew")
            parent.grid_rowconfigure(0, minsize=thickness, weight=0)

        elif side == "bottom":
            row = max_row + 1
            strip = tk.Frame(parent, bg=sep_color, height=thickness)
            strip.grid(row=row, column=0, columnspan=(max_col + 1 if max_col >= 0 else 1), sticky="ew")
            parent.grid_rowconfigure(row, minsize=thickness, weight=0)

        elif side == "left":
            # shift all existing columns right by '1'
            for w in parent.grid_slaves():
                w.grid_configure(column=int(w.grid_info()["column"]) + 1)

            strip = tk.Frame(parent, bg=sep_color, width=thickness)
            # recompute max_row after shifting (optional, but safe)
            max_row, _ = _grid_bounds(parent)
            strip.grid(row=0, column=0, rowspan=(max_row + 1 if max_row >= 0 else 1), sticky="ns")
            parent.grid_columnconfigure(0, minsize=thickness, weight=0)

        elif side == "right":
            col = max_col + 1
            strip = tk.Frame(parent, bg=sep_color, width=thickness)
            strip.grid(row=0, column=col, rowspan=(max_row + 1 if max_row >= 0 else 1), sticky="ns")
            parent.grid_columnconfigure(col, minsize=thickness, weight=0)

        else:
            raise ValueError("side must be one of: 'top','bottom','left','right'")

# optional: keep your original name as an alias
add_seperator_grid = add_separator_grid
    
    


def get_image_from_map(image_map, base_name, full_name):
    variants = image_map.get(base_name, [])
    for variant in variants:
        if variant["name"] == full_name:
            return variant["image"]
    return image_map["Default"][0]["image"]  # fallback



    
def convert_color(value):
    mapping = {
        "#456093": "#2C334B",  # bg_c blue
        "#A15444": "#6B382E",  # bg_c red
    }
    return mapping.get(value, value)  # Return the mapped value, or original if not found

def titlecase_name(s):
    return re.sub(r"[A-Za-z]+(?:-[A-Za-z]+)*", 
                  lambda m: '-'.join(w.capitalize() for w in m.group(0).split('-')), 
                  s.title())






SEASONS = {"0":0,"1": 0,  "2": 1, "3": 1.5, "4": 2, "5": 2.5, "6": 3, "7": 3.5, '8': 4}

def load_list(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        items = [line.strip() for line in f if line.strip()]
    return items






    
    
import json
import os

#t= time.perf_counter()
#from player2 import Player2
from RDMO import Hero, Player
#print("player2 import:", time.perf_counter() - t)

import helpers

#t = time.perf_counter()
import random
#print("random import:", time.perf_counter() - t)

#t = time.perf_counter()
from collections import Counter
#print("collections import:", time.perf_counter() - t)

import re

def save_json(path,data):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "debug", path)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        
def generate_random_team(character_pool):
    count = Counter()
    total = 0
    team = []
    while total < 6:
        char = random.choice(list(character_pool.values()))
        if char.name == "Unknown":
            continue
        if count[char.name] >= 1:
            continue
        if count[char.role] > 1:
            continue
        count[char.name] += 1
        count[char.role] += 1
        team.append(char.name)
        total += 1
    return team


def make_circle(img: Image.Image) -> Image.Image:
    # Ensure RGBA
    img = img.convert("RGBA")
    w, h = img.size

    # 1) Create circular mask (white inside circle, black outside)
    circle_mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(circle_mask)
    draw.ellipse((0, 0, w, h), fill=255)

    # 2) Get existing alpha (original transparency)
    existing_alpha = img.getchannel("A")

    # 3) Combine: keep original transparency *inside* the circle
    #    (multiply scales existing_alpha by circle_mask / 255)
    combined_alpha = ImageChops.multiply(existing_alpha, circle_mask)

    # 4) Put the combined alpha back
    img.putalpha(combined_alpha)

    return img
        
def clamp(v, lo, hi):
    return max(lo, min(v, hi))


def norm_pct(pct):
    """Normalize 0–100 → 0–1."""
    return clamp(pct, 0, 100) / 100.0

def norm_pct2(pct, baseline=75):
    """
    Normalize 0–baseline → 0–1
    Values above baseline are clamped to 1.
    """
    pct = clamp(pct, 0, baseline)
    return pct / baseline


def norm_kd(kd):
    """
    Normalize KD with your thresholds in mind:
    - KD ~0.5  -> bad (≈0.0)
    - KD  =2.0 -> good  (≈0.5)
    - KD ≥3.5  -> excellent (≈1.0)
    """
    low, high = 0.5, 4.5
    kd = clamp(kd, 0.0, 6.0)  # hard cap vs trolls
    return clamp((kd - low) / (high - low), 0.0, 1.0)


def norm_kda(kda):
    """Similar idea; tweak as needed."""
    low, high = 1.0, 6.0  # KDA 1=bad, 6=excellent
    kda = clamp(kda, 0.0, 10.0)
    return clamp((kda - low) / (high - low), 0.0, 1.0)


def apply_games_confidence(raw_score, games_played, full_conf_games, baseline=0.6):
    """
    Pull extreme values toward a neutral baseline when games are low.

    - raw_score: 0–1 stat (e.g. normalized KD)
    - games_played: how many games this stat is based on
    - full_conf_games: after this many games, we fully trust the stat
    - baseline: neutral 'average' value (0.5 by default)

    Returns adjusted score in 0–1.
    """
    games_played = max(0, games_played or 0)
    conf = clamp(games_played / float(full_conf_games), 0.0, 1.0)
    return (baseline + (raw_score - baseline)) * conf

def rank_players(players):
    # First compute all score dictionaries
    scored = []
    for p in players:
        scores = score_player(p)
        scored.append((p, scores["final"], scores))

    # Sort by final score (best first)
    scored.sort(key=lambda x: x[1], reverse=True)

    # Assign rank + store results inside each player object
    for rank_index, (player, final_score, comp) in enumerate(scored, start=1):
        player.ranking = rank_index
        player.final_score = final_score
        player.overall_score = comp["overall"]
        player.char1_score = comp["char1"]

    return scored
def to_float_pct(val):
    """
    Convert percent-like values to float.
    Accepts: 52, '52', '52%', ' 52 % ', None, 'N/A'
    Returns 0.0 on failure.
    """
    if val is None:
        return 0.0

    try:
        if isinstance(val, str):
            cleaned = val.strip().replace("%", "")
            return float(cleaned)
        return float(val)
    except:
        return 0.0
    
def to_float_ratio(val):
    try:
        return float(str(val).strip())
    except:
        return 0.0


def score_player(player: Player = None, hero: Hero = None):
    # ======================
    # Overall stats
    # ======================
    ov = getattr(player, "full_overview", None)
    kda_raw = norm_kda(to_float_ratio(getattr(ov, "kda_ratio", 0.0)))
    kd_raw  = norm_kd(to_float_ratio(getattr(ov, "kd_ratio", 0.0)))
    win_raw = norm_pct2(to_float_pct(getattr(ov, "win_pct", 0.0)), baseline=75)
    mvp_raw = norm_pct2(to_float_pct(getattr(ov, "mvp_pct", 0.0)), baseline=60)

    overall_games = int(to_float_ratio(getattr(ov, "matches_played", 0)))

    

    # Trust overall stats fully around 100 games
    kda_n = apply_games_confidence(kda_raw, overall_games, full_conf_games=20)
    kd_n  = apply_games_confidence(kd_raw,  overall_games, full_conf_games=20)
    win_n = apply_games_confidence(win_raw, overall_games, full_conf_games=20)
    mvp_n = apply_games_confidence(mvp_raw, overall_games, full_conf_games=20)

    # Overall score weighting
    # KDA = 25%, KD = 30%, Win% = 30%, MVP% = 15%
    overall_score = (
        0.10 * kda_n +
        0.40 * kd_n +
        0.30 * win_n +
        0.20 * mvp_n
    )

    # ======================
    # Best character stats (char1)
    # ======================
    best = 0
    best_name = "Unknown"
    
    for hero in player.top_heroes:

        
        hero1 = getattr(hero, "heroname", "Unknown")
        if hero1 == "Unknown" or hero1 == "Null":
            continue
        #mvp = getattr(hero, f"total_mvp", 0.0)
        win1_raw = norm_pct2(to_float_pct(hero.getHeroWinPct()), baseline=75)
        kd1_raw  = norm_kd(to_float_ratio(hero.getHeroKDRatio()))
        

        char1_games = int(to_float_ratio(hero.getHeroMatchesPlayed()))
        mvp_pctt = hero.getHeroMvpPct()
        if isinstance(mvp_pctt, str):
            mvp_pctt = float(mvp_pctt.strip().replace("%", ""))
        else:
            mvp_pctt = float(mvp_pctt)
        mvp1_raw = norm_pct2(to_float_pct(mvp_pctt), baseline=75)
        # Char1 has fewer games, so full trust around 40 games
        win1_n = apply_games_confidence(win1_raw, char1_games, full_conf_games=20)
        kd1_n  = apply_games_confidence(kd1_raw,  char1_games, full_conf_games=20)
        mvp1_n = apply_games_confidence(mvp1_raw, char1_games, full_conf_games=20)
        secon = max(min(hero.getHeroTimePlayed()/10000, 5.0), 0.25) if hero.getHeroTimePlayed() > 0 else 0.25

        win = hero.getHeroWinRaw()/100
        mvp = hero.getHeroMvpPctRaw()/100
        kd = hero.getHeroKDRatio()
        w = max(min(win / 0.65, 1.0), 0.25) if win > 0.0 else 0.25
        m = max(min(mvp / 0.65, 1.0), 0.25) if mvp > 0.0 else 0.25
        k = max(min(kd / 4, 1.0), 0.25) if kd > 0.0 else 0.25
        # Char1 score: emphasize win% and KD
        # Win% = 45%, KD = 40%, MVP% = 15%
        char1_score = (
            ((0.30 * w) +
            (0.35 * k) +
            (0.30 * m) ) * secon
        )
        print(f"Hero {hero1}: win={w:.2f}, kd={k:.2f}, mvp={m:.2f}, games={char1_games}, score={char1_score:.3f}")
        setattr(hero, f"score", char1_score)
        if char1_score > best:
            best = char1_score
            best_name = hero1
    char1_score = best

    setattr(player, "best_hero", best_name)

    # win1_raw = norm_pct(to_float_pct(getattr(player, "win_pct1", 0.0)))
    # kd1_raw  = norm_kd(to_float_ratio(getattr(player, "kd1", 0.0)))
    # mvp1_raw = norm_pct(to_float_pct(getattr(player, "mvp1", 0.0)))

    # char1_games = int(to_float_ratio(getattr(player, "matches_played1", 0)))

    # # Char1 has fewer games, so full trust around 40 games
    # win1_n = apply_games_confidence(win1_raw, char1_games, full_conf_games=20)
    # kd1_n  = apply_games_confidence(kd1_raw,  char1_games, full_conf_games=20)
    # mvp1_n = apply_games_confidence(mvp1_raw, char1_games, full_conf_games=20)

    # # Char1 score: emphasize win% and KD
    # # Win% = 45%, KD = 40%, MVP% = 15%
    # char1_score = (
    #     0.10 * win1_n +
    #     0.50 * kd1_n +
    #     0.40 * mvp1_n
    # )

    # ======================
    # Final combined score
    # ======================
    # Overall = 60%, Char1 = 40%
    final_score = 0.60 * overall_score + 0.40 * char1_score

    return {
        "overall": overall_score,
        "char1": char1_score,
        "final": final_score,
        "best_hero": best_name
    }


def toggle_transparency(root,btn):
    if hasattr(root, "_is_transparent") and root._is_transparent:
        # Restore to opaque
        btn.config(text="Hide")
        root.attributes("-alpha", 1.0)
        root._is_transparent = False
    else:
        # Set to transparent
        btn.config(text="Show")
        root.attributes("-alpha", 0.25)  # You can adjust this value (0.0 to 1.0)
        root._is_transparent = True


def save_list_file(data, filename):
    path = os.path.join(config.script_dir, "debug", filename)    
    with open(path, "w", encoding="utf-8") as f:
        for family in sorted(data):  # sorted is optional
            f.write(family + "\n")

def close(root,script_dir,hy):
    if not config.mobile_mode:
        keyboard.remove_hotkey(hy)
    debug_path = os.path.join(script_dir, "debug")
    debug_img = os.path.join(debug_path, "Last Banner.png")
    root.update()  # Make sure geometry info is up-to-date
    x = root.winfo_rootx()
    y = root.winfo_rooty()
    w = x + root.winfo_width()
    h = y + root.winfo_height()

    # Capture region and save
    img = ImageGrab.grab(bbox=(x, y, w, h))
    img.save(debug_img)
    print(f"Saved screenshot to {debug_img}")
    root.destroy()
    
    #main3()

def close2(root):
    
    root.destroy()
    sys.exit(0)

def close3(root):
    root.destroy()
def getRoles(player):
    # player._roleName = "name"
    # player._roleMatchesPlayed = None
    # player._roleTimePlayed = None
    # player._roleHealing = None
    # player._roleDamage = None
    # player._roleDamageTaken = None
    # player._roleMvps = None


    # player._roleWinPct = None
    # player._roleKdRatio = None
    # player._roleKdaRation = None

    # # Role 2
    # player._role2Name = None
    # player._role2MatchesPlayed = None
    # player._role2TimePlayed = None
    # player._role2Healing = None
    # player._role2Damage = None
    # player._role2DamageTaken = None
    # player._role2Mvps = None
    # player._role2WinPct = None
    # player._role2KdRatio = None
    # player._role2KdaRation = None

    name1 = player._roleName
    matches1 = player._roleMatchesPlayed
    time1 = player._roleTimePlayed
    healing1 = player._roleHealing
    damage1 = player._roleDamage
    damagetaken1 = player._roleDamageTaken
    mvps1 = player._roleMvps
    winpct1 = player._roleWinPct
    kdratio1 = player._roleKdRatio
    kdaratio1 = player._roleKdaRatio

    name2 = player._role2Name
    matches2 = player._role2MatchesPlayed
    time2 = player._role2TimePlayed
    healing2 = player._role2Healing
    damage2 = player._role2Damage
    damagetaken2 = player._role2DamageTaken
    mvps2 = player._role2Mvps
    winpct2 = player._role2WinPct
    kdratio2 = player._role2KdRatio
    kdaratio2 = player._role2KdaRatio

    return (name1, matches1, time1, healing1, damage1, damagetaken1, mvps1, winpct1, kdratio1, kdaratio1), (name2, matches2, time2, healing2, damage2, damagetaken2, mvps2, winpct2, kdratio2, kdaratio2)


  
        

def initialize_hide_pass(hide_func, debug_frame, main_frame,hide_btn):
    global hide_function, debug_frame_global, main_frame_global,hide_button_global
    hide_button_global = hide_btn
    hide_function = hide_func
    debug_frame_global = debug_frame
    main_frame_global = main_frame


# =========================
# 2560 x 1440 player layout canvas
# =========================
SUPER_FRAME_WIDTH = 2560
SUPER_FRAME_HEIGHT = 1440 - 30



# def register_f8():
#     if config.OCR.is_set():
#         config.f8hotkey = keyboard.add_hotkey('f8', handle_f8)
#         #print("✅ F8 hotkey ready")
#     else:
#         root.after(100, register_f8)  

# if not config.mobile_mode:
#     import threading
#     def start_hotkey_listener():
#         global hide_function, debug_frame_global, main_frame_global,hide_button_global
#         if not config.mobile_mode:
#             keyboard.add_hotkey('f6' ,toggle_clickthrough,args=(hide_function, debug_frame_global, main_frame_global,hide_button_global))
        
#             keyboard.wait()  # Keeps the listener alive
            
          
#     listener_thread = threading.Thread(target=start_hotkey_listener, daemon=True)
#     listener_thread.start()
#     if not config.mobile_mode:
#         threading.Thread(target=lambda: (config.OCR.wait(), register_f8()), daemon=True).start()
class PlayerFrame:
    """
    Refactor of create_player_frame(root, player) into a class.

    - Instantiate with (parent, player)
    - Call .build() to construct everything
    - All frames that have `outer` as parent are isolated into their own methods:
        * _build_name_bar()
        * _build_overview()
        * _build_heroes()
        * _build_history()

    NOTE:
    - This assumes you still have these globals/functions available exactly like before:
      s, SCALE, fonttk, image_loader, make_circle, SpriteSheetAnimator,
      NAMEPLATES (list), random, Image, ImageTk, MANUAL_DEBUG, bTest, etc.
    - I kept your logic and layout, but removed the UI dict and inlined the numbers.
    """

    def __init__(self, parent: SuperFrame, player: Player, x, y, len: int, teams,monitor):
        #print(f"Initializing player frame for {player.Name} - x: {x}, y: {y}, ID: {player.Id}")
        self.x = x
        self.y = y
        self.len = len
        self.superframe = parent
        self.player = player
        self.teams = teams
        self.db = DB
        self.overview_frame = 130
        self.stat_frame_height = 112 #112
        self.player_frame_width = 380
        self.hero_stats_offset = self.stat_frame_height - 112
        self.icon_frame_height = self.stat_frame_height - 22
        self.icon_image_size = self.stat_frame_height - 34
        # root frame for this player card (the "outer")
        self.outer = None
        self.monitor = monitor
        self.tag = f"player_{player.Id}"
        # cached/derived data used by multiple sections
        self.ov = None
        self.roles = []
        self.matches = []
        self.fov_heroes = []
        self.top3 = []
        self.char_scores = []
        self.order = []
        self.total_time_played = 0
        self.used_herobgs = set()
        # random nameplate chosen for this player card
        self.nameplate = None

    # ---------------------------
    # Public build entry
    # ---------------------------
    def build(self):
        
        #self._pull_player_data()
        
        self._build_outer()
        #print(f"{self.player.Name}:bPrivate {self.player.bPrivate}\nbProfile {self.player.bProfile}\nbMatchHistory {self.player.bMatchHistory}\nbHeroes {self.player.bHeroes}\n")
        # All frames that have `outer` as parent:
        
        self._build_name_bar()
        
        self._build_overview_new()

        
        self._build_heroes_new()
        if not self.player.bMatchHistory and self.player.bRoles:
            
            self._build_role_usage()
       
        self._build_match_history()
        # canvas = self.superframe.Canvas

        # for icon in [175, 190, 204, 308, 322, 336, 443, 457, 473]:

        #     bbox = canvas.bbox(icon)

        #     if not bbox:
        #         continue

        #     x = (bbox[0] + bbox[2]) / 2
        #     y = (bbox[1] + bbox[3]) / 2

        #     overlapping = canvas.find_overlapping(x, y, x, y)

        #     print(
        #         f"Icon {icon}:",
        #         f"Items at center = {overlapping}",
        #         f"Topmost = {overlapping[-1] if overlapping else None}"
        #     )
        #self._build_history()
        #self._finishing_touches()
        return self

    # ---------------------------
    # Small helpers
    # ---------------------------


    #Get coordinates of a widget relative to the root window

    # ---------------------------
    # Color rules (same logic)
    # ---------------------------
    
    def _get_foreground_color(self, label: str, value: str | int | float, flag=None):
        if value == "-":
            return "#424955" if not flag else "#424955"
        variable_colors_background = {
            "Matches": {"9999": "#424955"},
            "Win %": {"30": "#b34454", "45": "#cf9f00", "60": "#23ad58", "200": "#10b0eb"},
            "Kda": {"1": "#b34454", "3": "#cf9f00", "5": "#23ad58", "2222": "#10b0eb"},
            "Kd": {"1": "#b34454", "2": "#cf9f00", "4": "#23ad58", "200": "#10b0eb"},
            "Mvp %": {"5": "#b34454", "10": "#cf9f00", "35": "#23ad58", "200": "#10b0eb"},
            "MVPs": {"5": "#b34454", "10": "#cf9f00", "35": "#23ad58", "200": "#10b0eb"},
            "Final Hits": {"4": "#b34454", "8": "#cf9f00", "12": "#23ad58", "200": "#10b0eb"},
            "Dam/Min": {"800": "#b34454", "1300": "#cf9f00", "1600": "#23ad58", "4000": "#10b0eb"},
            "Damage": {"800": "#b34454", "1300": "#cf9f00", "1600": "#23ad58", "4000": "#10b0eb"},
            "Healing": {"800": "#b34454", "1300": "#cf9f00", "1600": "#23ad58", "4000": "#10b0eb"},
            "Usage": {"10": "#b34454", "20": "#cf9f00", "35": "#23ad58", "200": "#10b0eb"},
            "Healing2": {"800": "#b34454", "1300": "#cf9f00", "1600": "#23ad58", "4000": "#3ecbff"},
            "Kills": {"0": "#b34454", "10": "#cf9f00", "20": "#23ad58", "9899": "#10b0eb"},
            "AvgLife": {"0.5": "#b34454", "1.5": "#cf9f00", "2.5": "#23ad58", "9899": "#10b0eb"},
            "Assists": {"0": "#b34454", "3": "#cf9f00", "7": "#23ad58", "9899": "#10b0eb"},
            "Acc": {"0": "#b34454", "20": "#cf9f00", "45": "#23ad58", "9899": "#10b0eb"},
            "CritAcc": {"3": "#b34454", "6": "#cf9f00", "9": "#23ad58", "9899": "#10b0eb"},
            "LastKill": {"3": "#b34454", "6": "#cf9f00", "12": "#23ad58", "9899": "#10b0eb"},
            "Blocked": {"100": "#b34454", "900": "#cf9f00", "1800": "#23ad58", "99899": "#10b0eb"},
            "Placement": {
                    "3.5": "#10b0eb",   # Blue: 1–3
                    "7": "#23ad58",   # Green: 4–6
                    "10": "#cf9f00",   # Yellow: 7–8
                    "9999": "#b34454" # Red: 9+
                },
            "db": {"30": "#b34454", "60": "#cf9f00", "85": "#23ad58", "9899": "#10b0eb"},
            "Time": {"9999": "#424955"},
            "db_img": {"25": "db_red", "40": "db_yellow", "60": "db_neutral", "85": "db_green", "9899": "db_blue"},

        }

        try:
            label = str(label).strip()
            v_str = str(value).strip()
            if v_str.endswith("%"):
                v_str = v_str[:-1].strip()
            value_num = float(v_str)
            if label == "db_img":
                value_num = abs(value_num - 100)

            thr = variable_colors_background.get(label)
            if thr:
                for k in sorted(thr.keys(), key=lambda x: float(x)):
                    if value_num <= float(k):
                        return thr[k] if not flag else thr[k]

            return "#424955" if not flag else "#424955"
        except Exception as e:
            print("getForegroundColor error:", e, "label:", repr(label), "value:", repr(value))
            return "#424955" if not flag else "#424955"

    # ---------------------------
    # Pull data once (same intent)
    # ---------------------------
    def _pull_player_data(self):
        p = self.player

        self.ov = getattr(p, "full_overview", None)
        if not self.ov:
            self.ov = getattr(p, "seasonal_overview", None)
        #self.roles = getattr(self.ov, "role_objs", []) or []
        self.matches = getattr(p, "matches", []) or []
        if not isinstance(self.matches, list):
            self.matches = []

        #fov = getattr(p, "full_overview", None)
        #self.fov_heroes = fov.heroes if fov and hasattr(fov, "heroes") else []
        self.TTSuperCondLight = 'TT Sprmlt N Trl Cnd Lt'
        self.TTSuperCondMedium = 'TT Sprmlt N Trl Cnd Md'
        self.TTSuperCondThin = 'TT Sprmlt N Trl Cnd Th'

        # top3 heroes
        #self.top3 = self._topn(getattr(p, "top_heroes", []) or [], 4)
        #self.char_scores = [getattr(h, "score", None) for h in self.top3]

        # total time
        # self.total_time_played = sum(
        #     h.time_played for h in getattr(p, "heroes", []) if hasattr(h, "time_played")
        # )
        #print(f"Total Time Played for {p.name}: {self.total_time_played}")

        # order by score desc (1-based indices)
        # self.order = [
        #     i
        #     for i, score in sorted(
        #         ((i + 1, score) for i, score in enumerate(self.char_scores) if score is not None),
        #         key=lambda x: x[1],
        #         reverse=True,
        #     )
        # ]

    # ---------------------------
    # OUTER
    # ---------------------------

    def bind_dl(self, image_item, match):
        canvas = self.superframe.Canvas

        def on_enter(event):
            canvas.configure(cursor="hand2")

        def on_leave(event):
            canvas.configure(cursor="")



        canvas.tag_bind(
            image_item,
            "<Enter>",
            on_enter
        )

        canvas.tag_bind(
            image_item,
            "<Leave>",
            on_leave
        )

        canvas.tag_bind(
                    image_item,
                    "<Button-1>",
                    lambda event, m=match: self._start_full_match_download(m)
                )


    def bind_hero_stats_popup(self, image_item, hero):
        canvas = self.superframe.Canvas

        def on_enter(event):
            canvas.configure(cursor="hand2")

        def on_leave(event):
            canvas.configure(cursor="")

        def on_click(event):
            self._show_hero_stats_popup(
                hero,
                image_item
            )

        canvas.tag_bind(image_item, "<Enter>", on_enter)
        canvas.tag_bind(image_item, "<Leave>", on_leave)
        canvas.tag_bind(image_item, "<Button-1>", on_click)

    def _show_hero_stats_popup(self, hero: MatchHero, image_item):
        canvas = self.superframe.Canvas

        # Delete old popup
        canvas.delete("hero_stats_popup")

        # Get actual hero image bounds on THIS canvas
        bbox = canvas.bbox(image_item)

        if not bbox:
            return

        x1, y1, x2, y2 = bbox

        hero_center_x = (x1 + x2) / 2
        hero_top_y = y1

        
        t = hero.time_played

        m, s = divmod(int(t), 60)
        t = f"{m}m {s}s" if m else f"{s}s"
        columns = [
            [
            ("Time Played", t),
            ("Accuracy", hero.accuracy),
            ("Crit Accuracy", hero.headshot_accuracy)
            ]
        ]
        # columns = [
        #     [
        #         ("Kills", hero.kills),
        #         ("Deaths", hero.deaths),
        #         ("Assists", hero.assists),
        #     ],
        #     [
        #         ("Time Played", t),
        #         ("KD", round(hero.kd_ratio,1)),
        #         ("Accuracy", hero.accuracy),
        #     ],
        #     [
        #         ("Final Hits", stats.last_kills),
        #         ("Damage", int(round(stats.total_damage))),
        #         ("Healing", int(round(stats.total_healing))),
        #     ]
        # ]

        # ---------------------------------------------------------
        # Popup dimensions / placement
        # ---------------------------------------------------------

        popup_width = 120
        popup_height = 90

        x_offset = 60
        y_offset = -10

        popup_x1 = int(
            hero_center_x
            - popup_width / 2
            + x_offset
        )

        popup_y1 = int(
            hero_top_y
            - popup_height
            + y_offset
        )

        popup_x2 = popup_x1 + popup_width
        popup_y2 = popup_y1 + popup_height

        # ---------------------------------------------------------
        # Background
        # ---------------------------------------------------------

        canvas.create_rectangle(
            popup_x1,
            popup_y1,
            popup_x2,
            popup_y2,
            fill="#17172b",
            outline="#759ad4",
            width=2,
            tags="hero_stats_popup"
        )

        # ---------------------------------------------------------
        # Hero title
        # ---------------------------------------------------------

        canvas.create_text(
            popup_x1 + 5,
            popup_y1 + 10,
            text=hero.Name,
            anchor="nw",
            fill="#fff67d",
            font=fonttk(
                "Refrigerator Deluxe ExtraBold",
                11,
                "bold"
            ),
            tags="hero_stats_popup"
        )

        canvas.create_text(
                    popup_x1 + 75,
                    popup_y1 + 10,
                    text=hero.Role,
                    anchor="nw",
                    fill="#c5c5ff",
                    font=fonttk(
                        "Refrigerator Deluxe ExtraBold",
                        11,
                        "bold"
                    ),
                    tags="hero_stats_popup"
                )

        # ---------------------------------------------------------
        # Columns
        # ---------------------------------------------------------

        column_x = [
            popup_x1 + 20,
            popup_x1 + 135,
            popup_x1 + 255
        ]

        text_start_y = popup_y1 + 32
        row_height = 17

        for col_index, column in enumerate(columns):

            tx = column_x[col_index]

            for row_index, (label, value) in enumerate(column):

                ty = text_start_y + row_index * row_height

                # label
                canvas.create_text(
                    tx,
                    ty,
                    text=f"{label}:",
                    anchor="nw",
                    fill="#b9bad0",
                    font=fonttk(
                        "Refrigerator Deluxe",
                        9,
                        "normal"
                    ),
                    tags="hero_stats_popup"
                )

                # value
                canvas.create_text(
                    tx + 58,
                    ty,
                    text=str(value),
                    anchor="nw",
                    fill="#e6e6f5",
                    font=fonttk(
                        "Refrigerator Deluxe ExtraBold",
                        9,
                        "bold"
                    ),
                    tags="hero_stats_popup"
                )

        # Make sure popup is above everything else
        canvas.tag_raise("hero_stats_popup")

        # ---------------------------------------------------------
        # Close once mouse moves >= 10 px from click position
        # ---------------------------------------------------------

        start_x = canvas.winfo_pointerx()
        start_y = canvas.winfo_pointery()

        def watch_mouse():
            # popup may already have been deleted
            if not canvas.find_withtag("hero_stats_popup"):
                return

            mx = canvas.winfo_pointerx()
            my = canvas.winfo_pointery()

            distance = math.hypot(
                mx - start_x,
                my - start_y
            )

            if distance >= 20:
                canvas.delete("hero_stats_popup")
                return

            canvas.after(
                25,
                watch_mouse
            )

        canvas.after(
            25,
            watch_mouse
        )

    
    def bind_hero_stats_popup_TOP3(self, image_item, hero):
        canvas = self.superframe.Canvas

        def on_enter(event):
            self.superframe.updateSuperFrameImage(item=image_item, img_key="hero_more_blue")
            canvas.configure(cursor="hand2")

        def on_leave(event):
            self.superframe.updateSuperFrameImage(item=image_item, img_key="hero_more")
            canvas.configure(cursor="")

        def on_click(event):
            self._show_hero_stats_popup_TOP3(
                hero,
                image_item
                
            )

        canvas.tag_bind(image_item, "<Enter>", on_enter)
        canvas.tag_bind(image_item, "<Leave>", on_leave)
        canvas.tag_bind(image_item, "<Button-1>", on_click)

    def _show_hero_stats_popup_TOP3(self, hero: Hero, image_item):
        canvas = self.superframe.Canvas

        # Delete old popup
        canvas.delete("hero_stats_popup")

        # Get actual hero image bounds on THIS canvas
        bbox = canvas.bbox(image_item)

        if not bbox:
            return

        x1, y1, x2, y2 = bbox

        hero_center_x = (x1 + x2) / 2
        hero_top_y = y1

        #stats = hero.Stats if not hero.bRivalsHeroes else hero.RivalsDataStats
        stats = hero.RivalsDataStats
        if hero.bRivalsHeroes:
            t = round(stats.time_played)

            h, m = divmod(t, 60)
            t = " ".join(f"{v}{unit}" for v, unit in [(h, "h"), (m, "m")] if v) or "0m"
        else:
            t = stats.time_played
            
            h, m = int(round(t // 3600)), int(round((t % 3600) // 60))
            t = " ".join(f"{v}{unit}" for v, unit in [(h, "h"), (m, "m")] if v) or "0m"
        #t = f"{m}m {s}s" if m else f"{s}s"
        from RDMO import Stats

        def get_stat_per_time(stats: Stats = None, total: int = None, time: int = None, matches: float = None, decimals: int = 0):
            if not stats or not total:
                return "NA"
            if not time:
                matches = max(stats.matches_played, 1)
                if decimals > 0:
                    ret = round(total / matches, decimals)
                else:
                    ret = int(round(total / matches, 0))

                return ret
            time_played = max(stats.time_played, 60)
            if decimals > 0:
                ret = round(total / (time_played / time), decimals)
            else:
                ret = int(round(total / (time_played / time), 0))
            return ret
        if hero.bRivalsHeroes:
            
            columns = [
                [   
                    ("Matches", round(stats.matches_played,1)),
                    ("Time Played", t),
                    ("Win %", stats.matches_win_pct),
                    ("SVP %", stats.total_svp_pct),
                    ("MVP %", stats.total_mvp_pct),
                    ("Rank", stats.rank if stats.rank is not None else "N/A"),
                    
                    
                    
                    
                ],
                [
                    ("Kills / 10m", round(stats.kills_per_10,1)),
                    ("Deaths / 10m", round(stats.deaths_per_10,1)),
                    ("Assists / 10m", round(stats.assists_per_10,1)),
                    ("Damage / 10m", int(round(stats.total_damage_per_10,0))),
                    ("Heals / 10m", int(round(stats.total_healing_per_10,0))),
                    ("Blocked / 10m", int(round(stats.total_damage_taken_per_10,0))),
                ],
                
                [   
                    ("KD", round(stats.kd_ratio,1)),
                    ("KDA", round(stats.kda_ratio,1)),
                    ("Accuracy", stats.accuracy),
                    ("Headshot %", stats.headshot_accuracy),
                    ("Finals / 10m", round(stats.last_kills_per_10,1)),
                    
                    
                    
                ]
            ]
        else:
            columns = [
                [
                    ("Kills", get_stat_per_time(stats, stats.kills)),
                    ("Deaths", get_stat_per_time(stats, stats.deaths)),
                    ("Assists", get_stat_per_time(stats, stats.assists)),
                    ("Damage", get_stat_per_time(stats, stats.total_damage)),
                    ("Healing", get_stat_per_time(stats, stats.total_healing)),
                    ("Blocked", get_stat_per_time(stats, stats.total_damage_taken)),
                ],
                [   
                    ("Matches", round(stats.matches_played,1)),
                    ("Time Played", t),
                    ("Win %", stats.matches_win_pct),
                    ("SVP %", stats.total_svp_pct),
                    ("MVP %", stats.total_mvp_pct),
                    
                    
                    
                    
                ],
                [   ("KD", round(stats.kd_ratio,1)),
                    ("KDA", round(stats.kda_ratio,1)),
                    ("Accuracy", stats.accuracy),
                    ("Headshot Acc", stats.headshot_accuracy),
                    ("Final Hits", get_stat_per_time(stats, stats.last_kills, decimals=1)),
                    
                ]
            ]

        # ---------------------------------------------------------
        # Popup dimensions / placement
        # ---------------------------------------------------------

        popup_width = 375
        popup_height = 150

        x_offset = -200
        y_offset = -35

        popup_x1 = int(
            hero_center_x
            - popup_width / 2
            + x_offset
        )

        popup_y1 = int(
            hero_top_y
            - popup_height
            + y_offset
        )

        popup_x2 = popup_x1 + popup_width
        popup_y2 = popup_y1 + popup_height

        # ---------------------------------------------------------
        # Background
        # ---------------------------------------------------------

        canvas.create_rectangle(
            popup_x1,
            popup_y1,
            popup_x2,
            popup_y2,
            fill="#17172b",
            outline="#759ad4",
            width=2,
            tags="hero_stats_popup"
        )

        # ---------------------------------------------------------
        # Hero title
        # ---------------------------------------------------------

        canvas.create_text(
            popup_x1 + 10,
            popup_y1 + 10,
            text=hero.Name,
            anchor="nw",
            fill="#e6e6f5",
            font=fonttk(
                "Refrigerator Deluxe ExtraBold",
                12,
                "bold"
            ),
            tags="hero_stats_popup"
        )
        snum = self.player.season_string_fetched[1:]
        canvas.create_text(
            popup_x1 + 150,
            popup_y1 + 10,
            text="Season " + snum,
            anchor="nw",
            fill="#b6c1ff",
            font=fonttk(
                "Refrigerator Deluxe ExtraBold",
                12,
                "bold"
            ),
            tags="hero_stats_popup"
        )
        
        source = "RivalsData" if hero.bRivalsHeroes else "TrackerGG"
        canvas.create_text(
            popup_x1 + 285,
            popup_y1 + 10,
            text=source,
            anchor="nw",
            fill="#ffe59f",
            font=fonttk(
                "Refrigerator Deluxe ExtraBold",
                12,
                "bold"
            ),
            tags="hero_stats_popup"
        )

        # ---------------------------------------------------------
        # Columns
        # ---------------------------------------------------------

        column_x = [
            popup_x1 + 10,
            popup_x1 + 140,
            popup_x1 + 265
        ]

        text_start_y = popup_y1 + 32
        row_height = 17

        for col_index, column in enumerate(columns):

            tx = column_x[col_index]

            for row_index, (label, value) in enumerate(column):

                ty = text_start_y + row_index * row_height

                # label
                canvas.create_text(
                    tx,
                    ty,
                    text=f"{label}:",
                    anchor="nw",
                    fill="#b9bad0",
                    font=fonttk(
                        "Refrigerator Deluxe",
                        10,
                        "bold"
                    ),
                    tags="hero_stats_popup"
                )

                # value
                canvas.create_text(
                    tx + 78,
                    ty,
                    text=str(value),
                    anchor="nw",
                    fill="#e6e6f5",
                    font=fonttk(
                        "Refrigerator Deluxe ExtraBold",
                        10,
                        "bold"
                    ),
                    tags="hero_stats_popup"
                )

        # Make sure popup is above everything else
        canvas.tag_raise("hero_stats_popup")

        # ---------------------------------------------------------
        # Close once mouse moves >= 10 px from click position
        # ---------------------------------------------------------

        start_x = canvas.winfo_pointerx()
        start_y = canvas.winfo_pointery()

        def watch_mouse():
            # popup may already have been deleted
            if not canvas.find_withtag("hero_stats_popup"):
                return

            mx = canvas.winfo_pointerx()
            my = canvas.winfo_pointery()

            distance = math.hypot(
                mx - start_x,
                my - start_y
            )

            if distance >= 40:
                canvas.delete("hero_stats_popup")
                return

            canvas.after(
                25,
                watch_mouse
            )

        canvas.after(
            25,
            watch_mouse
        )

    
        
    def _build_outer(self):
        
        #self.superframe.createSuperFrameImage(img_key="Yellow Glow", x=self.x+214, y=self.y+745, anc="c") if self.len != 6 else None
        fr = "heroframe2" if not self.player.bRefreshGUI else "heroframe2_refresh"
        self.superframe.createSuperFrameImage(img_key=fr, x=self.x, y=self.y, anc="nw" ,tags=self.tag)
        a = 1 if self.player.bProfile else 0
        a += 1 if self.player.bMatchHistory else 0
        a += 1 if self.player.bHeroes else 0
        if self.player.bPrivate:
            
            self.superframe.createSuperFrameImage(img_key="private", x=self.x+51, y=self.y+399, anc="nw", tags=self.tag)


        elif a == 3:
            
            self.superframe.createSuperFrameImage(img_key="success", x=self.x+43, y=self.y+388, anc="nw", tags=self.tag) if not self.player.bRefreshGUI else None

    
        
    # ---------------------------
    # OVERVIEW (outer -> ov + canvas)
    # ---------------------------
    def _build_overview_new(self):
        r = self.player.RivalsDataOverview
        if r:
            

            offx = 64
            offy = 186
            x = self.x + offx
            y = self.y + offy
            set = 24
            
            # Games Played Top
            self.superframe.createSuperFrameText(text=self.player.season_string_fetched, x=self.x+213, y=self.y+148, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 10, "bold", italic=False), fill="#FFEF0B", tags=self.tag)
            self.superframe.createSuperFrameText(text="MATCHES", x=x+324, y=y-38, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 10, "normal", italic=False), fill="#8685B6", tags=self.tag)
            
            self.superframe.createSuperFrameText(text=str(round(r.matches_played,1)), x=x+300, y=y-38, anchor="e", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "bold", italic=False), fill="#CDCEEB", tags=self.tag)
            
            # OV Stat Values
            
            
            fg = self._get_foreground_color(label = "Win %", value=r.matches_win_pct)
            self.superframe.createSuperFrameText(text=r.matches_win_pct, x=x, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Kd", value=r.kd_ratio)
            self.superframe.createSuperFrameText(text=str(round(r.kd_ratio,2)), x=x+98, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Mvp %", value=r.total_mvp_pct)
            self.superframe.createSuperFrameText(text=r.total_mvp_pct, x=x+202, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            
            
            # Ov Stat Labels
            
            self.superframe.createSuperFrameText(text="WIN RATE", x=x-2, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            
            self.superframe.createSuperFrameText(text="KD RATIO", x=x+98, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            
            self.superframe.createSuperFrameText(text="MVP RATE", x=x+201, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            la = "Placement" if self.player.avg_placement else "Kda"
            fg_val = self.player.avg_placement if self.player.avg_placement else r.kda_ratio
            val = str(round(self.player.avg_placement,2)) if self.player.avg_placement else str(round(r.kda_ratio,2))
            text = "AVG PLACEMENT" if self.player.avg_placement else "KDA"
            
                
            fg = self._get_foreground_color(label = la, value=fg_val)
            self.superframe.createSuperFrameText(text=val, x=x+301, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            self.superframe.createSuperFrameText(text=text, x=x+300, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
        else:
            p = self.player.seasonal_overview
            if not p:
                if not self.player.bRivalsData:
                    return
                if not self.player.bRivalsOV:
                    print(f"Player {self.player.Name} has no Rivals Overview data via self.bRivalsOV")
                    return
                else:
                    offx = 64
                    offy = 186
                    x = self.x + offx
                    y = self.y + offy
                    set = 24
                    
                    # Games Played Top
                    self.superframe.createSuperFrameText(text=self.player.seasons_string, x=x+213, y=y-38, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "normal", italic=False), fill="#8685B6", tags=self.tag)
                    self.superframe.createSuperFrameText(text="MATCHES", x=x+324, y=y-38, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 10, "normal", italic=False), fill="#8685B6", tags=self.tag)
                    #self.superframe.createSuperFrameText(text="PRIVATE", x=x+150, y=y-38, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "normal", italic=True), fill="#9ec9fe")
                    self.superframe.createSuperFrameText(text=str(round(self.player.OVMatches,1)), x=x+300, y=y-38, anchor="e", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "bold", italic=False), fill="#CDCEEB", tags=self.tag)
                    
                    # OV Stat Values
                    
                    
                    fg = self._get_foreground_color(label = "Win %", value=self.player.OVWinRate)
                    self.superframe.createSuperFrameText(text=self.player.OVWinRate, x=x, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
                    self.superframe.createSuperFrameText(text="WIN RATE", x=x-2, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
                    return

            offx = 64
            offy = 186
            x = self.x + offx
            y = self.y + offy
            set = 24
            
            # Games Played Top
            self.superframe.createSuperFrameText(text=self.player.seasons_string, x=self.x+213, y=self.y+148, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 10, "bold", italic=False), fill="#8685B6", tags=self.tag)
            self.superframe.createSuperFrameText(text="MATCHES", x=x+324, y=y-38, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 10, "normal", italic=False), fill="#8685B6", tags=self.tag)
            
            self.superframe.createSuperFrameText(text=str(round(p.matches_played,1)), x=x+300, y=y-38, anchor="e", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "bold", italic=False), fill="#CDCEEB", tags=self.tag)
            
            # OV Stat Values
            
            
            fg = self._get_foreground_color(label = "Win %", value=p.win_pct)
            self.superframe.createSuperFrameText(text=p.win_pct, x=x, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Kd", value=p.kd_ratio)
            self.superframe.createSuperFrameText(text=str(round(p.kd_ratio,2)), x=x+98, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Mvp %", value=p.mvp_pct)
            self.superframe.createSuperFrameText(text=p.mvp_pct, x=x+202, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Kda", value=p.kda_ratio)
            self.superframe.createSuperFrameText(text=str(round(p.kda_ratio,2)), x=x+301, y=y, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 20, "bold", italic=False), fill=fg, tags=self.tag)
            
            # Ov Stat Labels
            
            self.superframe.createSuperFrameText(text="WIN RATE", x=x-2, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            
            self.superframe.createSuperFrameText(text="KD RATIO", x=x+98, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            
            self.superframe.createSuperFrameText(text="MVP RATE", x=x+201, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)
            
            self.superframe.createSuperFrameText(text="KDA RATIO", x=x+300, y=y + set, anchor="c", font=fonttk("Refrigerator Deluxe", 9, "bold", italic=False), fill="#121225", tags=self.tag)

            

    # ---------------------------
    # NAME BAR (outer -> name_bar + canvas)
    # ---------------------------
    def _build_name_bar(self):
        name_fg = "#FFFFFF"
        if self.player.bDiscoveredIdentity or self.player.bDiscoveredIdentity_Db:
            img_name = "discovered" if self.player.bDiscoveredIdentity else "discovered_db"
            f = "#60FF72" if self.player.bDiscoveredIdentity_Db else "#77c4ff"
            self.superframe.createSuperFrameImage(img_key=img_name, x=self.x + 171, y=self.y + 82, anc="ne", tags=self.tag)
            self.superframe.createSuperFrameText(text=self.player.StarName, x=self.x + 165, y=self.y + 110, anchor="w", font=fonttk("Refrigerator Deluxe", 22, "bold", italic=False), fill=f, tags=self.tag)
            #name_fg = "#5effe3"
        icon_string = "item_nameplate_" +self.player.Icon
        result = self.superframe.createSuperFrameImage(img_key=icon_string, x=self.x + 69, y=self.y + 71, anc="c", tags=self.tag)
        if not result:
            self.superframe.createSuperFrameImage(img_key="item_nameplate_30000001", x=self.x + 69, y=self.y + 71, anc="c", tags=self.tag)
        ranktuple = self.player.lifetimePeakRanked
        if ranktuple is None:

            ranktuple = self.player.seasonPeak if self.player.seasonPeak else self.player.currentRank if self.player.currentRank else (None, None, None, None)
        rank, shortrank, rankseason, color = ranktuple
        if not rank:
            if self.player.bRivalsData:
                ranktuple = self.player.RivalsDataRankedInfo
                rank, shortrank, rankseason, color = ranktuple
        if rank:
            self.superframe.createSuperFrameImage(img_key=rank, x=self.x + 312, y=self.y + 13, anc="nw", tags=self.tag)
            if shortrank:
                self.superframe.createSuperFrameText(text=shortrank, x=self.x + 375, y=self.y + 113, anchor="w", font=fonttk("Saira SemiCondensed Medium", 12, "normal", italic=False), fill=color, tags=self.tag)
                self.superframe.createSuperFrameText(text=self.player.seasons_string, x=self.x + 361, y=self.y + 113, anchor="e", font=fonttk("Saira SemiCondensed Medium", 12, "normal", italic=False), fill="#a592e2", tags=self.tag)
        

        if 6 <= len(self.player.Name) <= 10:
            font_size = 30
        elif 10 < len(self.player.Name) <= 12:
            font_size = 26
        elif 12 < len(self.player.Name) <= 14:
            font_size = 24
        else:
            font_size = 30
        name_text = self.superframe.createSuperFrameText(text=self.player.Name[:14], x=self.x + 120, y=self.y + 70, anchor="w", font=fonttk("Refrigerator Deluxe ExtraBold", font_size, "bold", italic=False), fill=name_fg, tags=self.tag)
        east_coordinates = self.superframe.getBboxByAnchor(name_text, anchor="e")
        ex, ey = east_coordinates
        #x=self.x + 120, y=self.y + 30

        #print(f"____ {self.player.Name} east coordinates: {ex}, {ey}. Offsets: {self.x}, {self.y}")
        if self.player.Mood:
            self.superframe.createSuperFrameImage(
                img_key=f"item_{self.player.Mood}", 
                x=ex , # self.x not added. Bbox return has global coordinates
                y=ey+10, # self.y not added. Bbox return has global coordinates
                anc="w",
                 tags=self.tag
                #interp= Image.Resampling.LANCZOS,
                #size=(50,50))
            )

        
        team = self.teams.get(self.player.TeamId, None)
        if team:
            if not self.player.bDiscoveredIdentity and not self.player.bDiscoveredIdentity_Db:
                self.superframe.createSuperFrameImage(img_key=team + "_", x=self.x + 116, y=self.y + 96, size=(28,28),anc="nw")
            else:
                self.superframe.createSuperFrameImage(img_key=team + "_", x=self.x + 14, y=self.y + 96, size=(28,28),anc="nw")

    def _build_heroes_new(self):
        if self.player.bPrivate:
            if not self.player.bRivalsData:
                print(f"1: Skipping heroes section for player {self.player.Name}. False flag for self.bRivalsData.")
                return
            elif not self.player.bRivalsHeroes:
                print(f"2: Skipping heroes section for player {self.player.Name}. False flag for self.bRivalsHeroes.")
                return
            elif not self.player.bRivalsTopHeroes and not self.player.bRivalsProficiency:
                print(f"3: Skipping heroes section for player {self.player.Name}. False flag for self.bRivalsTopHeroes or self.bRivalsProficiency.")
                return
            else:
                print(f"Player {self.player.Name} is private but has Rivals data, proceeding to build heroes section.")
        prestige = (-29,167)

        
        hli = list(self.player.Heroes.values())

        hero1: Hero | None = hli[0] if len(hli) > 0 else None
        hero2: Hero | None = hli[1] if len(hli) > 1 else None
        hero3: Hero | None = hli[2] if len(hli) > 2 else None
        heroes = [hero1, hero2, hero3]
        
        icon_position = [(5,456), (4, 610), (4, 766)]
        rank_position = [(282, 515), (282, 669), (282, 825)]
        #update positions for 3 heroes
        icon_position = [(4,482), (4, 636), (4, 791)]
        icon_position_animoffset = [(1,-26), (0, -26), (0, -25)]


        btn_position = [(400,548), (400, 703), (400, 858)]
        badge_offset = (27, 155)
        frame_offset = [(9, 520), (9, 673), (8, 829)]
        stats_xy = [(184, 540), (184, 695), (184, 850)]
        highlight_coord = [(10,509), (10, 663), (10, 819)]
        lightning_offset = [(90,583),(90, 736),(90, 891)]
        idx = 0
        offset = 3

        prestige_name = hero1.Name + "_p" if hero1 else "Unknown_p"
        ft = "Apotek Comp Bold"
        ft0 = "Refrigerator Deluxe"
        ft = "Refrigerator Deluxe ExtraBold"
        na = hero1.Name if hero1 else "Unknown"
        short = HERO_SHORTNAME.get(na, na)
        if "-" in short:
            s = "-"
        elif " & " in short:
            s = " & "
        else:
            s = " "
        name1 = short.split(s)[0] if len(short.split(s)) > 0 else ""
        name2 = short.split(s)[1] if len(short.split(s)) > 1 else ""
        rolex_offset = 45
        roley_offset = 16

        name1x= 29
        name1y= 19
        y_extra = 5
        x_xtra = 2
        name2x = name1x -22
        self.superframe.createSuperFrameImage(img_key=hero1.Name + "_icon3", x=self.x + 90 + x_xtra, y=self.y + 349 + y_extra, anc="se", tags=self.tag)
        self.superframe.createSuperFrameImage(img_key=hero1.Role + "_S", x=self.x + 20+offset+rolex_offset + x_xtra, y=self.y + 276+roley_offset + y_extra, anc="c",size=(18,18), tags=self.tag)
        self.superframe.createSuperFrameText(text=hero1.Role.upper(), x=self.x + 29+offset+rolex_offset + x_xtra, y=self.y + 277+roley_offset + y_extra, anchor="w", font=fonttk(ft0, 10, "normal", italic=True), fill="#9AA4DB", tags=self.tag)
        
        self.superframe.createSuperFrameText(text=name1.upper(), x=self.x + 12+offset + name1x+ x_xtra, y=self.y + 293+3 + name1y + y_extra, anchor="w", font=fonttk(ft, 27, "bold", italic=True), fill="#CACFE4", tags=self.tag)
        self.superframe.createSuperFrameText(text=name2.upper(), x=self.x + 27+offset + name2x + x_xtra, y=self.y + 316+3+ name1y+6 + y_extra, anchor="w", font=fonttk(ft, 27, "bold", italic=True), fill="#CACFE4", tags=self.tag)
        self.superframe.createSuperFrameImage(img_key=prestige_name, x=self.x + prestige[0], y=self.y + prestige[1], anc="nw", tags=self.tag)
        
        for coord in highlight_coord:
            x = coord[0] + self.x
            y = coord[1] + self.y
            self.superframe.createSuperFrameImage(img_key="highlight_upper", x=x, y=y, anc="nw", tags=self.tag)
        
        
        for hero in heroes:

            fkey = "None"
            icon_x, icon_y = icon_position[idx]
            ox, oy = icon_position_animoffset[idx] 
            
            
            stats_x, stats_y = stats_xy[idx]
            x = icon_x + self.x
            y = icon_y + self.y
            animx = x +  ox
            animy = y +  oy
            if hero is None:
                idx += 1
                continue
            proficiency = hero.ProficiencyLevel if hero else 0
            bAnimated, frame, badge, heroname, rank, fps = self.proficiency_handler(hero.Name, int(proficiency))
            #heroname = "Gorr The God Butcher0" if idx == 1 else heroname
            #bAnimated = True if idx == 1 else bAnimated
            #fps, sheet = get_mastery_fps(hero.Name)
            #if sheet == "1":


            self.hero_animation = HeroImager(
                                        self.superframe,
                                        image_key=heroname,  # Passed directly to image_loader()
                                        x=x if not bAnimated else animx,
                                        y=y if not bAnimated else animy,
                                        tags=self.tag,
                                        anchor="nw",
                                        bAnimated=bAnimated,
                                        fps=fps,
                                        loop=True,
                                        autoplay=True,
                                    )
            #hero_animate = self.superframe.createSuperFrameImage(img_key=heroname, x=x, y=y, anc="nw")
            coord = highlight_coord[idx]
            hx = coord[0] + self.x
            hy = coord[1] + self.y
            self.superframe.createSuperFrameImage(img_key="highlight_lower", x=hx, y=hy, anc="nw", tags=self.tag)
            if frame:
                a, b = frame_offset[idx]
                q = a + self.x
                w = b + self.y
                #print(f"Creating superframe image for {heroname} with frame {frame} at ({q}, {w})")
                fkey = "Golden" if frame == "gold_frame_shad_ai" else "Purple"
                
                self.frame_animation = HeroImager(
                        master=self.superframe,
                        tags=self.tag,
                        image_key=fkey,
                        bAnimated=True,
                        individual_frames=True,
                        start_frame=random.randint(0, 120),
                        x=q,
                        y=w,
                        anchor="nw",
                        fps=28,
                )
                
            if badge:
                x += badge_offset[0]+93-3
                y += badge_offset[1]+5-18
                self.superframe.createSuperFrameImage(img_key=f"badge_{str(badge)}", x=x, y=y, size=(46, 46), anc="c", tags=self.tag)

            if fkey == "Golden":
                    
                a, b = lightning_offset[idx]
                q = a + self.x + 5
                w = b + self.y - 3
                
                rframe = random.randint(0, 60)
                # self.frame_animation = HeroImager(
                #         master=self.superframe,
                        
                #         image_key="lightning",
                #         bAnimated=True,
                #         individual_frames=True,
                #         start_frame=rframe,
                #         x=q,
                #         y=w,
                #         anchor="c",
                #         fps=30,
                # )
            idx += 1

            
            # Hero Stats
            
            
            x = self.x + 184
            y = self.y + 540
            
            # Stat Labels
            x = stats_x + self.x
            y = stats_y + self.y

            x1 = x
            x2 = x + 65
            x3 = x + 132
            x4 = x + 200
            xmvp = -3
            ya = y -3
            yb = y + 23
            ykd = 2
            adjust = 3
            rank = None
            if self.player.bHeroes:
                win_pct = hero.RivalsDataStats.matches_win_pct
                kd = hero.RivalsDataStats.kd_ratio
                mvp_pct = hero.RivalsDataStats.total_mvp_pct
                matches_played = hero.RivalsDataStats.matches_played
                # win_pct = hero.Stats.win_pct
                # kd = hero.Stats.kd_ratio
                # mvp_pct = hero.Stats.mvp_pct
                # matches_played = hero.Stats.matches_played

            elif self.player.bRivalsData and hero.bRivalsData:
                win_pct = hero.WinRate
                kd = "-"
                mvp_pct = "-"
                matches_played = hero.Wins + hero.Losses

            else:
                win_pct = "-"
                kd = "-"
                mvp_pct = "-"
                matches_played = "-"

            if hero.bRivalsHeroes:
                
                win_pct = hero.RivalsDataStats.matches_win_pct
                kd = hero.RivalsDataStats.kd_ratio
                mvp_pct = hero.RivalsDataStats.total_mvp_pct
                matches_played = hero.RivalsDataStats.matches_played
                rank = hero.RivalsDataStats.rank

            if rank:
                rankx, ranky = rank_position[idx-1]
                rankx += self.x
                ranky += self.y
                self.superframe.createSuperFrameImage(img_key="topbanner4", x=rankx, y=ranky, anc="c", tags=self.tag)
                self.superframe.createSuperFrameText(text=f"#{str(rank)}", x=rankx-2, y=ranky-2, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 16, "bold", italic=False), fill="#ffef38", tags=self.tag)

            self.superframe.createSuperFrameText(text="WIN%", x=x2, y=ya-adjust, anchor="c", font=fonttk("Refrigerator Deluxe", 10, "bold", italic=False), fill="#121225", tags=self.tag)
            self.superframe.createSuperFrameImage(img_key="winrate3", x=x2, y=yb-1, anc="c", tags=self.tag)#, size=(25, 24))
            
            self.superframe.createSuperFrameText(text="KD", x=x3, y=ya-adjust, anchor="c", font=fonttk("Refrigerator Deluxe", 10, "bold", italic=False), fill="#121225", tags=self.tag)

            self.superframe.createSuperFrameImage(img_key="kd3", x=x3, y=yb + ykd-1, anc="c", tags=self.tag)#, size=(34, 34))
            
            self.superframe.createSuperFrameText(text="MVP%", x=x4, y=ya-adjust, anchor="c", font=fonttk("Refrigerator Deluxe", 10, "bold", italic=False), fill="#121225", tags=self.tag)
            self.superframe.createSuperFrameImage(img_key="mvp3", x=x4 + xmvp, y=yb-1, anc="c", tags=self.tag)#, size=(41, 17))
            
            self.superframe.createSuperFrameText(text="MATCHES", x=x1, y=ya-adjust, anchor="c", font=fonttk("Refrigerator Deluxe", 10, "bold", italic=False), fill="#121225", tags=self.tag)

            self.superframe.createSuperFrameImage(img_key="matches2", x=x1, y=yb+1, anc="c", tags=self.tag)#, size =(22,22))

            if self.player.bHeroes:
                ix, iy = btn_position[idx-1]
                ix += self.x
                iy += self.y
                icon = self.superframe.createSuperFrameImage(img_key="hero_more", x=ix, y=iy, anc="nw", tags=self.tag)
                self.bind_hero_stats_popup_TOP3(icon, hero)

                # canvas = self.superframe.Canvas

                # print(f"\nHero: {hero.Name}")
                # print(f"Icon ID: {icon}")
                # print(f"Item type: {canvas.type(icon)}")
                # print(f"Item state: {canvas.itemcget(icon, 'state')}")
                # print(f"Item bbox: {canvas.bbox(icon)}")
                # print(f"Enter bind: {canvas.tag_bind(icon, '<Enter>')}")
                # print(f"Leave bind: {canvas.tag_bind(icon, '<Leave>')}")
            
            # Stat Values
            set = 57
            fg = self._get_foreground_color(label = "Win %", value=win_pct)
            self.superframe.createSuperFrameText(text=win_pct, x=x2, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 19, "bold", italic=False), fill=fg, tags=self.tag)
            fg = self._get_foreground_color(label = "Kd", value=kd)
            self.superframe.createSuperFrameText(text=str(round(kd,2)) if isinstance(kd, (int, float)) else kd, x=x3, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 19, "bold", italic=False), fill=fg, tags=self.tag)
            
            fg = self._get_foreground_color(label = "Mvp %", value=mvp_pct)
            self.superframe.createSuperFrameText(text=mvp_pct, x=x4, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 19, "bold", italic=False), fill=fg, tags=self.tag)
            
            fg = self._get_foreground_color(label = "Matches", value=matches_played)
            self.superframe.createSuperFrameText(text=str(round(matches_played,1)) if isinstance(matches_played, (int, float)) else matches_played, x=x1, y=y+set, anchor="c", font=fonttk("Refrigerator Deluxe ExtraBold", 19, "bold", italic=False), fill=fg, tags=self.tag)
            
    def _build_match_history(self):
        
        offx = 8
        offy = 1026
        statsx = 45
        x = self.x + offx
        y = self.y + offy

        complete = 0
        nohero_list = []
        from collections import deque

        matches = deque(self.player.matches)
        while matches and complete < 5:
            match = matches.popleft()
            if len(match.heroes_used) == 0 and not match.skipped:
                match.skipped = True
                match.bIncomplete = True

                matches.append(match)
                continue
            match.superframe_object = self.superframe
            heroes = match.heroes_used
            row_img = "match_winFs" if match.result == "win" else "match_lossFs"
            fg = "#d66e86" if match.result == "loss" else "#8ceca4"
            t_fg = "#b34577" if match.result == "loss" else "#379d6c"
            
            self.superframe.createSuperFrameImage(img_key=row_img, x=x, y=y , anc="nw", tags=self.tag)

            stats1 = (168,1050)
            stats2 = (206,1050)
            stats3 = (244,1050)
            k = 221+13
            d= 263+13
            a= 307+13
            rank=(374,32)
            mvp=(73,47)
            timestamp=(62,14)
            delta = (400-8,1072-1026)
            
            rank_str = None
            mvp_str = None
            try:
                rank_str = str(match.rank) + "_M"
                self.superframe.createSuperFrameImage(img_key=rank_str, x=x+rank[0], y=y+rank[1] , anc="c", tags=self.tag)
            except AttributeError:
                rank_str = None
            try:
                mvp_str = "mvp_m" if match.isMvp else None
                if mvp_str is None:
                    mvp_str = "svp_m" if match.isSvp else None
                if mvp_str is not None:
                    self.superframe.createSuperFrameImage(img_key=mvp_str, x=x+mvp[0], y=y+mvp[1] , anc="sw", tags=self.tag) #size=(56,28))
            except AttributeError:
                rank_str = None

            if match.bIncomplete:
                na = "download_w" if match.result == "win" else "download_l"
                match.download_widget = self.superframe.createSuperFrameImage(img_key=na, x=x + 44, y=y+21 , anc="nw", tags=self.tag)
                self.bind_dl(match.download_widget, match)
                

            dx, dy = (0,0)
            px, py = (137, 57)
            match.x = (x + px) - self.x
            match.y = (y + py) - self.y
            scale_role = 0
            size = None
            h = "Unknown_small"
            ind = 1
            for hero in heroes[:2]:
                h = hero
                extra = None
                
                hero_icon = self.superframe.createSuperFrameImage(img_key=h+"_small", x=x+px, y=y+py , anc="sw",size=size, tags=self.tag)
                match.Hero_Icon = hero_icon
                # match.x = x+px
                # match.y = y+py
                #print(f"{self.player.Name} - Creating superframe image for hero {h}")
                if not match.bIncomplete:
                    hero_object = match.full_heroes.get(hero, None)
                    
                    if hero_object and hero_icon:
                        self.bind_hero_stats_popup(
                            hero_icon,
                            hero_object
                        )
                    
                
                scale_role = 6
                px += 46
                py += -17
                size = (25,30)
                ind += 1

            unk = self.superframe.createSuperFrameImage(img_key=h, x=x+px, y=y+py , anc="sw", tags=self.tag) if h == "Unknown_small" else None
            if unk:
                match.imagesRendered["hero_unknown"] = unk
            


            
            #self.superframe.createSuperFrameText(text=match.rank_delta if "-" in match.rank_delta else "+"+match.rank_delta, x=x+delta[0], y=y+delta[1], anchor="c", font=fonttk("Refrigerator Deluxe", 9, "normal", italic=False), fill= RANK_FG.get(match.rank.lower(), "#B1C7F7"))    
            self.superframe.createSuperFrameText(text=match.timestamp, x=x+timestamp[0], y=y+timestamp[1], anchor="w", font=fonttk("Refrigerator Deluxe", 10, "normal", italic=False), fill=t_fg, tags=self.tag)
            self.superframe.createSuperFrameText(text="+" + str(match.rank_delta) if match.result == "win" else str(match.rank_delta), x=x+32 if match.result != "win" else x+30, y=y+47, anchor="c", font=fonttk("Refrigerator Deluxe", 12, "normal", italic=False), fill=fg, tags=self.tag)
            self.superframe.createSuperFrameImage(img_key="kills_m", x=x+k, y=y+19 , anc="c", tags=self.tag)
            self.superframe.createSuperFrameImage(img_key="deaths_m", x=x+d, y=y+19 , anc="c", tags=self.tag)
            self.superframe.createSuperFrameImage(img_key="assists_m", x=x+a, y=y+19 , anc="c", tags=self.tag)
            self.superframe.createSuperFrameText(text=match.kills, x=x+k-1, y=y+46, anchor="c", font=fonttk("Refrigerator Deluxe", 16, "bold", italic=False), fill="#88ff78", tags=self.tag)
            self.superframe.createSuperFrameText(text=match.deaths, x=x+d-1, y=y+46, anchor="c", font=fonttk("Refrigerator Deluxe", 16, "bold", italic=False), fill="#d96262", tags=self.tag    )
            self.superframe.createSuperFrameText(text=match.assists, x=x+a-1, y=y+46, anchor="c", font=fonttk("Refrigerator Deluxe", 16, "bold", italic=False), fill="#7ca5f1", tags=self.tag)

            

            #print(f"{match.kills}/{match.deaths}/{match.assists}")
            y += 67
            complete += 1
            if complete >= 5:
                break      
            
    def _build_role_usage(self):
        self.superframe.createSuperFrameImage(img_key="RoleUsageSolo", x=self.x + 5, y=self.y + 984, anc="nw", tags=self.tag)

        dps = self.player.Roles.get("Duelist", None)
        tank = self.player.Roles.get("Vanguard", None)
        heal = self.player.Roles.get("Strategist", None)
        
        dps.calculate_usage(self.player.seasonal_overview.matches_played) if dps else None
        #print(f"{self.player.Name} - Role: {dps.Name}, Usage: {dps.Usage}, Usage Pie: {dps.Usage_pie}") if dps else print(f"{self.player.Name} - Role: Duelist not found in Roles.")
        tank.calculate_usage(self.player.seasonal_overview.matches_played) if tank else None
        #print(f"{self.player.Name} - Role: {tank.Name}, Usage: {tank.Usage}, Usage Pie: {tank.Usage_pie}") if tank else print(f"{self.player.Name} - Role: Vanguard not found in Roles.")
        heal.calculate_usage(self.player.seasonal_overview.matches_played) if heal else None
        #print(f"{self.player.Name} - Role: {heal.Name}, Usage: {heal.Usage}, Usage Pie: {heal.Usage_pie}") if heal else print(f"{self.player.Name} - Role: Strategist not found in Roles.")

        text_iter = [(264, 1040, 262 , 1073, "DUELIST", dps.Usage if dps and dps.Usage else "0%","#3bc0fe"), (298, 1131, 296 , 1164, "VANGUARD", tank.Usage if tank and tank.Usage else "0%", "#8dfa74"), (264, 1222, 261 , 1255, "STRATEGIST", heal.Usage if heal and heal.Usage else "0%", "#f938c0")]
        img1, img2, img3 = self._get_pie_chart_images_2_5(dps, tank, heal)
        if img1 or img2 or img3:
            
            self.superframe.createSuperFrameImage(img_key="RolePie", x=self.x + 5, y=self.y + 1013, anc="nw", tags=self.tag)
            
        if img1:
            
            self.superframe.createSuperFrameImage(img_key=img1, x=self.x + 107, y=self.y + 1149, anc="c", tags=self.tag)
        if img2:
            self.superframe.createSuperFrameImage(img_key=img2, x=self.x + 107, y=self.y + 1149, anc="c", tags=self.tag)
        if img3:
            self.superframe.createSuperFrameImage(img_key=img3, x=self.x + 107, y=self.y + 1149, anc="c", tags=self.tag)
        

        for x1, y1, x2, y2, label, value, color in text_iter:
            self.superframe.createSuperFrameText(text=label, x=self.x + x1, y=self.y + y1, anchor="w", font=fonttk("Refrigerator Deluxe ExtraBold", 14, "bold", italic=True), fill="#cae1ff", tags=self.tag)
            self.superframe.createSuperFrameText(text=value, x=self.x + x2, y=self.y + y2, anchor="w", font=fonttk("Refrigerator Deluxe Heavy", 28, "normal", italic=True), fill=color, tags=self.tag)


        #self.player.Role.Usage = self.player.Role.Usage if hasattr(self.player.Role, "Usage") else 0

    def _start_full_match_download(self, match: MatchHistory):
        # Prevent double-clicking while download is running
        self.superframe.updateSuperFrameImage(
            match.download_widget,
            "download_r"
        )

        self.superframe.Canvas.itemconfig(
            match.download_widget,
            state="disabled"
        )

        

        threading.Thread(
            target=self._full_match_worker,
            args=(match,),
            daemon=True
        ).start()

    def _full_match_worker(self, match: MatchHistory):
        try:
            success = match.getFullMatch()

            self.superframe.Canvas.master.after(
                0,
                self._full_match_finished,
                match,
                success
            )

        except Exception as e:
            pass

    def _full_match_finished(self, match: MatchHistory, success):
        print("FINISHED:", success)

        canvas = self.superframe.Canvas

        if not success:
            canvas.itemconfig(match.download_widget, state="normal")
            return

        canvas.itemconfig(match.download_widget, state="disabled")
        self.superframe.deleteSuperFrameImage(match.download_widget)
        self.superframe.deleteSuperFrameImage(match.Hero_Icon)

        

        new_heroes = match.full_heroes[:2]
        
        new_icons = {}
        new_names = []
        size = None
        px = self.x + match.x
        py = self.y + match.y
        for hero in new_heroes:
            h = hero.Name
            extra = None
            if "Deadpool" in h:
                h, extra = h.split(" ", 1)
                h = "Deadpool"
            hero_icon = self.superframe.createSuperFrameImage(img_key=h+"_small", x=px, y=py , anc="sw",size=size, tags=self.tag)
            

            
                
            hero_object = hero
            if hero_object and hero_icon:
                self.bind_hero_stats_popup(
                    hero_icon,
                    hero_object
                )
                
            
            scale_role = 6
            px +=  46
            py -= 17
            size = (25,30)
            #ind += 1

    def _get_pie_chart_images(
                                self,
                                dps: Role | None,
                                tank: Role | None,
                                heal: Role | None,
                            ):
        # ---------------------------------------------------------
        # Get rounded usage values.
        # Missing roles count as 0.
        # ---------------------------------------------------------

        blue = dps.Usage_pie if dps is not None else 0
        green = tank.Usage_pie if tank is not None else 0
        pink = heal.Usage_pie if heal is not None else 0

        usage = {
            "blue": int(blue),
            "green": int(green),
            "pink": int(pink),
        }

        # No role usage at all.
        if sum(usage.values()) == 0:
            return None, None, None

        # ---------------------------------------------------------
        # Correct rounding error so total is EXACTLY 100.
        #
        # Examples:
        #   40 + 35 + 20 = 95
        #       -> largest gets +5
        #       -> 45 + 35 + 20
        #
        #   45 + 35 + 25 = 105
        #       -> largest gets -5
        #       -> 40 + 35 + 25
        # ---------------------------------------------------------

        difference = 100 - sum(usage.values())

        if difference:
            largest_role = max(
                usage,
                key=usage.get
            )

            usage[largest_role] += difference

        blue = usage["blue"]
        green = usage["green"]
        pink = usage["pink"]

        # Which roles actually have usage after normalization.
        has_blue = blue > 0
        has_green = green > 0
        has_pink = pink > 0

        role_count = sum((
            has_blue,
            has_green,
            has_pink,
        ))

        # ---------------------------------------------------------
        # THREE ROLES
        #
        # Green is the base/full circle.
        # Blue draws from the beginning.
        # Pink draws the ending portion.
        #
        # Green/Pink baked images are inverted:
        #     actual 20% -> image value 80
        #
        # Blue is normal:
        #     actual 45% -> Blue_45
        # ---------------------------------------------------------

        if role_count == 3:
            image1 = "Green_0"
            image2 = f"Blue_{blue}"
            image3 = f"Pink_{100 - pink}"

            return image1, image2, image3

        # ---------------------------------------------------------
        # TWO ROLES
        # ---------------------------------------------------------

        # BLUE + PINK
        #
        # Pink full-circle base, then blue overlays its percentage.
        if has_blue and has_pink:
            image1 = "Pink_0"
            image2 = f"Blue_{blue}"

            return image1, image2, None

        # BLUE + GREEN
        #
        # Green full-circle base, then blue overlays its percentage.
        if has_blue and has_green:
            image1 = "Green_0"
            image2 = f"Blue_{blue}"

            return image1, image2, None

        # GREEN + PINK
        #
        # Pink full-circle base, then green overlays its percentage.
        # Green is inverted.
        if has_green and has_pink:
            image1 = "Pink_0"
            image2 = f"Green_{100 - green}"

            return image1, image2, None

        # ---------------------------------------------------------
        # ONE ROLE
        # ---------------------------------------------------------

        if has_blue:
            return "Blue_100", None, None

        if has_green:
            return "Green_0", None, None

        if has_pink:
            return "Pink_0", None, None

        return None, None, None

    def _get_pie_chart_images_2_5(
        self,
        dps: Role | None,
        tank: Role | None,
        heal: Role | None,
    ):
        # ---------------------------------------------------------
        # Get usage values.
        # Convert percentages into 2.5% units.
        #
        # 92.5% -> 37 units
        #  5.0% ->  2 units
        #  2.5% ->  1 unit
        # 100%  -> 40 units
        # ---------------------------------------------------------

        raw_usage = {
        "blue": dps.Usage_pie if dps is not None else 0,
        "green": tank.Usage_pie if tank is not None else 0,
        "pink": heal.Usage_pie if heal is not None else 0,
    }

        # Convert to integer units of 2.5%
        usage = {
            color: int(value / 2.5 + 0.5)
            for color, value in raw_usage.items()
        }

        if sum(usage.values()) == 0:
            return None, None, None

        # Normalize to exactly 100% (40 units)
        difference = 40 - sum(usage.values())

        if difference:
            largest_role = max(usage, key=usage.get)
            usage[largest_role] += difference

        blue = usage["blue"] * 2.5
        green = usage["green"] * 2.5
        pink = usage["pink"] * 2.5

        def image_key(color, percentage):
            return f"{color}_{round(percentage * 10)}"

        has_blue = blue > 0
        has_green = green > 0
        has_pink = pink > 0

        role_count = sum((has_blue, has_green, has_pink))

        # THREE ROLES
        if role_count == 3:
            return (
                image_key("Green", 100),
                image_key("Blue", blue),
                image_key("Pink", pink),
            )

        # TWO ROLES
        if has_blue and has_pink:
            return (
                image_key("Pink", 100),
                image_key("Blue", blue),
                None,
            )

        if has_blue and has_green:
            return (
                image_key("Green", 100),
                image_key("Blue", blue),
                None,
            )

        if has_green and has_pink:
            return (
                image_key("Pink", 100),
                image_key("Green", green),
                None,
            )

        # ONE ROLE
        if has_blue:
            return "Blue_1000", None, None

        if has_green:
            return "Green_1000", None, None

        if has_pink:
            return "Pink_1000", None, None

        return None, None, None
    
    def proficiency_handler(self,hero, lv):
            # lv60 = 195/2 #AnimatedLord, Badge4, Gold
            # lv55 = 165/2 #AnimatedLord, Badge4, Gold
            # lv50 = 137.5/2 #AnimatedLord, Badge3, Gold
            # lv45 = 112.5/2 #Lord, Badge3, Gold
            # lv40 = 90/2 #Lord, Badge2, Gold
            # lv35 = 70/2 #Lord, Badge2, Purple
            # lv30 = 52.5/2 #Lord, Badge1, Purple
            # lv25 = 37/2 #Lord, Badge1
            # lv20 = 25/2 #Lord
            # lv15 = 15/2
            # lv10 = 7.5/2
            # lv5 = 2.5/2
            fps, sheet = get_mastery_fps(hero)
            if lv >= 55: #200:
                return True, "gold_frame_shad_ai", 4, hero + str(sheet), "Champion",fps
            elif lv >= 50: #140:
                return True, "gold_frame_shad_ai", 3, hero + str(sheet), "Champion",fps
            elif lv >= 45: #100:    
                return False, "gold_frame_shad_ai", 3, hero + "_l", "Guardian",fps
            elif lv >= 40: #100:    
                return False, "gold_frame_shad_ai", 2, hero + "_l", "Elite",fps
            elif lv >= 35: #80:
                return False, "purple_frame_shad_ai4", 2, hero + "_l", "Warrior",fps
            elif lv >= 30: #55:
                return False, 'purple_frame_shad_ai4', 1, hero + "_l", "Colonel",fps
            elif lv >= 25: #35:
                return False, False, 1, hero + "_l", "Count",fps
            elif lv >= 20: #25:
                return False, False, False, hero + "_l", "Lord",fps
            elif lv >= 15: #15:
                return False, False, False, hero, "Centurion",fps
            elif lv >= 10: #7.5:
                return False, False, False, hero, "Captain",fps
            elif lv >= 5: #2.5:
                return False, False, False, hero, "Knight",fps  
            else:
                return False, False, False, hero, "Agent",fps
            
    def proficiency_handlerAll(self,hours, hero):
            lv60 = 195 #AnimatedLord, Badge4, Gold
            lv55 = 165 #AnimatedLord, Badge4, Gold
            lv50 = 137.5 #AnimatedLord, Badge3, Gold
            lv45 = 112.5 #Lord, Badge3, Gold
            lv40 = 90 #Lord, Badge2, Gold
            lv35 = 70 #Lord, Badge2, Purple
            lv30 = 52.5 #Lord, Badge1, Purple
            lv25 = 37 #Lord, Badge1
            lv20 = 25 #Lord
            lv15 = 15
            lv10 = 7.5
            lv5 = 2.5

            if hours > lv55: #200:
                return True, "gold", 4, hero, "Champion"
            elif hours > lv50: #140:
                return True, "gold", 3, hero, "Champion" 
            elif hours > lv45: #100:    
                return False, "gold", 3, hero + "_l", "Guardian"
            elif hours > lv40: #100:    
                return False, "gold", 2, hero + "_l", "Elite"
            elif hours > lv35: #80:
                return False, "purp", 2, hero + "_l", "Warrior"
            elif hours > lv30: #55:
                return False, 'purp', 1, hero + "_l", "Colonel"
            elif hours > lv25: #35:
                return False, False, 1, hero + "_l", "Count"
            elif hours > lv20: #25:
                return False, False, False, hero + "_l", "Lord"
            elif hours > lv15: #15:
                return False, False, False, hero, "Centurion"
            elif hours > lv10: #7.5:
                return False, False, False, hero, "Captain"
            elif hours > lv5: #2.5:
                return False, False, False, hero, "Knight"
            else:
                return False, False, False, hero, "Agent"
    # ---------------------------

        #stat_names = config.load_ui_stats_config()
     #   stat_names_1 = stat_names[:2]
        #stat_names_2 = stat_names[3:7]
        #stats = self._buildStatTuple(hero, stat_names_1)
        #stats = ("Time",round(hero_timeH,1), False),("Usage", usage_pct, False)
        
        #mvp = hero.getHeroMvpPct()
        #avg_kills_match = hero.getHeroAvgKillsPerMatch()
        #killrate = hero.getHeroKillsPer10()

        #stats2 =   ("Mvp %", mvp, False),("Kills", hero.getHeroAvgKillsPerMatch(),self.db.stat_percentile(heroname, "kills_per_10", float(hero.getHeroKillsPer10()), min_samples=10)),("Deaths", hero.getHeroAvgDeathsPerMatch(),self.db.stat_percentile(heroname, "average_lifespan", float(hero.getHeroAvgLifespan()), min_samples=10)),(hero.string, int(round(hero.getHeroAvgDamagePerMatch() if role != "Strategist" else hero.getHeroAvgHealingPerMatch())), self.db.stat_percentile(heroname, f"{hero.string.lower()}_per_minute", float(hero.dpm), min_samples=10) if role != "Strategist" else self.db.stat_percentile(heroname, "healing_per_minute", float(hero.dpm), min_samples=10))
                      #("Assists", hero_obj.avg_assists_per_match,self.db.stat_percentile(hero, "assists_per_10", float(hero_obj.assists_per_10), min_samples=1)),(hero.string, int(round(hero.getHeroAvgDamagePerMatch() if role != "Strategist" else hero.getHeroAvgHealingPerMatch())), self.db.stat_percentile(hero, f"{hero.string.lower()}_per_minute", float(hero.dpm), min_samples=1) if role != "Strategist" else self.db.stat_percentile(hero, "healing_per_minute", float(hero.dpm), min_samples=1)),
                      #("Blocked", int(round(hero_obj.avg_damage_taken_per_match)), self.db.stat_percentile(hero, "total_damage_taken_per_minute", float(hero_obj.total_damage_taken_per_minute), min_samples=1)),
           

# ---------------------------
# Drop-in replacement usage
# ---------------------------
def create_player_frame(parent, player):
    return PlayerFrame(parent, player).build()

class App:
    def __init__(self, base_dpi_scale):
        self.match = None
        self.match_id = None
        self.refreshing_match = False
        self.base_dpi_scale = base_dpi_scale
        self._after_ids = set()
        # ---- ONE root for the life of the app ----
        self.root = create_root(self.base_dpi_scale)
        self.PlayerFrames: dict[str, PlayerFrame] = {}
        self.root.title("Capture Names")
        #t = time.perf_counter()
        if not config.mobile_mode:

            loaded_paths, families = call_register_fonts(self.root)
        #t = time.perf_counter() - t
        #print(f"Font registration took {t:.4f} seconds")
        #list_fonts()
        self.root.configure(bg="#151426")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # ---- page holder ----
        self.page = None

        # ---- state that used to be globals ----
        self.fonts = {}
        self.font_scale = 1

        self.bhidden = False
        self.bdebug_menu = False
        self.bHide = False
        self.hotkey_f6_id = None
        self.hotkey_f7_id = None
        self.hotkey_f8_id = None
        self.hwnd = None

        self.var1 = tk.BooleanVar()
        self.var2 = tk.BooleanVar()
        self.var3 = tk.BooleanVar()
        self.var4 = tk.BooleanVar()
        
        self.indicator_label = None
        self.lock_btn = None

        # Account Config UI state
        self.account_var = None
        self.account_combo = None
        self.account_editor = None

        # You had these as globals; keep as app state
        self.global_debugflag = False

        # Monitor state. The saved display is used for both launcher and match UI.
        self.monitors = get_monitors() if not config.mobile_mode else []
        self.selected_monitor_index = load_monitor_selection(self.monitors)
        #self.selected_monitor_index = 1
        # show first page
        self.show_launcher_page()
    def force_geometry(self, w, h, x, y):
        # apply twice, one tick apart (this fixes intermittent Windows behavior)
        geo = f"{w}x{h}+{x}+{y}"
        self.root.geometry(geo)
        self.root.update_idletasks()
        self.root.geometry(geo)

    def refresh_monitors(self):
        if config.mobile_mode:
            self.monitors = []
            self.selected_monitor_index = 0
            return

        old_device = None
        if self.monitors and 0 <= self.selected_monitor_index < len(self.monitors):
            old_device = self.monitors[self.selected_monitor_index].get("device")

        self.monitors = get_monitors()
        if not self.monitors:
            self.selected_monitor_index = 0
            return

        if old_device:
            for i, mon in enumerate(self.monitors):
                if mon.get("device") == old_device:
                    self.selected_monitor_index = i
                    return

        self.selected_monitor_index = min(self.selected_monitor_index, len(self.monitors) - 1)

    def get_selected_monitor(self):
        if config.mobile_mode or not self.monitors:
            return {
                "index": 0,
                "device": "Primary",
                "left": 0,
                "top": 0,
                "right": self.root.winfo_screenwidth(),
                "bottom": self.root.winfo_screenheight(),
                "width": self.root.winfo_screenwidth(),
                "height": self.root.winfo_screenheight(),
                "primary": True,
            }

        self.selected_monitor_index = max(
            0, min(self.selected_monitor_index, len(self.monitors) - 1)
        )
        return self.monitors[self.selected_monitor_index]

    def get_launcher_position(self):
        mon = self.get_selected_monitor()
        # Preserve your original launcher placement, but relative to selected monitor.
        return mon["left"] + (mon["width"] // 2) + s(175), mon["top"]
    # =========================
    # Page Switching Helpers
    # =========================
    def clear_page(self):
        self.PlayerFrames.clear()
        self.super_frame = None

        if self.page is not None:
            self.page.destroy()
            self.page = None

    def show_launcher_page(self):
        # Remove hotkeys registered by other pages if needed
        if self.match is not None:
            self.match.on_refresh = None

            timer = getattr(self.match, "refresh_timer", None)
            if timer is not None:
                timer.cancel()

            self.match = None
        self.unregister_hotkeys()
        self.cancel_all_afters()
        self.clear_page()
        

        self.page = tk.Frame(self.root, bg="#151426")
        self.page.pack()

        self.build_launcher(self.page)

    def show_match_page(self, players):
        self.unregister_hotkeys()
        self.cancel_all_afters()
        self.clear_page()
        self.page = tk.Frame(self.root, bg="black")
        self.page.pack()

        self.build_match_overview(self.page, players)

    def unregister_hotkeys(self):
        if not config.mobile_mode:
            for hid in (self.hotkey_f7_id, self.hotkey_f8_id,self.hotkey_f6_id):
                if hid is not None:
                    try:
                        keyboard.remove_hotkey(hid)
                    except Exception:
                        pass
        self.hotkey_f7_id = None
        self.hotkey_f8_id = None
        self.hotkey_f6_id = None

    def after_tracked(self, ms, func):
        aid = self.root.after(ms, func)
        self._after_ids.add(aid)
        return aid

    def after_idle_tracked(self, func):
        aid = self.root.after_idle(func)
        self._after_ids.add(aid)
        return aid

    def cancel_all_afters(self):
        for aid in list(self._after_ids):
            try:
                self.root.after_cancel(aid)
            except Exception:
                pass
        self._after_ids.clear()
    # =========================
    # Launcher Page (refactor of show_launcher)
    # =========================
    def get_account_list(self, d):
        return list(d.keys()) if isinstance(d, dict) else []

    # =========================
    # Account config helpers
    # config.account_config_json is the PATH to the JSON file.
    # Expected format:
    # {
    #     "set": "ProfChloroform",
    #     "accounts": {
    #         "ProfChloroform": 1324925930
    #     }
    # }
    # =========================
    def load_account_config(self):
        data = config.account_config_json

        if not isinstance(data, dict):
            data = {}

        accounts = data.get("accounts")
        if not isinstance(accounts, dict):
            accounts = {}
            data["accounts"] = accounts

        # If the JSON is empty, keep the currently configured account available
        # so the combobox still has something useful to display.
        fallback_name = str(getattr(config, "USER_NAME", "") or "").strip()
        fallback_uid = getattr(config, "USER_UID", None)
        if not accounts and fallback_name and fallback_uid is not None:
            accounts[fallback_name] = fallback_uid

        selected = data.get("set")
        if selected not in accounts:
            selected = next(iter(accounts), "")
            data["set"] = selected

        return data

    def save_account_config(self, data):
        path = config.ap3
        folder = os.path.dirname(os.path.abspath(path))
        if folder:
            os.makedirs(folder, exist_ok=True)

        # Write atomically so the JSON is not left half-written if something
        # interrupts the save.
        temp_path = f"{path}.tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        os.replace(temp_path, path)

    def apply_account_to_runtime(self, name, uid):
        # Keep the already-imported config module in sync immediately.
        config.USER_NAME = name
        config.USER_UID = uid

    def refresh_account_combo(self, preferred_name=None):
        if not getattr(self, "account_combo", None) or not getattr(self, "account_var", None):
            return

        try:
            if not self.account_combo.winfo_exists():
                return
        except tk.TclError:
            return

        data = self.load_account_config()
        accounts = data.get("accounts", {})
        names = self.get_account_list(accounts)
        self.account_combo["values"] = names

        selected = preferred_name if preferred_name in accounts else data.get("set", "")
        if selected not in accounts:
            selected = names[0] if names else ""

        self.account_var.set(selected)
        if selected in names:
            self.account_combo.current(names.index(selected))

    def account_selected(self, event=None):
        selected = self.account_var.get().strip() if self.account_var else ""
        if not selected:
            return

        data = self.load_account_config()
        accounts = data.get("accounts", {})
        if selected not in accounts:
            return

        data["set"] = selected
        self.save_account_config(data)
        self.apply_account_to_runtime(selected, accounts[selected])
        print(f"Active account: {selected} ({accounts[selected]})")

    def open_account_editor(self):
        from tkinter import ttk, messagebox

        # Only allow one account editor at a time.
        editor = getattr(self, "account_editor", None)
        if editor is not None:
            try:
                if editor.winfo_exists():
                    editor.lift()
                    editor.focus_force()
                    return
            except tk.TclError:
                pass

        data = self.load_account_config()
        accounts = data.setdefault("accounts", {})

        editor = tk.Toplevel(self.root)
        self.account_editor = editor
        editor.title("Add / Edit Account")
        editor.configure(bg="#151426")
        editor.resizable(False, False)
        editor.attributes("-topmost", True)

        try:
            editor.transient(self.root)
        except tk.TclError:
            pass

        selected_var = tk.StringVar(master=editor)
        name_var = tk.StringVar(master=editor)
        uid_var = tk.StringVar(master=editor)
        state = {"original_name": None}

        tk.Label(
            editor,
            text="Account",
            bg="#151426",
            fg="white",
            font=fonttk("Rajdhani", "bold", 10),
        ).grid(row=0, column=0, padx=s(10), pady=(s(10), s(5)), sticky="w")

        editor_combo = ttk.Combobox(
            editor,
            textvariable=selected_var,
            values=["<New Account>"] + self.get_account_list(accounts),
            state="readonly",
            width=25,
        )
        editor_combo.grid(row=0, column=1, padx=s(10), pady=(s(10), s(5)), sticky="ew")

        tk.Label(
            editor,
            text="Username",
            bg="#151426",
            fg="white",
            font=fonttk("Rajdhani", "bold", 10),
        ).grid(row=1, column=0, padx=s(10), pady=s(5), sticky="w")

        name_entry = tk.Entry(editor, textvariable=name_var, width=28)
        name_entry.grid(row=1, column=1, padx=s(10), pady=s(5), sticky="ew")

        tk.Label(
            editor,
            text="UID",
            bg="#151426",
            fg="white",
            font=fonttk("Rajdhani", "bold", 10),
        ).grid(row=2, column=0, padx=s(10), pady=s(5), sticky="w")

        uid_entry = tk.Entry(editor, textvariable=uid_var, width=28)
        uid_entry.grid(row=2, column=1, padx=s(10), pady=s(5), sticky="ew")

        def load_selected_account(event=None):
            chosen = selected_var.get()
            if chosen == "<New Account>":
                state["original_name"] = None
                name_var.set("")
                uid_var.set("")
                name_entry.focus_set()
                return

            if chosen in accounts:
                state["original_name"] = chosen
                name_var.set(chosen)
                uid_var.set(str(accounts[chosen]))

        def begin_new_account():
            selected_var.set("<New Account>")
            state["original_name"] = None
            name_var.set("")
            uid_var.set("")
            name_entry.focus_set()

        def save_account():
            nonlocal data, accounts

            new_name = name_var.get().strip()
            uid_text = uid_var.get().strip()

            if not new_name:
                messagebox.showerror("Invalid Account", "Username cannot be empty.", parent=editor)
                return

            try:
                uid = int(uid_text)
            except ValueError:
                messagebox.showerror("Invalid UID", "UID must be a whole number.", parent=editor)
                return

            if uid <= 0:
                messagebox.showerror("Invalid UID", "UID must be greater than zero.", parent=editor)
                return

            original_name = state["original_name"]
            active_name = data.get("set", "")

            # Editing an existing account.
            if original_name is not None:
                if original_name not in accounts:
                    messagebox.showerror(
                        "Account Missing",
                        "That account no longer exists in the JSON file.",
                        parent=editor,
                    )
                    return

                if new_name != original_name and new_name in accounts:
                    messagebox.showerror(
                        "Account Exists",
                        f'An account named "{new_name}" already exists.',
                        parent=editor,
                    )
                    return

                if new_name != original_name:
                    del accounts[original_name]
                accounts[new_name] = uid

                # Renaming the active account must also rename "set".
                if active_name == original_name:
                    data["set"] = new_name

            # Adding a new account.
            else:
                if new_name in accounts:
                    messagebox.showerror(
                        "Account Exists",
                        f'An account named "{new_name}" already exists.',
                        parent=editor,
                    )
                    return

                accounts[new_name] = uid

                # A newly-added account becomes the selected account.
                data["set"] = new_name

            self.save_account_config(data)

            active_name = data.get("set", "")
            if active_name in accounts:
                self.apply_account_to_runtime(active_name, accounts[active_name])

            # Update both dropdowns immediately without rebuilding Config UI.
            self.refresh_account_combo(preferred_name=active_name)
            editor_combo["values"] = ["<New Account>"] + self.get_account_list(accounts)
            selected_var.set(new_name)
            state["original_name"] = new_name

            messagebox.showinfo("Account Saved", f'Account "{new_name}" was saved.', parent=editor)

        editor_combo.bind("<<ComboboxSelected>>", load_selected_account)

        button_row = tk.Frame(editor, bg="#151426")
        button_row.grid(
            row=3,
            column=0,
            columnspan=2,
            padx=s(10),
            pady=(s(8), s(10)),
            sticky="ew",
        )

        tk.Button(
            button_row,
            text="New",
            command=begin_new_account,
        ).pack(side="left", padx=(0, s(5)))

        tk.Button(
            button_row,
            text="Save",
            command=save_account,
        ).pack(side="left", padx=s(5))

        tk.Button(
            button_row,
            text="Close",
            command=editor.destroy,
        ).pack(side="right", padx=(s(5), 0))

        # Start by editing the account currently selected in the main combobox.
        current = ""
        if getattr(self, "account_var", None):
            current = self.account_var.get().strip()
        if current not in accounts:
            current = data.get("set", "")

        if current in accounts:
            selected_var.set(current)
            state["original_name"] = current
            name_var.set(current)
            uid_var.set(str(accounts[current]))
        else:
            begin_new_account()

        editor.columnconfigure(1, weight=1)
        editor.bind("<Return>", lambda event: save_account())
        name_entry.focus_set()

    def build_launcher(self, parent):
        # ----- your original top-of-function setup -----
        self.font_scale = 2 if config.mobile_mode else 1
        font_sizes = list(range(6, 70))
        self.fonts = {size: scale_font(self.font_scale, size) for size in font_sizes}
        
        self.bhidden = False
        self.bdebug_menu = False

        # Position launcher on the monitor selected in Config.
        self.refresh_monitors()
        x, y = self.get_launcher_position()
        self.bConfigUI = False

        # Register fonts
        #if not config.mobile_mode:
            #loaded_paths, families = call_register_fonts(self.root)

        # ----- build UI into parent (NOT root directly) -----
        launcher_width = s(230)
        launcher_content_width = launcher_width - s(20)
        title_bar2 = tk.Frame(parent, bg="#141420", relief="solid", width=s(launcher_width), height=s(17))
        title_bar2.pack(fill="x", side="top", ipady=3)
        title_bar2.pack_propagate(False)

        main = tk.Frame(parent, bg="#151426", relief="solid", height=s(70), width=s(launcher_width))
        main.pack(fill="x", padx=s(10), pady=s(5), side="bottom")

        deb = tk.Frame(parent, bg="#151426", relief="solid", height=s(30), width=s(launcher_width))

        lef = tk.Frame(deb, bg="#151426", relief="solid", height=s(30), width=s(launcher_width))
        #rig = tk.Frame(deb, bg="#151426", relief="solid", height=30, width=125)
        lef.pack(fill="x", side="top",expand=True)
        lef.pack_propagate(False)
        #rig.pack(fill="x", side="top")
        self.ui_config = tk.Frame(deb, bg="#151426", relief="solid", height=s(315), width=s(launcher_width))
        #ui_config.pack(fill="both", padx=0, pady=0, side="bottom")
        #ui_config.pack_forget()

        def show_ui_config():
            from tkinter import ttk
            self.bConfigUI = not self.bConfigUI
            
            if not self.bConfigUI:

                self.ui_config.destroy()
            else:
                self.ui_config = tk.Frame(deb, bg="#151426", relief="solid", height=s(315), width=s(launcher_width))
                stat_labels = ["Stat 1", "Stat 2", "Stat 3", "Stat A", "Stat B", "Stat C", "Stat D"]
                stat_list = config.load_ui_stats_config()


                FULL_LIST = [
                    "Games", "Time", "Usage", "Win %", "KD/KDA", "Mvp %", 
                    "Kills", "Deaths", "Assists", "Damage/Healing", "Blocked","Accuracy"
                
                ]

                # container
                self.ui_config.pack(fill="both", padx=0, pady=0, side="top")
                self.ui_config.pack_propagate(False)

                combo_vars = []
                combos = []

                # -------------------------
                # Monitor selection
                # -------------------------
                self.refresh_monitors()
                monitor_names = []
                for i, mon in enumerate(self.monitors):
                    primary = " (Primary)" if mon.get("primary") else ""
                    monitor_names.append(
                        f"Monitor {i + 1} - {mon['width']}x{mon['height']}{primary}"
                    )
                user_row = tk.Frame(self.ui_config, bg=self.ui_config.cget("bg"))
                user_row.pack(fill="x", padx=s(8), pady=(s(5), s(8)))

                # config.account_config_json is the JSON FILE PATH, not the loaded dict.
                account_data = self.load_account_config()
                accounts = account_data.get("accounts", {})
                names = self.get_account_list(accounts)
                setname = account_data.get("set", "")

                # Keep the StringVar on self. A local StringVar can be garbage
                # collected after show_ui_config() returns, which causes a
                # readonly ttk.Combobox to lose the displayed value.
                self.account_var = tk.StringVar(master=self.root, value=setname)

                tk.Label(
                    user_row,
                    text="Account",
                    bg=self.ui_config.cget("bg"),
                    fg="white",
                    font=fonttk("Rajdhani", "bold", 10),
                ).pack(side="left", padx=(0, s(8)))

                self.account_combo = ttk.Combobox(
                    user_row,
                    textvariable=self.account_var,
                    values=names,
                    state="readonly",
                    width=12,
                )
                self.account_combo.pack(side="left", fill="x", expand=True)

                # Force ttk to use the saved "set" account as its initial
                # selection, without requiring the user to click the dropdown.
                if setname in names:
                    self.account_combo.current(names.index(setname))

                self.account_combo.bind("<<ComboboxSelected>>", self.account_selected)

                account_butt = tk.Button(
                    user_row,
                    text="Add",
                    command=self.open_account_editor,
                )
                account_butt.pack(side="left", padx=(s(5), 0))
                monitor_row = tk.Frame(self.ui_config, bg=self.ui_config.cget("bg"))
                monitor_row.pack(fill="x", padx=s(8), pady=(s(5), s(8)))

                tk.Label(
                    monitor_row, 
                    text="Monitor",
                    bg=self.ui_config.cget("bg"),
                    fg="white",
                    font=fonttk("Rajdhani", "bold", 10),
                ).pack(side="left", padx=(0, s(8)))

                monitor_var = tk.StringVar()
                if monitor_names:
                    self.selected_monitor_index = max(
                        0, min(self.selected_monitor_index, len(monitor_names) - 1)
                    )
                    monitor_var.set(monitor_names[self.selected_monitor_index])
                else:
                    monitor_names = ["Primary Monitor"]
                    monitor_var.set(monitor_names[0])

                monitor_combo = ttk.Combobox(
                    monitor_row,
                    textvariable=monitor_var,
                    values=monitor_names,
                    state="readonly",
                    width=24,
                )
                monitor_combo.pack(side="left", fill="x", expand=True)

                def refresh_combobox_values(event=None):
                    # current selections across all 6 boxes
                    current_values = [var.get() for var in combo_vars]

                    for i, combo in enumerate(combos):
                        current_value = combo_vars[i].get()

                        # exclude values selected in OTHER boxes
                        used_by_others = {v for j, v in enumerate(current_values) if j != i and v}

                        allowed = [item for item in FULL_LIST if item not in used_by_others]

                        # make sure this combo keeps showing its own current value
                        if current_value and current_value not in allowed:
                            allowed.insert(0, current_value)

                        combo["values"] = allowed

                # build 6 dropdowns
                for i in range(len(stat_labels)):
                    label = stat_labels[i] if i < len(stat_labels) else f"Stat {i+1}" 
                    row = tk.Frame(self.ui_config, bg=self.ui_config.cget("bg"))
                    row.pack(fill="x", padx=s(8), pady=s(4))

                    tk.Label(
                        row,
                        text=label,
                        bg=self.ui_config.cget("bg"),
                        fg="white"
                    ).pack(side="left", padx=(0, s(8)))

                    var = tk.StringVar(value=stat_list[i])
                    combo = ttk.Combobox(
                        row,
                        textvariable=var,
                        state="readonly",
                        width=s(20)
                    )
                    combo.pack(side="left", fill="x", expand=True)

                    combo_vars.append(var)
                    combos.append(combo)

                    combo.bind("<<ComboboxSelected>>", refresh_combobox_values)

                def save_ui_config():
                    selected_stats = [var.get() for var in combo_vars]
                    config.save_ui_stats_config(selected_stats)   # adjust to your save function

                    if self.monitors:
                        selected = monitor_combo.current()
                        if selected >= 0:
                            self.selected_monitor_index = selected
                            save_monitor_selection(selected, self.monitors)

                    self.bConfigUI = False
                    self.ui_config.destroy()

                    # Move launcher immediately to the newly selected monitor.
                    self.root.update_idletasks()
                    lx, ly = self.get_launcher_position()
                    self.root.geometry(f"+{lx}+{ly}")

                sav = tk.Button(
                    self.ui_config,
                    bg="#FCD92E",
                    fg="#151426",
                    relief="flat",
                    command=save_ui_config,
                    cursor="hand2",
                    text="Save and Close",
                    font=fonttk("Rajdhani", "bold", 12)
                )
                sav.pack(pady=s(10))

                refresh_combobox_values()

            # sav = tk.Button(ui_config, bg="#FCD92E", fg="#151426", relief="flat", command=save_ui_config(), cursor="hand2",
            #                      text="Save and Close", font=fonttk("Rajdhani", 'bold', 12))
            # stat1 = ttk.Combobox(ui_config, values=stat_list, state="readonly")
            # ui_config.pack(fill="both", padx=0, pady=0, side="bottom")

            
        # set your vars (these globals can stay globals if you want, but this is cleaner)
        global global_random_ban, global_random_matchup, global_dex, global_debugmode
        global_debugmode = config.debug_mode

        self.var1.set(global_random_ban)
        self.var2.set(global_random_matchup)
        self.var3.set(global_dex)
        self.var4.set(global_debugmode)

        # ---- checkbox setup ----
        frame = lef
        self.global_debugflag = False
        if config.debug_mode:
            #
            
            
    
            #cb2 = tk.Checkbutton(lef, bg="#151426", fg="white", selectcolor="#151426",
                                #text="Random Matchup", font=fonttk(carbon, 10), variable=self.var2)
           # cb1.pack(anchor="w")
            #cb2.pack(anchor="w")
            self.global_debugflag = True

        #cb3 = tk.Checkbutton(frame, bg="#151426", fg="white", selectcolor="#151426",
                            # text="Use Classic Logic", font=fonttk(carbon, 10), variable=self.var3)
        cb4 = tk.Checkbutton(lef, bg="#151426", fg="white", selectcolor="#151426",
                             text="Debug", font=fonttk(carbon, 10), variable=self.var4)
        #cb3.pack(anchor="w")
        cb4.pack(side= "right", anchor="c",expand=True,padx=(s(5),s(5))) 



        
        cb1 = tk.Button(lef, bg="#FCD92E", fg="#151426", relief="flat", command=show_ui_config,cursor="hand2",
                                 text="Config", font=fonttk("Rajdhani", 'normal', 12))
        cb1.pack(side="left",anchor="c",expand=True,padx=(s(5),s(5)))

        byname = tk.Button(lef, bg="#FCD92E", fg="#151426", relief="flat", command=lambda: self.search_by_name(toggle_debug),cursor="hand2",
                                 text="By Name", font=fonttk("Rajdhani", 'normal', 12))
        byname.pack(side="left",anchor="c",expand=True,padx=(s(5),s(5)))
        # ---- local funcs that need access to widgets ----
        def toggle_hide():
            self.bhidden = not self.bhidden
            if self.bhidden:
                if self.bdebug_menu:
                    deb.pack_forget()
                else:
                    main.pack_forget()
                hide_btn2.config(text="Show(F7)")
            else:
                if self.bdebug_menu:
                    deb.pack(fill="x", padx=0, pady=s(6), side="bottom")
                else:
                    main.pack(fill="x", padx=s(10), pady=s(5), side="bottom")
                hide_btn2.config(text="Hide(F7)")
            self.root.update_idletasks()
            #self.root.geometry("")

        def toggle_clickthrough_0():
            # keep your existing behavior here; just use self.* where needed
            global is_clickthrough
            if is_clickthrough:
                self.make_interactive()
                if self.indicator_label:
                    self.indicator_label.config(text="")
                    self.lock_btn.config(
                        text="Lock(F6)", fg="white"
                    )
            else:
                self.make_clickthrough()
                if self.indicator_label:
                    self.indicator_label.config(text="🔒", fg="red")
                    self.lock_btn.config(
                        text="Unlock(F6)", fg="#ffa0a0"
                    )
            is_clickthrough = not is_clickthrough

        def toggle_debug():
            # This is your existing toggle_debug logic,
            # but referencing self.var* and local widgets
            self.bdebug_menu = not self.bdebug_menu

            if self.bhidden:
                self.bhidden = False
                hide_btn2.config(text="Hide(F7)")

            if self.bdebug_menu:
                main.pack_forget()
                debug_btn.config(text="Back")

                config.dex = self.var3.get()
                config.debug_mode = self.var4.get()

                deb.pack(fill="none", padx=0, pady=s(6), side="bottom")
            else:
                config.dex = self.var3.get()
                config.debug_mode = self.var4.get()

                deb.pack_forget()
                debug_btn.config(text="Debug")
                main.pack(fill="x", padx=s(10), pady=s(5), side="bottom")

        def trigger1(flag, tvar_value):
            # This replaces "root.destroy() + call other GUI"
            #t = time.perf_counter()
            if flag:
                config.randomize_ban = True
            global is_clickthrough
            if is_clickthrough:
            
                self.toggle_clickthrough_0()    
            toggle_hide()
            initialize_hide_pass(None, None, None, None)

            # call your existing bridge function but with shared root

            self.on_f8_pressed(tvar_value)
            #print(f"Triggered F8 in {time.perf_counter() - t:.2f} seconds.")

        # ---- title bar buttons ----
        close_btn2 = tk.Button(
            title_bar2, command=lambda: close2(self.root),
            text="x", width=s(2), height=1, fg="white", relief="flat",
            bg="#141420", font=fonttk(exo, 12, 'normal'), cursor="hand2"
        )
        close_btn2.pack(side="right", padx=0)

        hide_btn2 = tk.Button(
            title_bar2, command=toggle_hide,
            text="Hide(F7)", relief="flat", fg="white", bg="#141420",
            font=fonttk(carbon, 10, 'normal'), cursor="hand2"
        )
        hide_btn2.pack(side="right", padx=1)

        debug_btn = None
        if config.debug_mode or config.debug_menu:
            debug_btn = tk.Button(
                title_bar2, command=toggle_debug,
                text="Debug", relief="flat", fg="#FCD92E", bg="#141420",
                font=fonttk(carbon, 10, 'normal'), cursor="hand2"
            )
            debug_btn.pack(side="right", padx=1)

        self.lock_btn = tk.Button(
            title_bar2, command=self.toggle_clickthrough_0,
            text="Lock(F6)", relief="flat", fg="white", bg="#141420",
            font=fonttk(carbon, 10, 'normal'), cursor="hand2"
        )
        self.lock_btn.pack(side="right", padx=1)

        self.indicator_label = tk.Label(
            title_bar2, text="", fg="white", bg="#141420", font=fonttk("Arial", 12)
        )
        self.indicator_label.pack(side="left", padx=0)

        # hotkey
        if not config.mobile_mode:
            self.hotkey_f7_id = keyboard.add_hotkey(
                "f7",
                lambda: self.root.after(0, toggle_hide)
            )
            self.hotkey_f6_id = keyboard.add_hotkey(
                "f6",
                lambda: self.root.after(0, self.toggle_clickthrough_0)
            )

            self.hotkey_f8_id = keyboard.add_hotkey('f8', lambda: self.root.after(0, lambda: trigger1(self.var1.get(),self.tvar.get())))

        # main button (your bans trigger)
        fra = tk.Frame(main, bg="#151426", relief="solid", height=s(33), width=s(launcher_content_width))
        fra.pack(side="top", expand=True)
        fra.pack_propagate(False)
        self.search = tk.Frame(main, bg="#151426", relief="solid", height=s(33), width=s(launcher_content_width))

        def search_by_name_toggle():
            print("Manual mode toggled:", self.var5.get())
            if self.var5.get():
                self.search.pack(side="bottom", fill="both",expand=True)
                entry.bind("<FocusIn>", clear_on_click)
                self.search.pack_propagate(False)
            else:
                self.search.pack_forget()
                self.var5.set(False)
                self.tvar.set('Name(s): "EyeingFlux, BicZilla"')
        

        button = tk.Button(
            fra,
            text="Bans F8", height=1, state="normal",
            relief="flat", bg="#FCD92E",
            font=fonttk("Rajdhani SemiBold", 'bold', 13),
            command=lambda: trigger1(self.var1.get(), self.tvar.get()),
            cursor="hand2"
        )
        # -------------------------
        # Account selection
        # -------------------------
        account_data = self.load_account_config()
        accounts = account_data.get("accounts", {})
        account_names = self.get_account_list(accounts)
        setname = account_data.get("set", "")

        self.account_var = tk.StringVar(master=self.root, value=setname)

        # tk.Label(
        #     fra,
        #     text="Account",
        #     bg="#151426",
        #     fg="white",
        #     font=fonttk("Rajdhani", "bold", 10),
        # ).pack(side="left", padx=(0, s(4)))
        from tkinter import ttk

        st = ttk.Style()
        st.theme_use("clam")
        bd = "#7c75a3"
        bg = "#343047"
        y ="#343047"
        st.configure(
            "Custom.TCombobox",
            fieldbackground=bg,
            background=bg,
            foreground="#FFFFFF",

            bordercolor=bd,
            lightcolor=bd,
            darkcolor=bd,

            arrowcolor="#E9D6FF",
            borderwidth=1,
            relief="raised"
        )
        st.map(
            "Custom.TCombobox",
            fieldbackground=[("readonly", bg)],
            foreground=[("readonly", "#FFFFFF")],
            selectbackground=[("readonly", bg)],
            selectforeground=[("readonly", "#FFFFFF")],
            lightcolor=[
                ("focus", y),
                ("readonly", y),
            ],
            darkcolor=[
                ("focus", y),
                ("readonly", y),
            ],
        )
        self.account_combo = ttk.Combobox(
            fra,
            textvariable=self.account_var,
            style="Custom.TCombobox",
            font=fonttk("Saira SemiCondensed", 12, "normal"),
            values=account_names,
            state="readonly",
            width=12,
            height=5,
        )
        self.account_combo.pack(side="right", padx=(s(4), s(0)))

        if setname in account_names:
            self.account_combo.current(account_names.index(setname))

        self.account_combo.bind("<<ComboboxSelected>>", self.account_selected)

        # account_butt = tk.Button(
        #     fra,
        #     text="Add",
        #     command=self.open_account_editor,
        #     relief="flat",
        #     cursor="hand2",
        # )
        # account_butt.pack(side="left", padx=(0, s(10)))
        self.var5 = tk.BooleanVar()
        # man = tk.Checkbutton(
        #     fra, bg="#151426", fg="white", selectcolor="#151426",
        #     text="By Name", font=fonttk("Rajdhani", 10,"normal"), variable=self.var5, command=search_by_name_toggle)
        # man.pack(side="right", padx=(0, 0))
        # button2 = tk.Button(
        #     fra,
        #     text="Search", state="normal",
        #     relief="flat", bg="#FCD92E",
        #     font=fonttk("Rajdhani Medium", 'normal', 12),
        #     command=lambda: lookup(self.tvar.get()),
        #     cursor="hand2"
        # )
        self.tvar = tk.StringVar()
        self.tvar.set('Name(s): "EyeingFlux, BicZilla"')
        entry = tk.Entry(self.search, textvariable=self.tvar,  highlightthickness=1, highlightbackground="#FFFFFF", highlightcolor="#FCD92E",bg="#D8D4F8", width = s(28),fg="#151426", relief="solid", font=fonttk(rajdhani_medium, 'normal', 10), justify="left")

        button.pack(side="right",padx=(s(2),s(6)),expand=False)

        entry.pack(side="bottom",pady=(s(5),0),ipady=s(2),expand=False)
        # button2.pack(side="left",padx=(0,0),expand=False)
        def clear_on_click(event):
            event.widget.delete(0, tk.END)

        entry.bind("<FocusIn>", clear_on_click)
        close_btn2.bind("<Enter>", lambda e: close_btn2.config(bg="#d41c1c"))
        close_btn2.bind("<Leave>", lambda e: close_btn2.config(bg="#141420"))

        
        hide_btn2.bind("<Enter>", lambda e: hide_btn2.config(bg="#31314D"))
        hide_btn2.bind("<Leave>", lambda e: hide_btn2.config(bg="#141420"))
        self.lock_btn.bind("<Enter>", lambda e: self.lock_btn.config(bg="#31314D"))
        self.lock_btn.bind("<Leave>", lambda e: self.lock_btn.config(bg="#141420"))
        def lookup(name):
            print("Looking up", name)
        button.config(state="normal", bg="#FCD92E", cursor="hand2")
        button.bind("<Enter>", lambda e, b=button: b.config(bg="#A18D25"))
        button.bind("<Leave>", lambda e, b=button: b.config(bg="#FCD92E"))

        # your hide init
        initialize_hide_pass(toggle_hide, deb, main, hide_btn2)

        self.root.update_idletasks()
        self.root.geometry("")              # <-- critical: reset to requested size
        self.root.update_idletasks()
        x, y = self.get_launcher_position()
        self.root.geometry(f"+{x}+{y}")     # restore position on selected monitor

        if not config.mobile_mode:
            try:
                self.hwnd = win32gui.FindWindow(None, self.root.title())
            except Exception:
                self.hwnd = None

    # =========================
    # Match Overview Page (refactor of show_gui)
    # =========================

    def setup_super_frame(self, parent):
        """
        Create the fixed logical 2560x1440 parent used to position PlayerFrames.

        PlayerFrame itself is intentionally left unchanged. Each PlayerFrame is
        instead given a small holder frame that is placed at an (x, y) offset
        inside this SuperFrame.
        """

        canvas = tk.Canvas(parent, relief="flat", borderwidth=0, highlightthickness=0, width=s(SUPER_FRAME_WIDTH), height=s(SUPER_FRAME_HEIGHT))
        canvas.pack(side="top", anchor="nw", fill="both", expand=True)
        canvas.pack_propagate(False)  # Remove window decorations

                        
        super_frame = SuperFrame(
            master=canvas,
            width=s(SUPER_FRAME_WIDTH),
            height=s(SUPER_FRAME_HEIGHT),
            
        )
        super_frame.pack(side="top",fill="both", expand=True)
        super_frame.createSuperFrameImage(img_key="bgDLSS5", anc="nw", x=0, y=0)


        # Keep the SuperFrame at its requested 2560x1440 logical size instead of
        # allowing its children to determine its dimensions.
        
        return super_frame


    def build_match_overview(self, parent, players):
        global NAMEPLATES
        NAMEPLATES = []

        self.root.title("Match Overview")
        self.stat_frame_height = 112# 145 #112
        self.player_frame_width = 380
        width = 2560
        he = 12 if SCALE != 1 else 0
        h = 1440
        w = 2560
        
        h = 1440

        # Use the selected monitor's virtual-desktop origin.
        self.root.overrideredirect(True)

        self.refresh_monitors()
        self.monitor = self.get_selected_monitor()

        self.x_m = self.monitor["left"]
        self.y_m = self.monitor["top"]

        w = 2560
        h = 1440

        self.force_geometry(w, h, self.x_m, self.y_m)

        self.after_idle_tracked(
            lambda: self.force_geometry(w, h, self.x_m, self.y_m)
        )
        self.after_tracked(
            30,
            lambda: self.force_geometry(w, h, self.x_m, self.y_m)
        )
        #self.root.after(0, lambda: print("actual", self.root.winfo_x(), self.root.winfo_y()))
        self.root.configure(bg="black")

        title_bar = tk.Frame(parent, bg="#141420", relief="groove", height=s(30), width=s(width))
        title_bar.pack(fill="x", side="top", expand=True)

        player_frames = tk.Frame(parent, relief="flat", borderwidth=0, highlightthickness=0,bg="#141420")
        player_frames.pack(side="top", fill="both", padx=0, pady=0, expand=True)

        

        def toggle_hide():
            self.bHide = not self.bHide
            if self.bHide:
                player_frames.pack_forget()
                hide_btn.config(text="Show(F7)")
                self.root.update_idletasks()
                self.force_geometry(w, s(30), self.x_m, self.y_m)
            else:
                player_frames.pack(side="bottom", fill="both", expand=True)
                hide_btn.config(text="Hide(F7)")
                self.root.update_idletasks()
                self.force_geometry(w, h, self.x_m, self.y_m)

        def go_back_to_launcher():
            # Instead of destroying root, just go back
            #import tracker_trim
            #tracker_trim.BROWSER.kill_all()
            self.show_launcher_page()

        close_btn = tk.Button(
            title_bar,
            command=go_back_to_launcher,  # <--- key change
            text="x", width=s(2), height=s(1),
            fg="white", relief="flat", bg="#141420",
            font=fonttk(exo, 12, 'normal'), cursor="hand2"
        )
        close_btn.pack(side="right", padx=0)

        hide_btn = tk.Button(
            title_bar, command=toggle_hide, text="Hide(F7)",
            relief="flat", fg="white", bg="#141420",
            font=fonttk(carbon, 10, 'normal'), cursor="hand2"
        )
        hide_btn.pack(side="right", padx=10)

        self.lock_btn = tk.Button(
            title_bar, command=self.toggle_clickthrough_0,
            text="Lock(F6)", relief="flat", fg="white", bg="#141420",
            font=fonttk(carbon, 10, 'normal'), cursor="hand2"
        )
        self.lock_btn.pack(side="right", padx=10)
        global bLiveDebug
        bLiveDebug = config.debug_mode

        
        self.refresh_btn = tk.Button(
            title_bar,
            command=self.refresh_live_match,
            text="Refresh Match",
            relief="flat",
            fg="white",
            bg="#141420",
            font=fonttk(carbon, 10, 'normal'),
            cursor="hand2"
        )

        self.refresh_btn.pack(side="right", padx=10)

        self.indicator_label = tk.Label(
            title_bar, text="", fg="white", bg="#141420", font=fonttk("Arial", 12)
        )
        self.indicator_label.pack(side="left", padx=0)

        if not config.mobile_mode:
           
            self.hotkey_f7_id = keyboard.add_hotkey(
                "f7",
                lambda: self.root.after(0, toggle_hide)
            )
            self.hotkey_f6_id = keyboard.add_hotkey(
                "f6",
                lambda: self.root.after(0, self.toggle_clickthrough_0)
            )

        close_btn.bind("<Enter>", lambda e: close_btn.config(bg="#d41c1c"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(bg="#141420"))


        hide_btn.bind("<Enter>", lambda e: hide_btn.config(bg="#31314D"))
        hide_btn.bind("<Leave>", lambda e: hide_btn.config(bg="#141420"))
        self.lock_btn.bind("<Enter>", lambda e: self.lock_btn.config(bg="#31314D"))
        self.lock_btn.bind("<Leave>", lambda e: self.lock_btn.config(bg="#141420"))
        # Your existing logic
        #top_player = max(players, key=lambda p: float(p.playermvp.strip('%')))
        #top_player.ace = True

        #rank_players(players)
        # for p in players:
        #     print(
        #         f"{p.best_rank}. {p.name}  | "
        #         f"Final={p.final_score:.3f}  "
        #         f"(Overall={p.overall_score:.3f}, {p.best_hero}(Best Char Score)={p.char1_score:.3f})"
        #     )
        t = time.perf_counter()
        from stats_db import StatsDB
        from stats_db_diff_queue import append_diff_jsonl
        global DB
        DB = StatsDB()

        # Build one fixed 2560x1440 coordinate space first. PlayerFrame is left
        # untouched; each instance receives a holder frame positioned relative
        # to this SuperFrame.
        self.super_frame = self.setup_super_frame(player_frames)
        self.player_frame_slots = []
        self.coordinates = {
                            "6": {
                                "1": (0, 10),
                                "2": (425, 10),
                                "3": (850, 10),
                                "4": (1275, 10),
                                "5": (1700, 10),
                                "6": (2125, 10),
                            },
                            "5": {
                                "1": (80, 10),
                                "2": (572, 10),
                                "3": (1064, 10),
                                "4": (1556, 10),
                                "5": (2048, 10),
                            },
                            "4": {
                                "1": (164, 10),
                                "2": (766, 10),
                                "3": (1368, 10),
                                "4": (1970, 10),
                            },
                            "3": {
                                "1": (286, 10),
                                "2": (1068, 10),
                                "3": (1848, 10),
                            },
                            "2": {
                                "1": (572, 10),
                                "2": (1556, 10),
                            },
                            "1": {
                                "1": (1168, 10),
                            },
                        }
        t = time.perf_counter()
        p_count = len(players)
        idx = 1
        qty = len(players)
        teams = {
            team_id: f"team{i}"
            for i, (team_id, count) in enumerate(
                ((tid, count) for tid, count in Player.team_counts.items() if count > 1),
                start=1
            )
        }
        for player in players:
            # Default placement preserves the old side-by-side layout, but the
            # values are now true offsets from the SuperFrame's top-left corner.
            # Change either value here later to freely position each PlayerFrame.
            x, y = self.coordinates.get(str(p_count), {}).get(str(idx), (0, 44))
            idx += 1
            pf = PlayerFrame(self.super_frame, player, x, y,qty,teams,self.monitor )
            pf.build()
            self.PlayerFrames[player.Id] = pf
            
            
            #create_player_frame(player_slot, player)
        #print(f"Created player frames in {time.perf_counter() - t:.2f} seconds.")
        
        #self.super_frame.createSuperFrameImage(img_key="bg_clouds", anc="nw", x=0, y=0)
        
          # ./data/marvel_stats.db next to stats_db.py
        ops = DB.upsert_players(players)  # you must modify upsert_players to return ops
        DB.close()

        if config.bUseCloudSync:
            if not config.IS_ADMIN and ops:
                from stats_db_diff_queue import append_diff_jsonl

                append_diff_jsonl(
                    path=config.pending_diffs_path,
                    user_id=config.LOCAL_USERNAME,
                    cloud_etag_base=getattr(config, "cloud_master_etag", "unknown"),
                    ops=ops,
                )
        

        self.root.update_idletasks()

        if not config.mobile_mode:
            try:
                self.hwnd = win32gui.FindWindow(None, self.root.title())
            except Exception:
                self.hwnd = None
    
    # =========================
    # Bridge (refactor of on_f8_pressed)
    # =========================

    def search_by_name(self, toggle_debug):
        MAX_PLAYERS = 6

        BG = "#151426"
        ENTRY_BG = "#25263B"
        FG = "#E6E6F5"
        YELLOW = "#FCD92E"
        RED = "#D94343"
        self.autofill_list = helpers.load_list(path=config.autofill_cache_path)
        # Prevent opening multiple popups
        existing = getattr(self, "_search_popup", None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            existing.focus_force()
            return

        # Store submitted names here
        self.player_names = []

        popup = tk.Toplevel(self.root)
        self._search_popup = popup
        popup.title("Search Players")
        popup.configure(bg=BG)
 
        x, y = self.get_launcher_position()
        
        popup.geometry("380x420")
        popup.resizable(False, False)

        popup.transient(self.root)

        # Center popup on screen
        popup.update_idletasks()
        #x = (popup.winfo_screenwidth() - 380) // 2
        #y = (popup.winfo_screenheight() - 420) // 2
        popup.geometry(f"380x420+{x}+{y + 200}")

        # Modal popup
        popup.grab_set()

        # Main container
        container = tk.Frame(popup, bg=BG)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            container,
            text="SEARCH PLAYERS",
            bg=BG,
            fg=YELLOW,
            font=("Rajdhani", 18, "bold")
        ).pack(pady=(0, 5))

        tk.Label(
            container,
            text="Enter up to 6 player names",
            bg=BG,
            fg="#9999AA",
            font=("Rajdhani", 11)
        ).pack(pady=(0, 15))

        # All player entry rows
        entries_frame = tk.Frame(container, bg=BG)
        entries_frame.pack(fill="x")

        entry_rows = []


        # Prepare cached autocomplete names
        autocomplete_names = sorted(
            {name.strip() for name in self.autofill_list
             if isinstance(name, str) and name.strip()},
            key=str.casefold
        )

        # One shared suggestion dropdown for all entry fields
        autocomplete_entry = None
        autocomplete_matches = []

        suggestion_list = tk.Listbox(
            popup,
            bg="#25263B",
            fg="#E6E6F5",
            selectbackground="#414F78",
            selectforeground="#FFFFFF",
            activestyle="none",
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#41445C",
            font=("Rajdhani", 12),
            exportselection=False,
            cursor="hand2",
            takefocus=0
        )

        def hide_autocomplete():
            nonlocal autocomplete_entry, autocomplete_matches
            suggestion_list.place_forget()
            autocomplete_entry = None
            autocomplete_matches = []

        def show_autocomplete(entry):
            nonlocal autocomplete_entry, autocomplete_matches

            text = entry.get().strip().casefold()

            if not text:
                hide_autocomplete()
                return

            # Prioritize names beginning with the typed text
            starts_with = [
                name for name in autocomplete_names
                if name.casefold().startswith(text)
            ]

            contains = [
                name for name in autocomplete_names
                if text in name.casefold()
                and not name.casefold().startswith(text)
            ]

            matches = (starts_with + contains)[:8]

            if not matches:
                hide_autocomplete()
                return

            autocomplete_entry = entry
            autocomplete_matches = matches

            suggestion_list.delete(0, tk.END)

            for name in matches:
                suggestion_list.insert(tk.END, name)

            suggestion_list.selection_clear(0, tk.END)

            # Position directly below the active entry
            popup.update_idletasks()

            x = entry.winfo_rootx() - popup.winfo_rootx()
            y = (
                entry.winfo_rooty()
                - popup.winfo_rooty()
                + entry.winfo_height()
            )

            width = entry.winfo_width()
            height = min(len(matches), 6) * 25 + 4

            # If insufficient room below, position above
            if y + height > popup.winfo_height():
                y = (
                    entry.winfo_rooty()
                    - popup.winfo_rooty()
                    - height
                )

            suggestion_list.config(height=min(len(matches), 6))

            suggestion_list.place(
                x=x,
                y=y,
                width=width,
                height=height
            )

            suggestion_list.lift()

        def accept_autocomplete(event=None):
            if (
                autocomplete_entry is None
                or not autocomplete_matches
            ):
                return False

            selected = suggestion_list.curselection()

            if not selected:
                return False

            name = autocomplete_matches[selected[0]]

            entry = autocomplete_entry
            entry.delete(0, tk.END)
            entry.insert(0, name)
            entry.icursor(tk.END)

            hide_autocomplete()
            entry.focus_set()
            clear_error()

            return True

        def autocomplete_key(event, entry):
            if event.keysym in ("Up", "Down"):
                if autocomplete_entry is not entry:
                    show_autocomplete(entry)

                if autocomplete_entry is None:
                    return "break"

                selected = suggestion_list.curselection()

                if selected:
                    index = selected[0]
                else:
                    index = -1 if event.keysym == "Down" else 0

                if event.keysym == "Down":
                    index = min(
                        index + 1,
                        suggestion_list.size() - 1
                    )
                else:
                    index = max(index - 1, 0)

                suggestion_list.selection_clear(0, tk.END)
                suggestion_list.selection_set(index)
                suggestion_list.activate(index)
                suggestion_list.see(index)

                return "break"

            if event.keysym in ("Return", "KP_Enter"):
                if accept_autocomplete():
                    return "break"

                submit()
                return "break"

            if event.keysym == "Tab":
                if accept_autocomplete():
                    return "break"
                return None

            if event.keysym == "Escape":
                hide_autocomplete()
                return "break"

            return None

        def autocomplete_changed(event, entry):
            if event.keysym in (
                "Up", "Down", "Return", "KP_Enter",
                "Escape", "Tab"
            ):
                return

            clear_error()
            show_autocomplete(entry)

        def autocomplete_click(event):
            index = suggestion_list.nearest(event.y)

            if 0 <= index < suggestion_list.size():
                suggestion_list.selection_clear(0, tk.END)
                suggestion_list.selection_set(index)
                accept_autocomplete()

            return "break"

        suggestion_list.bind(
            "<ButtonRelease-1>",
            autocomplete_click
        )


        # Bottom controls remain stationary
        bottom_frame = tk.Frame(container, bg=BG)
        bottom_frame.pack(side="bottom", fill="x", pady=(10, 0))

        error_label = tk.Label(
            bottom_frame,
            text="",
            bg=BG,
            fg=RED,
            font=("Rajdhani", 11, "bold")
        )
        error_label.pack(pady=(0, 5))

        def submit():
            hide_autocomplete()
            names = [
                row["entry"].get().strip()
                for row in entry_rows
                if row["entry"].get().strip()
            ]

            if not names:
                error_label.config(text="Enter a name")
                lookup_button.config(
                    bg=RED,
                    activebackground=RED,
                    fg="white"
                )
                return

            # Store results on App instance
            self.player_names = names

            print("Players to look up:", self.player_names)

            popup.destroy()
            toggle_debug()  # Close debug menu if open
            self.run_bans_with_names(self.player_names)

            # Add your lookup logic here if desired
            # self.on_f8_pressed(",".join(self.player_names))

        def clear_error(event=None):
            error_label.config(text="")
            lookup_button.config(
                bg=YELLOW,
                activebackground=YELLOW,
                fg="#151426"
            )

        def refresh_rows():
            """Reorganize all rows after one is removed."""

            for index, row in enumerate(entry_rows):
                row["frame"].pack_forget()
                row["frame"].pack(fill="x", pady=4)

                row["label"].config(text=f"{index + 1}.")

            # Disable Add Player at 6 entries
            if len(entry_rows) >= MAX_PLAYERS:
                add_button.config(
                    state="disabled",
                    bg="#444455",
                    fg="#888899"
                )
            else:
                add_button.config(
                    state="normal",
                    bg="#30334D",
                    fg=FG
                )

        def remove_entry(row):
            hide_autocomplete()
            if row not in entry_rows:
                return

            entry_rows.remove(row)
            row["frame"].destroy()

            refresh_rows()
            clear_error()

        def add_entry():
            hide_autocomplete()
            if len(entry_rows) >= MAX_PLAYERS:
                return

            row_frame = tk.Frame(entries_frame, bg=BG)

            number_label = tk.Label(
                row_frame,
                text=f"{len(entry_rows) + 1}.",
                bg=BG,
                fg=FG,
                width=3,
                font=("Rajdhani", 12, "bold")
            )
            number_label.pack(side="left")

            entry = tk.Entry(
                row_frame,
                bg=ENTRY_BG,
                fg=FG,
                insertbackground="white",
                relief="flat",
                font=("Rajdhani", 13),
                highlightthickness=1,
                highlightbackground="#41445C",
                highlightcolor=YELLOW
            )
            entry.pack(
                side="left",
                fill="x",
                expand=True,
                ipady=5,
                padx=(0, 8)
            )

            remove_button = tk.Button(
                row_frame,
                text="✕",
                width=3,
                bg="#512B35",
                fg="#FF8888",
                activebackground=RED,
                activeforeground="white",
                relief="flat",
                cursor="hand2",
                font=("Arial", 10, "bold")
            )
            remove_button.pack(side="right")

            row = {
                "frame": row_frame,
                "label": number_label,
                "entry": entry,
                "remove": remove_button
            }

            remove_button.config(
                command=lambda r=row: remove_entry(r)
            )

            entry.bind(
                "<KeyRelease>",
                lambda event, e=entry: autocomplete_changed(event, e)
            )

            entry.bind(
                "<KeyPress>",
                lambda event, e=entry: autocomplete_key(event, e)
            )

            entry.bind(
                "<FocusIn>",
                lambda event, e=entry: show_autocomplete(e)
            )

            entry.bind(
                "<FocusOut>",
                lambda event: popup.after(150, hide_autocomplete)
            )

            entry_rows.append(row)

            refresh_rows()
            clear_error()

            entry.focus_set()

        # Add player button
        add_button = tk.Button(
            container,
            text="+ Add Player",
            command=add_entry,
            bg="#30334D",
            fg=FG,
            activebackground="#444766",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Rajdhani", 12, "bold")
        )
        add_button.pack(fill="x", pady=(12, 0))

        # Static lookup button
        lookup_button = tk.Button(
            bottom_frame,
            text="LOOK UP",
            command=submit,
            bg=YELLOW,
            fg=BG,
            activebackground=YELLOW,
            relief="flat",
            cursor="hand2",
            font=("Rajdhani", 15, "bold"),
            height=2
        )
        lookup_button.pack(fill="x")

        # Start with one entry
        add_entry()

    def run_bans_with_names(self, names):
        # This function is called after the user submits names from the popup.
        # You can implement your logic here to handle the names and run bans.
        MATCH_PLAYERS = []
        mid = None
        live_match_data = None
        global bLiveDebug
        initialize_hide_pass(None, None, None,None)
        import tracker_trim
        
        names_for_save = []
        user_data_list = []
        for entered_name in names:
            user_data , bMatch = tracker_trim.getRivalsDataUID(entered_name)
            if user_data is None:
                print(f"Error: No data found for {entered_name}. Skipping.")
                continue
            names_for_save.append(user_data.get("name", None)) if bMatch and user_data.get("name", None) is not None else None
            user_data_list.append(user_data)




        if not user_data_list:
            print("Error: No valid player data found. Aborting.")
            return
        if names_for_save:
            self.autofill_list.extend(x for x in names_for_save if x not in self.autofill_list)
            helpers.save_list(config.autofill_cache_path, self.autofill_list)
        
        from tracker_trim_debug_helper import make_bynames_live_match
        live_match_data = make_bynames_live_match(user_data_list)
        from RDMO import Match
        matches = Match(live_match_data, enemy_team=0)
        PlayerObjects = matches.players
        for p in PlayerObjects:
            proficiency = tracker_trim.getRivalsDataProficiency(p.Uid)
            p.add_proficiency_late(proficiency)

        tracker_trim.getRivalsDataFull(matches)
        #tracker_trim.getTrackerGG(matches)
        MATCH_PLAYERS = []
        names = None
        for p in matches.players:
            if "*" in p.Name:
                #print(f"Skipping {p.Name}: Private Account")
                if p.bRivalsData:
                    if p.bRivalsProficiency or p.bRivalsHeroes or p.bRivalsTopHeroes:
                        pass
                    else:
                        continue
                else:
                    continue
            MATCH_PLAYERS.append(p)

        if len(MATCH_PLAYERS) > 0:
            self.show_match_page(MATCH_PLAYERS)
        else:
            print(">> No valid player data to display.")
            self.show_launcher_page()  # Go back to launcher if no players

        return

    def fetch_live_match(self):
        import tracker_trim
        from RDMO import Match, MatchGG

        live_match_data, mid = tracker_trim.getLive()

        if live_match_data:
            print("Using RivalsData Live Match API... ✅")
            match = Match(live_match_data)

        else:
            print("Using Tracker.gg Live Match API...")
            live_match_data = tracker_trim.getLiveGG()

            if not live_match_data:
                return None, None, None

            match = MatchGG(live_match_data)

        match.check_for_teammates()
        tracker_trim.getRivalsDataFull(match)

        return match, live_match_data, mid

    def refresh_live_match(self):
        if hasattr(self, "match"):
            self.match.refresh_live_match(self.path)

    def refresh_gui(self, match: Match):
        if match is None or match is not self.match:
            return

        if not any(p.bRefreshGUI for p in match.players):
            return

        players = [
            p for p in match.players
            if p.bDrawn or p.bRefreshGUI
        ]

        qty = len(players)

        teams = {
            team_id: f"team{i}"
            for i, (team_id, count) in enumerate(
                ((tid, count) for tid, count in Player.team_counts.items()
                if count > 1),
                start=1
            )
        }

        for idx, player in enumerate(players, start=1):
            x, y = self.coordinates[str(qty)][str(idx)]

            pf: PlayerFrame = self.PlayerFrames.get(player.Id)

            # Existing player — move only
            if pf is not None:
                dx = x - pf.x
                dy = y - pf.y

                if dx or dy:
                    pf.superframe.Canvas.move(pf.tag, dx, dy)

                    pf.x = x
                    pf.y = y

                pf.len = qty

            # New player — render
            elif player.bRefreshGUI:
                pf = PlayerFrame(
                    self.super_frame,
                    player,
                    x, y,
                    qty,
                    teams,
                    self.monitor
                )

                pf.build()
                self.PlayerFrames[player.Id] = pf

                player.bDrawn = True
    def refresh_gui2(self, match: Match):
        if match is not self.match:
            return

        if not any(p.bRefreshGUI for p in match.players):
            return
        players = [
            p for p in match.players
            if p.bDrawn or p.bRefreshGUI
        ]
        p_count = len(players)
        idx = 1
        qty = len(players)
        teams = {
            team_id: f"team{i}"
            for i, (team_id, count) in enumerate(
                ((tid, count) for tid, count in Player.team_counts.items() if count > 1),
                start=1
            )
        }
        for player in players:
            # Default placement preserves the old side-by-side layout, but the
            # values are now true offsets from the SuperFrame's top-left corner.
            # Change either value here later to freely position each PlayerFrame.
            pf: PlayerFrame = None
            x, y = self.coordinates.get(str(p_count), {}).get(str(idx), (0, 44))
            idx += 1
            if not player.bRefreshGUI:
                pf = self.PlayerFrames.get(player.Id)
                if pf:
                    if x == pf.x and y == pf.y:
                        continue
                    else:
                        
                        pf.superframe.Canvas.move(pf.tag, x - pf.x, y - pf.y)
                        pf.x = x
                        pf.y = y
                continue
            else:
            
                pf = PlayerFrame(self.super_frame, player, x, y,qty,teams,self.monitor ).build()
                self.PlayerFrames[player.Id] = pf


    def on_f8_pressed(self, tvar_value):
        MATCH_PLAYERS = []
        self.path = None
        mid = None
        live_match_data = None
        global bLiveDebug
        bLiveDebug = config.debug_mode
        print(f"Bans Initiated 🔮")
        search_by_name = True if tvar_value and tvar_value != 'Name(s): "EyeingFlux, BicZilla"' else False
        initialize_hide_pass(None, None, None,None)
        
        
        self.match: Match = None
        if bUseRivalsDataNames:
            if bLiveDebug:

                print("\n⚠️ Debug Mode Started:")
                from tkinter import filedialog
                p = filedialog.askopenfilename(title="Select a Live Match JSON file", initialdir=config.FullDebug_dir, filetypes=[("JSON files", "*.json")])
                self.path = p
                try:
                    li = helpers.load_json(path=p)
                except Exception as e:
                    print(f"Error loading JSON file: {e}")
                    return
                
                import tracker_trim
                import random
                if not li:
                    print("Error: The selected JSON file is empty or invalid.")
                    return
                # bGGLive = is_live_match_GG(li)
                # if bGGLive:
                #     from RDMO import MatchGG as Match
                #     team = random.randint(0, 1)
                
                
                team = random.randint(1, 2)

                print(f"Selected team: {team}")
                self.match = Match(li, enemy_team=team)
                self.match.on_refresh = lambda m: self.root.after(
                    0, self.refresh_gui, m
                )
                self.match.check_for_teammates()
                tracker_trim.getRivalsDataFull(self.match)
                #tracker_trim.getTrackerGG(MatchObject, bLiveDebug, bFetchGGDebug=True)
                MATCH_PLAYERS = []
                names = None
                for p in self.match.players:
                    if "***" in p.Name:
                        #print(f"Skipping {p.Name}: Private Account")
                        if p.bRivalsData:
                            if p.bRivalsProficiency or p.bRivalsHeroes or p.bRivalsTopHeroes:
                                pass
                            else:
                                continue
                        else:
                            continue
                    p.bDrawn = True
                    MATCH_PLAYERS.append(p)
                #from tracker_trim import open_multiple_tracker_profiles
                #open_multiple_tracker_profiles(MatchObject)
                
            


            else:
                
                import tracker_trim
                if not True:
                    self.match = tracker_trim.main()
                    tracker_data = None
                    names = None
                else:
                    print("\n📶 Fetching names via Live Match API for:\n")
                    while True:
                        import random
                        mid = random.randint(10000000001, 199999999999)
                        path = os.path.join(config.FullDebug_dir, f"_liveMatch_{mid}.json")
                        self.path = path
                        if os.path.exists(path):
                            continue
                        break

                    #self.path =r"C:\Users\Diddy\Desktop\MarvelBans\debug\_FullDebug\_liveMatch_118452986780.json"

                    t = type(config.USER_UID).__name__
                    sym = "✅" if t == 'int' else "❌"
                    print(f"🦸 {config.USER_NAME} ({type(config.USER_NAME).__name__})")
                    print(f"🆔 {config.USER_UID} ({type(config.USER_UID).__name__} {sym})")

                    #live_match_data = helpers.load_json(path=r"C:\Users\Diddy\Desktop\MarvelBans\debug\_FullDebug\_liveMatch_118452986780.json")

                    live_match_data, mid = tracker_trim.getLive()
                    if not live_match_data:
                        print("❌ Failed to fetch live match data from RivalsData. Try again")
                        self.show_launcher_page()

                    self.match: Match = None
                    self.match = Match(live_match_data, path=self.path)
                    self.match.on_refresh = lambda m: self.root.after(
                        0, self.refresh_gui, m
                    )
                    self.match.check_for_teammates()
                    tracker_trim.getRivalsDataFull(self.match)
                    #tracker_trim.getTrackerGG(match)
                    MATCH_PLAYERS = []
                    names = None
                    for p in self.match.players:
                        if "***" in p.Name:
                            #print(f"Skipping {p.Name}: Private Account")
                            if p.bRivalsData:
                                if p.bRivalsProficiency or p.bRivalsHeroes or p.bRivalsTopHeroes:
                                    pass
                                else:
                                    continue
                            else:
                                continue
                        p.bDrawn = True
                        MATCH_PLAYERS.append(p)
                    
                    #print(names)
                    #if not names:
                        #print("No valid player data to display.")
                        #self.show_launcher_page()
                        #return False
                    #tracker_trim.getTrackerGG(MatchObject)
                    #MATCH_PLAYERS = []
                    #for p in MatchObject.players:
                        #if "*" in p.Name:
                            #print(f"Skipping {p.Name}: Private Account")
                            #continue
                        ##MATCH_PLAYERS.append(p)
                    
        else:
            print(">> Capturing names via OCR...")
            names = []
            #names = ['Razzerz', 'bk123456', 'Sour-']

        #print("\n🎯 Captured Player Names:")
        #for name in names:
            #print(f"- {name}")
        import random
        players = []
        if len(MATCH_PLAYERS) > 0:
            self.show_match_page(MATCH_PLAYERS)
            if live_match_data:
                #mid = mid.split(":")[0]  # Remove any extra info after the match ID
                
                helpers.save_json(path=self.path, data=live_match_data)
                mid = None
                live_match_data = None

        else:
            print(">> No valid player data to display.")
            self.show_launcher_page()  # Go back to launcher if no players
        return
        

    def toggle_clickthrough_0(self):
            # keep your existing behavior here; just use self.* where needed
        global is_clickthrough
        if is_clickthrough:
            self.make_interactive()
            if self.indicator_label:
                self.indicator_label.config(text="")
                self.lock_btn.config(
                    text="Lock(F6)", fg="white"
                )
                self.root.update_idletasks()
                #self.root.overrideredirect(True)
                
        else:
            self.make_clickthrough()
            if self.indicator_label:
                self.indicator_label.config(text="🔒", fg="red")
                self.lock_btn.config(
                    text="Unlock(F6)", fg="#ffa0a0"

                )
                self.root.update_idletasks()
                #self.root.overrideredirect(False)
                
        is_clickthrough = not is_clickthrough

    def toggle_lock(self,lock_button):
        current = lock_button.cget("text")

        print(current)
        lock_button.config(text="Unlock(F6)" if current == "Lock(F6)" else "Lock(F6)")
        self.toggle_clickthrough()
            
    def make_clickthrough(self):
        global hwnd
        self.root.attributes("-topmost", False)

        self.root.lower()

        if not config.mobile_mode:
            style = win32gui.GetWindowLong(self.hwnd, win32con.GWL_EXSTYLE)
            style |= win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT
            win32gui.SetWindowLong(self.hwnd, win32con.GWL_EXSTYLE, style)
        #print("LOCKED")

    def make_interactive(self):
        global hwnd
        self.root.attributes("-topmost", True)
        if not config.mobile_mode:
            style = win32gui.GetWindowLong(self.hwnd, win32con.GWL_EXSTYLE)
            style &= ~win32con.WS_EX_TRANSPARENT
            win32gui.SetWindowLong(self.hwnd, win32con.GWL_EXSTYLE, style)
        #print("UNLOCKED")

    def widget_exists(self,widget):
        try:
            return bool(widget.winfo_exists())
        except:
            return False

    def run(self):
        self.root.mainloop()

def is_live_match_GG(data):
    data_dict = data.get("data", {}).get("attributes", None)
    return False if data_dict is None else True
    

# ENTRY POINT:
def start_app():
    global icon_idx
    icon_idx =0
    app = App(BASE_DPI_SCALE)
    app.run()
        