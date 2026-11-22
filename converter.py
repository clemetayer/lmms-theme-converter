from colour import Color
import re

THEME_FOLDER_PATH="/home/clemetayer/Documents/lmms/themes/FlatNord"
STYLES_CSS="style.css"

HEX_COLOR_PATTERN = r'#[A-Fa-f0-9]{6}'
RGBA_COLOR_PATTERN = r'rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\.\d+)?\s*\)'
RGB_COLOR_PATTERN = r'rgb\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\)'

def get_styles_css_colors():
    textfile = open("%s/%s" % (THEME_FOLDER_PATH,STYLES_CSS), 'r')
    filetext = textfile.read()
    textfile.close()
    hex_matches = re.findall(HEX_COLOR_PATTERN, filetext)
    rgba_matches = re.findall(RGBA_COLOR_PATTERN, filetext)
    rgb_matches = re.findall(RGB_COLOR_PATTERN, filetext)
    print(list(dict.fromkeys(hex_matches)))
    print(list(dict.fromkeys(rgba_matches)))
    print(list(dict.fromkeys(rgb_matches)))


def main():
    get_styles_css_colors()

if __name__ == "__main__":
    main()
