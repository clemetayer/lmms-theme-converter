import json
import math
import os
import re
import shutil

from colour import Color

STYLES_CSS = "style.css"
IMAGE_EXTENSION = (".jpg", ".jpeg", ".png")
COLORS_JSON = "colors.json"

PALLETTUM_LMMS_THEME = "lmms-palette"

COLOR_DISTANCE_TRESHOLD = 0.15  # max is sqrt(3), so ~ 1.73
GROUP_CLOSE_COLORS = True

HEX_COLOR_PATTERN = r"#[A-Fa-f0-9]{6}"
RGBA_COLOR_PATTERN = r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\.\d+)?\s*\)"
RGB_COLOR_PATTERN = r"rgb\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)"


palettum_executable_path = ""
source_theme_folder = ""
destination_theme_folder = ""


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

def palettum_to_colors():
    palette = {}
    colors = []
    with open(f"{PALLETTUM_LMMS_THEME}.json", "r") as file:
        palette = json.load(file)
    for color in palette["colors"]:
        colors.append(
            Color(
                rgb=(
                    color['r']/255.0,
                    color['g']/255.0,
                    color['b']/255.0
                )
            )
        )
    return colors

def get_color_distance(color1: Color, color2 : Color) -> float:
    return math.sqrt(
        (color1.red - color2.red) ** 2
        + (color1.green - color2.green) ** 2
        + (color1.blue - color2.blue) ** 2
    )


def are_colors_close(color1: Color, color2: Color) -> bool:
    return get_color_distance(color1, color2) <= COLOR_DISTANCE_TRESHOLD


def remove_duplicates(arr):
    return list(dict.fromkeys(arr))


def filter_close_colors(colors):
    filtered = []
    for color in colors:
        has_close_colors = False
        for filtered_color in filtered:
            has_close_colors = has_close_colors or are_colors_close(
                Color(color), Color(filtered_color)
            )
        if not has_close_colors:
            filtered.append(color)
    return filtered

def find_closest_color_in_palette(color: Color, palette) -> Color:
    closest_distance = 999
    closest_color = palette[0]
    for palette_color in palette:
        distance = get_color_distance(color, palette_color)
        if distance < closest_distance:
            closest_distance = distance
            closest_color = palette_color
    return closest_color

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
    total_colors = remove_duplicates(
        [f"{color.hex_l.upper()}" for color in total_colors]
    )
    if GROUP_CLOSE_COLORS:
        total_colors = filter_close_colors(total_colors)
    return total_colors


def find_closest_color_in_map(colormap, color: Color) -> str:
    if not GROUP_CLOSE_COLORS:
        return colormap[color.hex_l.upper()]
    for ori_color in colormap:
        if are_colors_close(Color(ori_color), color):
            return colormap[ori_color]


def replace_style():
    print("replacing style.css")
    colormap = {}
    with open(COLORS_JSON, "r") as file:
        colormap = json.load(file)
    textfile = open(f"{destination_theme_folder}/{STYLES_CSS}", "r")
    filetext = textfile.read()
    textfile.close()
    hex_matches = remove_duplicates(re.findall(HEX_COLOR_PATTERN, filetext))
    rgba_matches = remove_duplicates(re.findall(RGBA_COLOR_PATTERN, filetext))
    rgb_matches = remove_duplicates(re.findall(RGB_COLOR_PATTERN, filetext))
    for hex_match in hex_matches:
        filetext = filetext.replace(
            hex_match, find_closest_color_in_map(colormap, hex_to_color(hex_match))
        )
    for rgba_match in rgba_matches:
        filetext = filetext.replace(
            rgba_match, find_closest_color_in_map(colormap, rgba_to_color(rgba_match))
        )
    for rgb_match in rgb_matches:
        filetext = filetext.replace(
            rgb_match, find_closest_color_in_map(colormap, rgb_to_color(rgb_match))
        )
    with open(f"{destination_theme_folder}/{STYLES_CSS}", "w") as w_textfile:
        w_textfile.write(filetext)


def copy_theme():
    shutil.copytree(source_theme_folder, destination_theme_folder, dirs_exist_ok=True)


def save_palettum_palette():
    try:
        os.system(f"{palettum_executable_path} delete {PALLETTUM_LMMS_THEME}")
    except Exception:
        print("palette currently unknown. Creating...")
    os.system(f"{palettum_executable_path} save ./{PALLETTUM_LMMS_THEME}.json")


def convert_images():
    for path, dirc, files in os.walk(destination_theme_folder):
        for name in files:
            if name.endswith(IMAGE_EXTENSION):
                os.system(
                    f"{palettum_executable_path} palettify {path}/{name} --palette {PALLETTUM_LMMS_THEME} --output {path}/{name}"
                )


def step_1_style_colors_listing():
    global source_theme_folder
    source_theme_folder = input("Enter the source theme folder : ")
    palette = palettum_to_colors()
    style_colors = get_style_css_colors()
    style_colors.sort()
    style_colors_dict = {}
    for color in style_colors:
        style_colors_dict[color] = find_closest_color_in_palette(Color(color), palette).hex_l.upper()
    with open("colors.json", "w") as file:
        json.dump(style_colors_dict, file, indent=2)
    print("colors.json file created. Complete it then proceed to step 2.")


def step_2_replace_style():
    global source_theme_folder
    global destination_theme_folder
    source_theme_folder = input("Enter the source theme folder : ")
    destination_theme_folder = input("Enter the destination theme folder : ")
    copy_theme()
    replace_style()
    print(f"theme converted created at {destination_theme_folder}")


def step_3_replace_images():
    global destination_theme_folder
    global palettum_executable_path
    destination_theme_folder = input("Enter the destination theme folder : ")
    palettum_executable_path = input("Enter the palettum executable : ")
    save_palettum_palette()
    convert_images()
    print(f"images converted to palette at {destination_theme_folder}")


def main():
    print("What do you want to do ?")
    while True:
        choice = input(
            "1. List all colors from a style.css theme (first step)\n2. Convert style.css in a new theme folder using the colors.json map (second step)\n3. Convert all images in a theme folder using palettum (third step, optional)\n[enter 1, 2 or 3]\n"
        )
        if choice == "1":
            step_1_style_colors_listing()
            break
        elif choice == "2":
            step_2_replace_style()
            break
        elif choice == "3":
            step_3_replace_images()
            break
        else:
            print("Incorrect input, please enter 1, 2 or 3")


if __name__ == "__main__":
    main()
