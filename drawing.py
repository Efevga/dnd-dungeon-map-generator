import random
from PIL import Image, ImageDraw
from config import *
from models import opening_cells
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

def get_asset_path(folder, filename, uncolored=False):
    if uncolored:
        path = Path(filename)
        filename = f"{path.stem}{UNCOLORED_SUFFIX}{path.suffix}"

    return folder/filename

def load_wall_images(uncolored=False):
    RESIZED_IMAGE_CACHE.clear()
    wall_files = {
        "horizontal": "horizontal.png",
        "vertical": "vertical.png",
        "corner_tl": "corner_tl.png",
        "corner_tr": "corner_tr.png",
        "corner_bl": "corner_bl.png",
        "corner_br": "corner_br.png",
        "t_up": "t_up.png",
        "t_down": "t_down.png",
        "t_left": "t_left.png",
        "t_right": "t_right.png",
        "cross": "cross.png",
        "end_left": "end_left.png",
        "end_right": "end_right.png",
        "end_top": "end_top.png",
        "end_bottom": "end_bottom.png",
        "cap": "cap.png"
    }
    wall_images.clear()

    for name, filename in wall_files.items():
        image_path = get_asset_path(WALL_ASSET_FOLDER, filename, uncolored)
        wall_images[name] = Image.open(image_path).convert("RGBA")

def load_floor_image(uncolored=False):
    global floor_image
    image_path = get_asset_path(FLOOR_ASSET_FOLDER, "floor.png", uncolored)
    floor_image = Image.open(image_path).convert("RGBA")

def load_path_image(uncolored=False):
    global path_image
    image_path = get_asset_path(PATH_ASSET_FOLDER, "path.png", uncolored)
    path_image = Image.open(image_path).convert("RGBA")

def load_door_images(uncolored=False):
    door_files = {
        "single_horizontal": "single_horizontal.png",
        "single_vertical": "single_vertical.png",
        "double_horizontal": "double_horizontal.png",
        "double_vertical": "double_vertical.png"
    }
    door_images.clear()
    DOOR_ORIENTATION_CACHE.clear()

    for name, filename in door_files.items():
        image_path = get_asset_path(DOOR_ASSET_FOLDER, filename, uncolored)
        door_images[name] = Image.open(image_path).convert("RGBA")

def load_room_object_images(uncolored=False):
    global room_object_images

    room_object_images = []

    for image_path in sorted(OBJECT_ASSET_FOLDER.glob("*.png")):
        if uncolored:
            if not image_path.stem.endswith(UNCOLORED_SUFFIX):
                continue
        else:
            if image_path.stem.endswith(UNCOLORED_SUFFIX):
                continue

        image = Image.open(image_path).convert("RGBA")
        room_object_images.append(image)

def mm_to_px(mm):
    return round(mm * DPI / 25.4)

def resize_cached(image, size):
    key = (id(image), size)
    if key not in RESIZED_IMAGE_CACHE:
        RESIZED_IMAGE_CACHE[key] = image.resize(size, Image.Resampling.LANCZOS)

    return RESIZED_IMAGE_CACHE[key]


def get_oriented_door_image(image_name, side):
    key = (image_name, side)
    if key not in DOOR_ORIENTATION_CACHE:
        image = door_images[image_name]

        if side == "N":
            image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

        elif side == "E":
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        DOOR_ORIENTATION_CACHE[key] = image

    return DOOR_ORIENTATION_CACHE[key]

def get_cell_box(x, y, start_col):
    local_x = x - start_col

    left = mm_to_px(PAGE_MARGIN_X_MM + local_x * CELL_SIZE_MM)
    right = mm_to_px(PAGE_MARGIN_X_MM + (local_x + 1) * CELL_SIZE_MM)
    top = mm_to_px(PAGE_MARGIN_Y_MM + y * CELL_SIZE_MM)
    bottom = mm_to_px(PAGE_MARGIN_Y_MM + (y + 1) * CELL_SIZE_MM)

    return (left, top, right, bottom)

def draw_wall_image(page, image, x, y, start_col):
    box = get_cell_box(x, y, start_col)
    cell_width = box[2] - box[0]
    cell_height = box[3] - box[1]

    resized_image = resize_cached(image,(cell_width, cell_height))
    page.paste(resized_image, (box[0], box[1]), resized_image)

def draw_floor_image(page, image, x, y, start_col):
    box = get_cell_box(x, y, start_col)
    cell_width = box[2] - box[0]
    cell_height = box[3] - box[1]

    resized_image = resize_cached(image,(cell_width, cell_height))
    page.paste(resized_image,(box[0], box[1]),resized_image)

