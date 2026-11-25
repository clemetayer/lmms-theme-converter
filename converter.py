import json
import os
import re
import shutil

from colour import Color
from PIL import Image

STYLES_CSS = "style.css"
IMAGE_EXTENSION = (".jpg", ".jpeg", ".png")
COLORS_JSON = "colors.json"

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


def get_images_colors():
    colors = []
    for path, dirc, files in os.walk(source_theme_folder):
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


def replace_images():
    colormap = {}
    with open(COLORS_JSON, "r") as file:
        colormap = json.load(file)["image_colors"]
    for path, dirc, files in os.walk(source_theme_folder):
        for name in files:
            if name.endswith(IMAGE_EXTENSION):
                print(f"replacing {name}")
                img = Image.open(f"{path}/{name}")
                data = img.get_flattened_data()
                new_img = []
                for pixel in data:
                    if pixel is tuple and pixel.len() == 4:
                        pixel_color = Color(
                            rgb=(pixel[0] / 255.0, pixel[1] / 255.0, pixel[2] / 255.0)
                        ).hex_l.upper()
                        if pixel_color in colormap:
                            new_img.append(
                                tuple(
                                    int(255 * channel)
                                    for channel in Color(colormap[pixel_color]).rgb
                                )
                            )
                        else:
                            new_img.append(
                                tuple(
                                    int(255 * channel)
                                    for channel in Color(pixel_color).rgb
                                )
                            )
                img.putdata(new_img)
                img.save(f"{path}/{name}")


def copy_theme():
    shutil.copytree(source_theme_folder, destination_theme_folder, dirs_exist_ok=True)


def main():
    print("What do you want to do ?")
    global source_theme_folder
    global destination_theme_folder
    while True:
        choice = input(
            "1. List all colors from a theme (first step)\n2. Create a new theme folder using the colors.json map (second step)\n[enter 1 or 2]\n"
        )
        if choice == "1":
            source_theme_folder = input("Enter the source theme folder : ")
            style_colors = get_style_css_colors()
            style_colors.sort()
            image_colors = get_images_colors()
            image_colors.sort()
            style_colors_dict = {}
            for color in style_colors:
                style_colors_dict[color] = color
            image_colors_dict = {}
            for color in image_colors:
                image_colors_dict[color] = color
            data = {
                "style_colors": style_colors_dict,
                "image_colors": image_colors_dict,
            }
            with open("colors.json", "w") as file:
                json.dump(data, file, indent=2)
            print("colors.json file created. Complete it then proceed to step 2.")
            break
        elif choice == "2":
            # source_theme_folder = input("Enter the source theme folder : ")
            # destination_theme_folder = input("Enter the destination theme folder : ")
            copy_theme()
            replace_style()
            replace_images()
            print(f"theme converted created at {destination_theme_folder}")
            break
        else:
            print("Incorrect input, please enter 1 or 2")


if __name__ == "__main__":
    main()
