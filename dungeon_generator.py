import random
import json
from collections import deque
from config import *
from models import Room, Dungeon, opening_cells

def can_place_room(room, existing_rooms):
    for other in existing_rooms:
        overlap = room.footprint() & other.footprint()

        if not overlap:
            continue

        shared = shared_wall_sides(room, other)

        if shared is None:
            return False
        
        side_a, side_b, start, end, direction = shared
        if direction == "V":

            if side_a == "E":
                wall_x = room.x + room.width + 1
            else:
                wall_x = room.x

            for x, y in overlap:
                if x != wall_x:
                    return False

        else:
            if side_a == "S":
                wall_y = room.y + room.height + 1
            else:
                wall_y = room.y

            for x, y in overlap:
                if y != wall_y:
                    return False
    return True

def shared_wall_sides(room, other):
    if room.x + room.width + 1 == other.x:
        start = max(room.y + 1, other.y + 1)
        end = min(room.y + room.height,other.y + other.height)

        if start <= end:
            return "E", "W", start, end, "V"

    if other.x + other.width + 1 == room.x:
        start = max(room.y + 1, other.y + 1)
        end = min(room.y + room.height,other.y + other.height)

        if start <= end:
            return "W", "E", start, end, "V"

    if room.y + room.height + 1 == other.y:
        start = max(room.x + 1, other.x + 1)
        end = min(room.x + room.width,other.x + other.width)

        if start <= end:
            return "S", "N", start, end, "H"

    if other.y + other.height + 1 == room.y:

        start = max(room.x + 1, other.x + 1)
        end = min(room.x + room.width,other.x + other.width)

        if start <= end:
            return "N", "S", start, end, "H"
    return None

def create_rooms(target_room_count=None):
    if target_room_count is None:
        target_room_count = MAX_ROOMS

    rooms = []

    for _ in range(target_room_count):
        possible_rooms = []

        for width in range(MIN_ROOM_WIDTH, MAX_ROOM_WIDTH + 1):
            for height in range(MIN_ROOM_HEIGHT, MAX_ROOM_HEIGHT + 1):

                for x in range(0, GRID_WIDTH - width - 1):
                    for y in range(0, GRID_HEIGHT - height - 1):

                        room = Room(len(rooms),x,y,width,height)
                        
                        if can_place_room(room, rooms):
                            area = width * height

                            if area <= 12:
                                weight = 7
                            elif area <= 16:
                                weight = 10
                            elif area <= 20:
                                weight = 6
                            else:
                                weight = 2

                            possible_rooms.append((room, weight))

        if not possible_rooms:
            break

        room, weight = random.choices(possible_rooms,weights=[item[1] for item in possible_rooms], k=1)[0]
        rooms.append(room)

    if len(rooms) < MIN_ROOMS:
        return None                          
    return rooms

def create_opening(room, side):

    if side in ("N", "S"):
        start = room.x
        size = room.width

    elif side in ("W", "E"):
        start = room.y
        size = room.height

    else:
        raise ValueError("Invalid wall side.")

    possible_widths = []
    for width in (1, 2):
        if start + size - width >= start + 2:
            possible_widths.append(width)

    opening_width = random.choice(possible_widths)

    position = random.randint(start + 2,start + size - opening_width)

    if side == "N":
        return (side, position, room.y, opening_width)

    elif side == "S":
        return (side,position,room.y + room.height + 1,opening_width)

    elif side == "W":
        return (side, room.x, position, opening_width)

    elif side == "E":
        return (side,room.x + room.width + 1,position,opening_width)
    
def outside_opening(opening):
    side, x, y, opening_width = opening
    outside_cells = []

    for i in range(opening_width):
        if side == "N":
            outside_cells.append((x + i, y - 1))
        elif side == "S":
            outside_cells.append((x + i, y + 1))
        elif side == "W":
            outside_cells.append((x - 1, y + i))
        elif side == "E":
            outside_cells.append((x + 1, y + i))
        else:
            raise ValueError("Invalid wall side.")

    return outside_cells

