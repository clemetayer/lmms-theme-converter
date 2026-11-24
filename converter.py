import os
import re
import json

from colour import Color
from PIL import Image

THEME_FOLDER_PATH = "/home/clemetayer/Documents/lmms/themes/FlatNord"
STYLES_CSS = "style.css"
IMAGE_EXTENSION = (".jpg", ".jpeg", ".png")

HEX_COLOR_PATTERN = r"#[A-Fa-f0-9]{6}"
RGBA_COLOR_PATTERN = r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\.\d+)?\s*\)"
RGB_COLOR_PATTERN = r"rgb\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)"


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


def get_styles_css_colors():
    textfile = open(f"{THEME_FOLDER_PATH}/{STYLES_CSS}", "r")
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


def get_images_colors():
    colors = []
    for path, dirc, files in os.walk(THEME_FOLDER_PATH):
        for name in files:
            if name.endswith(IMAGE_EXTENSION):
                img = Image.open(f"{path}/{name}")
                colors_data = img.convert("RGB").getcolors()
                if colors_data == None:
                    print(f"Cannot read colors in file {name}")
                else:
                    for color_data in img.convert("RGB").getcolors():
                        rgb_values = color_data[1]
                        colors.append(
                            Color(
                                rgb=(
                                    float(rgb_values[0]) / 255,
                                    float(rgb_values[1]) / 255,
                                    float(rgb_values[2]) / 255,
                                )
                            ).hex_l.upper()
                        )
    return remove_duplicates(colors)


def main():
    style_colors = get_styles_css_colors().sort()
    print(f"style colors = {style_colors}")
    image_colors = get_images_colors().sort()
    print(f"image colors = {image_colors}")
    style_colors_dict = {}
    for color in style_colors:
        style_colors_dict[color] = color
    image_colors_dict = {}
    for color in image_colors:
        image_colors_dict[color] = color
    data = {"style_colors": style_colors_dict, "image_colors": image_colors_dict}
    with open("colors.json", "w") as file:
        json.dump(data, file, indent=2)


if __name__ == "__main__":
    main()
