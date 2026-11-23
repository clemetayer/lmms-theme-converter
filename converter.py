from colour import Color
from PIL import Image
import re
import os

THEME_FOLDER_PATH="/home/clemetayer/Documents/lmms/themes/FlatNord"
STYLES_CSS="style.css"
IMAGE_EXTENSION = ('.jpg', '.jpeg', '.png')

HEX_COLOR_PATTERN = r'#[A-Fa-f0-9]{6}'
RGBA_COLOR_PATTERN = r'rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\.\d+)?\s*\)'
RGB_COLOR_PATTERN = r'rgb\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)'

def hex_to_color(hex_code: str) -> Color:
    return Color(hex_code)

def rgb_to_color(rgb_value : str) -> Color:
    rgb_values = rgb_value.replace(" ", "").replace("rgb(","").replace(")","").replace("'","").split(",")
    return Color(rgb=(float(rgb_values[0])/255, float(rgb_values[1])/255, float(rgb_values[2])/255))

def rgba_to_color(rgba_value : str) -> Color:
    rgba_values = rgba_value.replace(" ", "").replace("rgba(","").replace(")","").replace("'","").split(",")
    return Color(rgb=(float(rgba_values[0])/255, float(rgba_values[1])/255, float(rgba_values[2])/255))

def remove_duplicates(arr):
    return list(dict.fromkeys(arr))

def get_styles_css_colors():
    textfile = open("%s/%s" % (THEME_FOLDER_PATH,STYLES_CSS), 'r')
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
    total_colors_str = remove_duplicates(list(map(lambda color : "%s" % color, total_colors)))

def get_images_colors():
    colors = []
    for path, dirc, files in os.walk(THEME_FOLDER_PATH):
        for name in files:
            if name.endswith(IMAGE_EXTENSION):
                img = Image.open("%s/%s" % (path, name))
                colors = img.convert('RGB').getcolors()
                print(colors)
    return colors

def main():
    style_color = get_styles_css_colors()
    get_images_colors()

if __name__ == "__main__":
    main()