def choose_room_sides(room,rooms):
    shared_sides = set()

    for other in rooms:
        if other.id == room.id:
            continue

        shared = shared_wall_sides(room, other)

        if shared is not None:
            side_a, side_b, start, end, direction = shared
            shared_sides.add(side_a)

    sides = []

    if room.y > 0 and "N" not in shared_sides:
        sides.append("N")

    if room.y + room.height + 2 < GRID_HEIGHT and "S" not in shared_sides:
        sides.append("S")

    if room.x > 0 and "W" not in shared_sides:
        sides.append("W")

    if room.x + room.width + 2 < GRID_WIDTH and "E" not in shared_sides:
        sides.append("E")

    if len(sides) < 2:
        return None

    return random.sample(sides, 2)

def create_room_connection(room, side):
    opening = create_opening(room, side)
    has_door = random.random() < DOOR_CHANCE
    connection = {"room_id": room.id, "opening": opening, "opening_cells": list(opening_cells(opening)), "outside_cells": outside_opening(opening), "has_door": has_door}
    return connection

def find_path(start, goals, blocked):
    queue = deque([start])
    came_from = {start: None}

    while queue:
        current = queue.popleft()
        if current in goals:
            path = []

            while current is not None:
                path.append(current)
                current = came_from[current]

            path.reverse()
            return path

        x, y = current
        neighbors = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

        for neighbor in neighbors:
            nx, ny = neighbor
            if not (0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT):
                continue

            if neighbor in came_from:
                continue

            if neighbor in blocked:
                continue

            came_from[neighbor] = current
            queue.append(neighbor)

    return None

def connect_two_rooms(connection_a, connection_b, blocked):
    start_cells = connection_a["outside_cells"]
    goal_cells = set(connection_b["outside_cells"])

    start_cells = [cell for cell in start_cells if cell not in blocked]
    goal_cells = {cell for cell in goal_cells if cell not in blocked}

    if not start_cells or not goal_cells:
        return None

    for start in start_cells:
        path = find_path(start, goal_cells, blocked)
        
        if path is not None:
            return path
    return None

def widen_corridor(path, width, blocked):
    widened = set(path)

    if width == 1:
        return widened

    if width != 2:
        return None

    for i in range(len(path)-1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]

        dx = x2 - x1
        dy = y2 - y1

        if abs(dx) + abs(dy) != 1:
            return None

        for index in (i, i + 1):
            if index == 0 or index == len(path) - 1:
                continue

            x, y = path[index]

            extra_cell = (x - dy, y + dx)
            ex, ey = extra_cell

            if not (0 <= ex < GRID_WIDTH and 0 <= ey < GRID_HEIGHT):
                return None

            if extra_cell in blocked:
                return None

            widened.add(extra_cell)
    return widened

def connect_rooms(rooms):
    connections = []
    corridors = []
    centerlines = []
    room_sides = {}

    for i in range(len(rooms)):

        room_a = rooms[i]
        for room_b in rooms[i + 1:]:

            shared = shared_wall_sides(room_a, room_b)

            if shared is None:
                continue

            side_a, side_b, start, end, direction = shared

            position = random.randint(start, end)

            if direction == "V":
                x_a = (room_a.x + room_a.width + 1 if side_a == "E" else room_a.x)
                x_b = (room_b.x + room_b.width + 1 if side_b == "E" else room_b.x)

                opening_a = (side_a, x_a, position, 1)
                opening_b = (side_b, x_b, position, 1)

            else:
                y_a = (room_a.y + room_a.height + 1 if side_a == "S" else room_a.y)
                y_b = (room_b.y + room_b.height + 1 if side_b == "S" else room_b.y)

                opening_a = (side_a, position, y_a, 1)
                opening_b = (side_b, position, y_b, 1)

            room_a.openings.append(opening_a)
            room_b.openings.append(opening_b)

            if random.random() < DOOR_CHANCE:
                room_a.doors.append(opening_a)
                room_b.doors.append(opening_b)

    for room in rooms:
        room_sides[room.id] = choose_room_sides(room, rooms)

        if room_sides[room.id] is None:
            return None

    blocked = set()
    for room in rooms:
        blocked.update(room.footprint())

    used_corridor_cells = set()
    for i in range(len(rooms)):
        room_a = rooms[i]
        room_b = rooms[(i + 1) % len(rooms)]

        side_a = room_sides[room_a.id][1]
        side_b = room_sides[room_b.id][0]

        connection_a = create_room_connection(room_a, side_a)
        connection_b = create_room_connection(room_b, side_b)

        path_blocked = blocked | used_corridor_cells

        path = connect_two_rooms(connection_a,connection_b,path_blocked)
        if path is None:
            return None

        door_width_a = connection_a["opening"][3]
        door_width_b = connection_b["opening"][3]

        if door_width_a == 1 and door_width_b == 1:
            corridor_width = 1
        else:
            corridor_width = random.randint(MIN_CORRIDOR_WIDTH,MAX_CORRIDOR_WIDTH)

        widened_path = widen_corridor(path,corridor_width,path_blocked)
        if widened_path is None:
            return None

        widened_path.update(connection_a["outside_cells"])
        widened_path.update(connection_b["outside_cells"])

        if widened_path & path_blocked:
            return None

        corridors.append(widened_path)
        centerlines.append(set(path))

        used_corridor_cells.update(widened_path)

        connections.append(connection_a)
        connections.append(connection_b)

        room_a.openings.append(connection_a["opening"])
        room_b.openings.append(connection_b["opening"])

        if connection_a["has_door"]:
            room_a.doors.append(connection_a["opening"])

        if connection_b["has_door"]:
            room_b.doors.append(connection_b["opening"])
    return connections, corridors, centerlines

