import json
import os
import re
import shutil

from colour import Color

STYLES_CSS = "style.css"
IMAGE_EXTENSION = (".jpg", ".jpeg", ".png")
COLORS_JSON = "colors.json"
PALETTUM_EXECUTABLE_PATH = "/home/clemetayer/Apps/palettum/palettum"
PALLETTUM_LMMS_THEME = "lmms-palette"

HEX_COLOR_PATTERN = r"#[A-Fa-f0-9]{6}"
RGBA_COLOR_PATTERN = r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\.\d+)?\s*\)"
RGB_COLOR_PATTERN = r"rgb\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)"

source_theme_folder = "/home/clemetayer/Documents/lmms/themes/FlatNord"
destination_theme_folder = "/home/clemetayer/Documents/lmms/themes/FlatNord2"


def hex_to_color(hex_code: str) -> Color:
    return Color(hex_code)


def rgb_to_color(rgb_value: str) -> Color:
    rgb_values = (
        rgb_value.replace(" ", "")
        .replace("rgb(", "")
        .replace(")", "")
        .replace("'", "")
        .split(",")
    )
    return Color(
        rgb=(
            float(rgb_values[0]) / 255,
            float(rgb_values[1]) / 255,
            float(rgb_values[2]) / 255,
        )
    )


def rgba_to_color(rgba_value: str) -> Color:
    rgba_values = (
        rgba_value.replace(" ", "")
        .replace("rgba(", "")
        .replace(")", "")
        .replace("'", "")
        .split(",")
    )
    return Color(
        rgb=(
            float(rgba_values[0]) / 255,
            float(rgba_values[1]) / 255,
            float(rgba_values[2]) / 255,
        )
    )


def remove_duplicates(arr):
    return list(dict.fromkeys(arr))


def get_style_css_colors():
    textfile = open(f"{source_theme_folder}/{STYLES_CSS}", "r")
    filetext = textfile.read()
    textfile.close()
    hex_matches = remove_duplicates(re.findall(HEX_COLOR_PATTERN, filetext))
    rgba_matches = remove_duplicates(re.findall(RGBA_COLOR_PATTERN, filetext))
    rgb_matches = remove_duplicates(re.findall(RGB_COLOR_PATTERN, filetext))
    hex_converted = list(map(hex_to_color, hex_matches))
    rgba_converted = list(map(rgba_to_color, rgba_matches))
    rgb_converted = list(map(rgb_to_color, rgb_matches))
    total_colors = hex_converted
    total_colors.extend(rgba_converted)
    total_colors.extend(rgb_converted)
    return remove_duplicates([f"{color.hex_l.upper()}" for color in total_colors])


def replace_style():
    print(f"replacing style.css")
    colormap = {}
    with open(COLORS_JSON, "r") as file:
        colormap = json.load(file)["style_colors"]
    textfile = open(f"{destination_theme_folder}/{STYLES_CSS}", "r")
    filetext = textfile.read()
    textfile.close()
    hex_matches = remove_duplicates(re.findall(HEX_COLOR_PATTERN, filetext))
    rgba_matches = remove_duplicates(re.findall(RGBA_COLOR_PATTERN, filetext))
    rgb_matches = remove_duplicates(re.findall(RGB_COLOR_PATTERN, filetext))
    for hex_match in hex_matches:
        replacing_color = colormap[hex_match.upper()]
        filetext = filetext.replace(hex_match, replacing_color)
    for rgba_match in rgba_matches:
        replacing_color = colormap[rgba_to_color(rgba_match).hex_l.upper()]
        filetext = filetext.replace(rgba_match, replacing_color)
    for rgb_match in rgb_matches:
        replacing_color = colormap[rgb_to_color(rgb_match).hex_l.upper()]
        filetext = filetext.replace(rgb_match, replacing_color)
    with open(f"{destination_theme_folder}/{STYLES_CSS}", "w") as w_textfile:
        w_textfile.write(filetext)


def copy_theme():
    shutil.copytree(source_theme_folder, destination_theme_folder, dirs_exist_ok=True)


def save_palettum_palette():
    try:
        os.system(f"{PALETTUM_EXECUTABLE_PATH} delete {PALLETTUM_LMMS_THEME}")
    except Exception:
        print("palette currently unknown. Creating...")
        pass
    os.system(f"{PALETTUM_EXECUTABLE_PATH} save ./{PALLETTUM_LMMS_THEME}.json")


def convert_images():
    for path, dirc, files in os.walk(destination_theme_folder):
        for name in files:
            if name.endswith(IMAGE_EXTENSION):
                os.system(
                    f"{PALETTUM_EXECUTABLE_PATH} palettify {path}/{name} --palette {PALLETTUM_LMMS_THEME} --output {path}/{name}"
                )


def main():
    print("What do you want to do ?")
    global source_theme_folder
    global destination_theme_folder
    while True:
        choice = input(
            "1. List all colors from a style.css theme (first step)\n2. Convert style.css in a new theme folder using the colors.json map (second step)\n3. Convert all images in a theme folder using palettum (third step)\n[enter 1, 2 or 3]\n"
        )
        if choice == "1":
            source_theme_folder = input("Enter the source theme folder : ")
            style_colors = get_style_css_colors()
            style_colors.sort()
            style_colors_dict = {}
            for color in style_colors:
                style_colors_dict[color] = color
            with open("colors.json", "w") as file:
                json.dump(style_colors_dict, file, indent=2)
            print("colors.json file created. Complete it then proceed to step 2.")
            break
        elif choice == "2":
            # source_theme_folder = input("Enter the source theme folder : ")
            # destination_theme_folder = input("Enter the destination theme folder : ")
            copy_theme()
            replace_style()
            print(f"theme converted created at {destination_theme_folder}")
            break
        elif choice == "3":
            # destination_theme_folder = input("Enter the destination theme folder : ")
            save_palettum_palette()
            convert_images()
            print(f"images converted to palette at {destination_theme_folder}")
            break
        else:
            print("Incorrect input, please enter 1, 2 or 3")


if __name__ == "__main__":
    main()