def draw_path_image(page, image, x, y, start_col):
    box = get_cell_box(x, y, start_col)
    cell_width = box[2] - box[0]
    cell_height = box[3] - box[1]

    resized_image = resize_cached(image,(cell_width, cell_height))
    page.paste(resized_image, (box[0], box[1]), resized_image)

def draw_door_image(page, image, x, y, width, height, start_col, end_col):
    door_left = mm_to_px(PAGE_MARGIN_X_MM + (x - start_col) * CELL_SIZE_MM)
    door_top = mm_to_px(PAGE_MARGIN_Y_MM + y * CELL_SIZE_MM)
    door_right = mm_to_px(PAGE_MARGIN_X_MM + (x - start_col + width) * CELL_SIZE_MM)
    door_bottom = mm_to_px(PAGE_MARGIN_Y_MM + (y + height) * CELL_SIZE_MM)

    resized_image = resize_cached(image,(door_right - door_left, door_bottom - door_top))
    page_left = mm_to_px(PAGE_MARGIN_X_MM)
    page_right = mm_to_px(PAGE_MARGIN_X_MM + (end_col - start_col) * CELL_SIZE_MM)

    visible_left = max(door_left, page_left)
    visible_right = min(door_right, page_right)

    if visible_left >= visible_right:
        return

    cropped_image = resized_image.crop((visible_left - door_left, 0, visible_right - door_left, resized_image.height))
    page.paste(cropped_image, (visible_left, door_top), cropped_image)

def get_wall_type(x, y, wall_cells):
    up = (x, y - 1) in wall_cells
    down = (x, y + 1) in wall_cells
    left = (x - 1, y) in wall_cells
    right = (x + 1, y) in wall_cells

    connections = [up, down, left, right]
    if all(connections):
        return "cross"

    if up and down and left:
        return "t_right"
    if up and down and right:
        return "t_left"
    if left and right and up:
        return "t_down"
    if left and right and down:
        return "t_up"

    if left and right:
        return "horizontal"
    if up and down:
        return "vertical"

    if up and right:
        return "corner_tr"
    if up and left:
        return "corner_tl"
    if down and right:
        return "corner_br"
    if down and left:
        return "corner_bl"
    
    if left:
        return "end_left"
    if right:
        return "end_right"
    if up:
        return "end_top"
    if down:
        return "end_bottom"
    return "cap"

def get_door_clearance_cells(room):
    blocked_cells = set()
    for door in room.doors:
        side, x, y, width = door

        for i in range(width):
            for distance in range(1, DOOR_CLEARANCE + 1):

                if side == "N":
                    blocked_cells.add((x + i, y + distance))
                elif side == "S":
                    blocked_cells.add((x + i, y - distance))
                elif side == "W":
                    blocked_cells.add((x + distance, y + i))
                elif side == "E":
                    blocked_cells.add((x - distance, y + i))
    return blocked_cells

def draw_cell(draw, x, y, color, start_col, end_col):
    if x >= start_col:
        if x < end_col:

            box = get_cell_box(x, y, start_col)
            draw.rectangle(box,fill=color)

def draw_room_walls(page, dungeon, start_col, end_col):
    wall_cells = set()
    door_cells = set()

    for room in dungeon.rooms:
        for opening in room.openings:
            door_cells.update(opening_cells(opening))

    for room in dungeon.rooms:
        interior = room.interior()

        for x, y in room.footprint():
            if (x, y) not in interior:
                wall_cells.add((x, y))

    wall_cells -= door_cells

    for x, y in wall_cells:
        if x >= start_col and x < end_col:

            wall_type = get_wall_type(x, y, wall_cells)
            wall_image = wall_images[wall_type]
            draw_wall_image(page,wall_image,x,y,start_col)

def draw_paths(page, dungeon, start_col, end_col):
    path_cells = set()

    for x, y in dungeon.corridors:
        path_cells.add((x, y))

    for x, y in dungeon.entrance:
        path_cells.add((x, y))

    for room in dungeon.rooms:
        for opening in room.openings:
            for x, y in opening_cells(opening):
                path_cells.add((x, y))

    for x, y in path_cells:
        if x >= start_col and x < end_col:
            draw_path_image(page, path_image, x, y, start_col)

