# D&D Dungeon Generator

An automatic dungeon map generator for Dungeons & Dragons and other tabletop RPGs that use a 1inch grid system.

## About the Project

This project generates dungeon maps automatically, each generation creates a new dungeon layout containing rooms, corridors, doors and entrances.

The generated maps are exported in both PNG and PDF formats and are designed to be printed on two A3 pages, which can be placed side by side to create the complete dungeon map.

The artwork used for walls, floors, doors and corridors is currently placeholder artwork and will be improved and replaced as development continues. An uncolored version of the maps is also planned for a future update, once the artwork has been updated.

## Features

- Automatic dungeon generation.
- Randomized room and corridor generation, with configurable dimensions and quantities.
- Exports generated maps in multiple formats:
  - PNG images.
  - A3 PDF files.
  - Combined preview image.
  - JSON file containing dungeon geometry.

## How to Use

1. Download or clone this repository.
2. Install Python.
3. Install the required dependencies.
4. Run `main.py`.
5. The generator will automatically create a dungeon.
6. Find the generated files in the `output/` folder.

### Generated Files

The generator automatically creates:

- Colored dungeon maps.
- PNG previews.
- A combined preview of both A3 pages.
- PDF files for printing.
- A JSON file containing the dungeon geometry.

## Customization

Dungeon generation settings can be customized by editing `config.py`.

## Development Status

The current artwork is temporary and will be replaced with improved custom artwork over time. Additional map variations and new room objects will be added in future updates

