import random
from config import COLORED, UNCOLORED
from dungeon_generator import generate_dungeon, save_dungeon_json
from drawing import load_wall_images, load_floor_image, load_path_image, load_door_images,load_room_object_images,draw_preview

def load_assets(uncolored=False):
    load_wall_images(uncolored)
    load_floor_image(uncolored)
    load_path_image(uncolored)
    load_door_images(uncolored)
    load_room_object_images(uncolored)


def main():
    dungeon = generate_dungeon()

    if dungeon is None:
        print("Could not generate a valid dungeon.")
        return

    print("Dungeon generated successfully!")
    print("Seed:", dungeon.seed)
    print("Rooms:", len(dungeon.rooms))
    print("Corridor squares:", len(dungeon.corridors))

    save_dungeon_json(dungeon)

    load_assets()
    random_state = random.getstate()
    draw_preview(dungeon, COLORED, uncolored=False)

    random.setstate(random_state)
    load_assets(uncolored=True)
    draw_preview(dungeon, UNCOLORED, uncolored=True)


if __name__ == "__main__":
    main()