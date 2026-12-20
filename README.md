# D&D Dungeon Generator

An automatic dungeon map generator for Dungeons & Dragons and other tabletop RPGs that use a 1inch grid system.

## About the Project

This project generates dungeon maps automatically, each generation creates a new dungeon layout.

The generated maps are exported in both PNG and PDF formats and are designed to be printed on two A3 pages, which can be placed side by side to create the complete dungeon map.

Each generated dungeon is available in both colored and black and white versions, making printing easier.

## How to Use

1. Download or clone this repository.
2. Install Python.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run `main.py`.
5. The generator will automatically create a dungeon.
6. Find the generated files in the `output/` folder.
Note: Since dungeon layouts are randomly generated, you can rerun `main.py` to generate a different map.

### Generated Files

The generator automatically creates:

- Colored and black & white dungeon maps.
- PNG previews.
- A combined preview of both A3 pages.
- PDF files for printing.
- A JSON file containing the dungeon geometry.

## Customization

Dungeon generation settings can be customized by editing `config.py`.

## Development Status

Randomly placed objects inside dungeon rooms will be added in future updates.