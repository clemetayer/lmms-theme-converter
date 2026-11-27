# lmms-theme-converter

Theme converter for lmms

# Dependencies

## Mandatory (conversion of style.css)

- Python3 (with pip)

## Optional (conversion of icons)

- [palettum](https://github.com/arrowpc/palettum) (the cli version)

# Setup

## Python

Execute the commands below :

- `python3 -m venv .venv` creates the python venv (do this only once)
- `source .venv/bin/activate` activates it (do this each time you want to execute this program)
- `pip install -r requirements.txt` installs the dependencies (do this only once)

## Palettum

Grab the CLI executable and place it somewhere on your pc (the script will ask you the path to it anyway) and make it executable.

# Usage

This scripts has 3 manual steps :

1. creation of a `colors.json` map file from the LMMS `style.css` in the specified theme folder. You should complete it to the desired colors before proceeding to step 2.
2. copies the specified source theme to the specified destination, then replaces the colors in `style.css` with the mapping in `colors.json`
3. (optional) converts every image in the specified folder using palettum to fit the theme in `lmms-palette.json`.

## Step 1 - creation of the color map

Run `python3 converter.py`, input `1`, then follow the prompt. This will create a `colors.json` file in this folder containing the colors of the specified LMMS theme that needs to be converted. Change the right part of each color to the desired theme before proceeding to step 2.

_Note : By default, this script groups close colors. You can disable this feature in the script by setting `GROUP_CLOSE_COLORS` to `False`, or adjust the `COLOR_DISTANCE_TRESHOLD`._

## Step 2 - conversion of the `style.css`

Once step 1 and `colors.json` are completed, you can run `python3 converter.py`, then input `2` and follow the prompt. This will copy the specified theme to the destination and replace the colors in `style.css` in the destination by the colors specified in `colors.json`.

## Step 3 (optional) - conversion of images

Additionally, to make the theme even more fitting, you can use palettum to convert every image in the specified folder to fit the desired theme. To do this, you need to :

1. Grab a theme as a json file and put it here with the name `lmms-theme.json` (you can easily create or pick an existing one in the [palettum website](https://palettum.com/))
2. Run `python3 converter.py`, input `3` then follow the prompt. This will convert every image in the specified folder
