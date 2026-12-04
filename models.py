
class Room:
    def __init__(self, room_id, x, y, width, height):
        self.id = room_id
        self.x = x
        self.y = y
        self.width = width
        self.height = height

        self.openings = []
        self.doors = []

    def footprint(self):
        room_cells = set()

        for x in range(self.x, self.x+self.width+2):
            for y in range(self.y, self.y+self.height+2):
                room_cells.add((x,y))
        return room_cells

    def interior(self):
        floor_cells = set()

        for x in range(self.x+1, self.x+self.width+1):
            for y in range(self.y + 1, self.y + self.height + 1):
               floor_cells.add((x, y)) 
        return floor_cells

class Dungeon:
    def __init__(self):
        self.rooms = []
        self.corridors = set()
        self.doors = set()
        self.entrance = set()
        self.corridors = set()
        self.corridor_centerlines = set()
        self.corridor_widths = {}
        self.seed = None

def opening_cells(opening):
    side, x, y, opening_width = opening
    cells = set()

    for i in range(opening_width):
        if side in ("N", "S"):
            cells.add((x + i, y))

        else:
            cells.add((x, y + i))
    return cells