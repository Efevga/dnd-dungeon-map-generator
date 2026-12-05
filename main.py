from dungeon_generator import generate_dungeon, save_dungeon_json
from drawing import (load_wall_images, load_floor_image, load_path_image, load_door_images,load_room_object_images,draw_preview)

def main():
    dungeon = generate_dungeon()

    if dungeon is None:
        print("Could not generate a valid dungeon.")
        return

    print("Dungeon generated successfully!")
    print("Seed:", dungeon.seed)
    print("Rooms:", len(dungeon.rooms))
    print("Corridor squares:", len(dungeon.corridors))

    load_wall_images()
    load_floor_image()
    load_path_image()
    load_door_images()
    load_room_object_images()

    save_dungeon_json(dungeon)
    draw_preview(dungeon)


if __name__ == "__main__":
    main()