def draw_room_floors(page, dungeon, start_col, end_col):
    for room in dungeon.rooms:
        door_clearance = get_door_clearance_cells(room)
        object_count = 0

        for x, y in room.interior():
            if x >= start_col and x < end_col:
                draw_floor_image(page, floor_image, x, y, start_col)

                if not room_object_images:
                    continue
                if (x, y) in door_clearance:
                    continue
                if object_count >= MAX_ROOM_OBJECTS:
                    continue

                if random.random() < ROOM_OBJECT_CHANCE:
                    selected_object = random.choice(room_object_images)
                    draw_floor_image(page, selected_object, x, y, start_col)
                    object_count += 1

def draw_room_doors(page, dungeon, start_col, end_col):
    drawn_doors = set()

    for room in dungeon.rooms:
        for door in room.doors:
            side, x, y, door_width = door

            if side == "N" or side == "S":
                orientation = "horizontal"
                image_width = door_width
                image_height = 1
            else:
                orientation = "vertical"
                image_width = 1
                image_height = door_width

            if door_width == 1:
                door_type = "single"
            else:
                door_type = "double"

            image_name = door_type + "_" + orientation
            door_key = (orientation, x, y, door_width)

            if door_key in drawn_doors:
                continue

            drawn_doors.add(door_key)
            door_image = get_oriented_door_image(image_name, side)

            draw_door_image(page, door_image, x, y, image_width, image_height, start_col, end_col)


def draw_grid(draw, start_col, end_col):
    panel_x = mm_to_px(PAGE_MARGIN_X_MM)
    panel_y = mm_to_px(PAGE_MARGIN_Y_MM)

    for col in range(end_col - start_col + 1):
        x = panel_x + mm_to_px(col * CELL_SIZE_MM)
        draw.line((x, panel_y, x, panel_y + mm_to_px(PANEL_HEIGHT_MM)), fill="black", width=3)

    for row in range(GRID_HEIGHT + 1):
        y = panel_y + mm_to_px(row * CELL_SIZE_MM)
        draw.line((panel_x, y, panel_x + mm_to_px(PANEL_WIDTH_MM), y), fill="black", width=3)

def create_page(dungeon, start_col, end_col, uncolored=False):
    page_width = mm_to_px(A3_WIDTH_MM)
    page_height = mm_to_px(A3_HEIGHT_MM)

    image = Image.new("RGB", (page_width, page_height), "white")
    draw = ImageDraw.Draw(image)

    panel_left = mm_to_px(PAGE_MARGIN_X_MM)
    panel_top = mm_to_px(PAGE_MARGIN_Y_MM)
    panel_right = panel_left + mm_to_px(PANEL_WIDTH_MM)
    panel_bottom = panel_top + mm_to_px(PANEL_HEIGHT_MM)

    if uncolored:
        background_color = (255, 255, 255)
    else:
        background_color = (222, 205, 170) 

    draw.rectangle((panel_left, panel_top, panel_right, panel_bottom),fill=background_color)

    draw_room_floors(image,dungeon,start_col,end_col)
    draw_room_walls(image, dungeon, start_col, end_col)
    draw_paths(image, dungeon, start_col, end_col)
    draw_room_doors(image, dungeon, start_col, end_col)
    draw_grid(draw, start_col, end_col)
    return image

def save_page_as_pdf(image, filename):
    pdf = canvas.Canvas(str(filename), pagesize=(A3_WIDTH_MM * mm, A3_HEIGHT_MM * mm))
    pdf.drawImage(ImageReader(image), 0, 0, width=A3_WIDTH_MM * mm, height=A3_HEIGHT_MM * mm)
    pdf.save()

def draw_preview(dungeon,output_folder,uncolored=False):
    page1 = create_page(dungeon, 0, 11, uncolored=uncolored)
    page2 = create_page(dungeon, 11, 22, uncolored=uncolored)
    page1_file = output_folder / "dungeon_page_1.png"
    page2_file = output_folder / "dungeon_page_2.png"

    page1.save(page1_file, dpi=(DPI, DPI))
    page2.save(page2_file, dpi=(DPI, DPI))

    save_page_as_pdf(page1, output_folder / "dungeon_page_1.pdf")
    save_page_as_pdf(page2, output_folder / "dungeon_page_2.pdf")

    gap = mm_to_px(PAGE_GAP_MM)

    preview = Image.new("RGB",(page1.width + page2.width + gap, page1.height), "lightgray")
    preview.paste(page1, (0, 0))
    preview.paste(page2, (page1.width + gap, 0))

    preview.save(output_folder / "dungeon_preview.png", dpi=(DPI, DPI))

    print(f"Maps saved to: {output_folder}")