def create_entrance():
    side = random.choice(["N", "S", "W", "E"])

    if side == "N":
        x = random.randint(1, GRID_WIDTH - 2)
        y = 0
    elif side == "S":
        x = random.randint(1, GRID_WIDTH - 2)
        y = GRID_HEIGHT - 1
    elif side == "W":
        x = 0
        y = random.randint(1, GRID_HEIGHT - 2)
    else:
        x = GRID_WIDTH - 1
        y = random.randint(1, GRID_HEIGHT - 2)

    return side, x, y

def connect_entrance(dungeon):
    side, x, y = create_entrance()
    start = (x, y)
    goals = set(dungeon.corridor_centerlines)
    blocked = set(dungeon.corridors)

    for room in dungeon.rooms:
        blocked.update(room.footprint())

    blocked -= goals
    path = find_path(start, goals, blocked)

    if path is None:
        return False
    dungeon.entrance.update(path)
    return True

def validate_dungeon(dungeon):
    walkable = set()
    walkable.update(dungeon.corridors)
    walkable.update(dungeon.entrance)

    for room in dungeon.rooms:
        walkable.update(room.interior())

        for opening in room.openings:
            walkable.update(opening_cells(opening))

    if not dungeon.entrance:
        return False

    start = next(iter(dungeon.entrance))
    queue = deque([start])
    visited = {start}

    while queue:
        x, y = queue.popleft()
        neighbors = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

        for neighbor in neighbors:
            if neighbor in walkable and neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
        
    for room in dungeon.rooms:
        if not room.interior().issubset(visited):
            return False
    return True

def generate_dungeon(max_attempts=200):

    for room_count in range(MAX_ROOMS, MIN_ROOMS - 1, -1):
        print("Trying to generate", room_count, "rooms...")

        for attempt in range(max_attempts):
            dungeon = Dungeon()
            dungeon.seed = random.randrange(0, 1000000000)
            random.seed(dungeon.seed)
            rooms = create_rooms(room_count)

            if rooms is None:
                continue

            dungeon.rooms = rooms
            result = connect_rooms(dungeon.rooms)

            if result is None:
                continue

            connections, corridors, centerlines = result
            dungeon.connections = connections

            for path in centerlines:
                dungeon.corridor_centerlines.update(path)

            for corridor in corridors:
                dungeon.corridors.update(corridor)

            if not connect_entrance(dungeon):
                continue

            if not validate_dungeon(dungeon):
                continue

            print("Dungeon generated successfully!")
            print("Successful attempt:", attempt + 1)
            return dungeon
    
    print("Could not generate a valid dungeon.")
    return None

def save_dungeon_json(dungeon):
    data = {"seed": dungeon.seed, "grid_width": GRID_WIDTH, "grid_height": GRID_HEIGHT, "rooms": [], "corridors": list(dungeon.corridors), "entrance": list(dungeon.entrance), "connections": dungeon.connections}

    for room in dungeon.rooms:
        room_data = {"id": room.id, "x": room.x, "y": room.y, "width": room.width, "height": room.height, "openings": room.openings, "doors": room.doors}
        data["rooms"].append(room_data)

    output_file = OUTPUT / "dungeon.json"
    with open(output_file, "w") as file:
        json.dump(data, file, indent=4)
    print(f"Dungeon geometry saved to: {output_file}")