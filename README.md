# lmms-theme-converter

Theme converter for lmms

## Dependencies

- Python3 (with pip)
- [Palettum](https://github.com/arrowpc/palettum) (the cli version)

## Setup

### Python

Execute the commands below :

- `python3 -m venv .venv` creates the python venv (do this only once)
- `source .venv/bin/activate` activates it (do this each time you want to execute this program)
- `pip install -r requirements.txt` installs the dependencies (do this only once)

### Palettum

Grab the [palettum CLI](https://github.com/arrowpc/palettum/releases) executable and place it somewhere on your pc.

## Usage

1. Grab a palettum palette as a json file (you can make your own or download an existing one in the [palettum website](https://palettum.com/)). Put it in this folder and rename it `lmms-palette.json`.
2. Run `source .venv/bin/activate` if you haven't already.
3. Run `python3 converter.py` and follow the prompt.
4. Your new theme is created at the specified destination folder. You can now use it in LMMS and adjust it if needed.

## Notes

- This script is fairly simple (and stupid), it just converts every color to its closest equivalent in the specified color palette. Make sure to have enough samples of color in the palette.
- You might want to edit back manually the `rgba` values in the `style.css`, since the transparency value is lost after executing this script.
- This script groups close colors to avoid redundancy. You can adjust it in the script (`COLOR_DISTANCE_TRESHOLD` and `GROUP_CLOSE_COLORS`).

## How it works

Basically it consists of 3 steps :

1. Finding each color of the source `style.css` and creating a mapping to the corresponding color of the specified palette.
2. Copying the specified source to the destination, then replacing every color of the `style.css` in the destination with the mapping created at step 1.
3. Replacing every image in the destination folder using palettum.
