import pygame
import os

def find_colored_areas(image_path, target_colors, min_box_size=3):
    """
    Findet für jede gegebene Farbe alle zusammenhängenden Bereiche (Bounding Boxes) in einer PNG.
    target_colors: Dict mit {'name': (r,g,b)}
    min_box_size: Kleinste Größe für ein Objekt, um Pixel-Rauschen zu vermeiden.
    Rückgabe: Dict mit Listen von Bounding Boxes je Farbname.
    """
    # pygame.init() und pygame.quit() ENTFERNT!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    visited = [[False] * h for _ in range(w)]
    results = {name: [] for name in target_colors}

    for x in range(w):
        for y in range(h):
            if visited[x][y]:
                continue
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            for name, target in target_colors.items():
                if color == target:
                    # Flood Fill/Scan diesen Bereich
                    box = flood_fill(img, pixel_array, x, y, color, visited)
                    # Nur große Objekte zählen (min_box_size)
                    if box and (box[2]-box[0] >= min_box_size and box[3]-box[1] >= min_box_size):
                        results[name].append(box)
    return results

def flood_fill(img, pixel_array, start_x, start_y, color, visited):
    """Finde alle zusammenhängenden Pixel dieser Farbe, liefere Bounding Box"""
    w, h = img.get_size()
    min_x, max_x = start_x, start_x
    min_y, max_y = start_y, start_y
    stack = [(start_x, start_y)]
    while stack:
        x, y = stack.pop()
        if not (0 <= x < w and 0 <= y < h):
            continue
        if visited[x][y]:
            continue
        curr_color = img.unmap_rgb(pixel_array[x][y])[:3]
        if curr_color != color:
            continue
        visited[x][y] = True
        min_x, max_x = min(min_x, x), max(max_x, x)
        min_y, max_y = min(min_y, y), max(max_y, y)
        # Nachbarn hinzufügen
        stack.extend([(x+1, y), (x-1, y), (x, y+1), (x, y-1)])
    # Rückgabe: Bounding Box (min_x, min_y, max_x, max_y)
    return (min_x, min_y, max_x, max_y) if (max_x > min_x and max_y > min_y) else None

def print_unique_colors(image_path):
    """
    Gibt alle eindeutigen RGB-Farben der Map aus.
    """
    # pygame.init() und pygame.quit() ENTFERNT!
    # pygame.display.set_mode((1, 1)) ENTFERNT!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    color_set = set()
    for x in range(w):
        for y in range(h):
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            color_set.add(color)
    print("Alle in der Map gefundenen RGB-Farben:")
    for c in sorted(color_set):
        print(c)

def color_match(c, ref, tol):
    """Vergleicht zwei Farben mit Toleranz."""
    return all(abs(int(a) - int(b)) <= t for a, b, t in zip(c, ref, tol))

COLOR_RANGES = {
    'no_go':         {'ref': (0, 0, 0),         'tol': (10, 10, 10)},       # Wände
    'walkable':      {'ref': (128, 128, 128),   'tol': (10, 10, 10)},       # Hauptlaufbereich
    'nexus_left':    {'ref': (245, 155, 20),    'tol': (10, 10, 10)},       # Linkes Hauptgebäude (orange)
    'nexus_right':   {'ref': (50, 100, 200),    'tol': (10, 10, 10)},       # Rechtes Hauptgebäude (blau)
    'tower_left':    {'ref': (100, 0, 0),       'tol': (10, 10, 10)},       # Linke Tower (rot)
    'tower_right':   {'ref': (20, 150, 170),    'tol': (10, 10, 10)},       # Rechte Tower (türkis)
    'barrier_left':  {'ref': (25, 70, 0),       'tol': (0, 0, 0)},          # Linke Barriere (dunkelgrün)
    'barrier_right': {'ref': (25, 75, 1),       'tol': (0, 0, 0)}           # Rechte Barriere (grün)
}

def find_all_objects_with_tolerance(image_path, color_ranges=COLOR_RANGES, min_box_size=3):
    """
    Scannt das Bild und gibt für jede Kategorie (tower, barrier, nexus, walkable, no_go)
    eine Liste von Bounding Boxes zurück – erkennt Objekte per Farbtoleranz!
    """
    # pygame.init() und pygame.quit() ENTFERNT!
    # pygame.display.set_mode((1, 1)) ENTFERNT!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    visited = [[False] * h for _ in range(w)]
    results = {name: [] for name in color_ranges}

    for x in range(w):
        for y in range(h):
            if visited[x][y]:
                continue
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            for name, data in color_ranges.items():
                if color_match(color, data['ref'], data['tol']):
                    # Flood Fill/Scan diesen Bereich
                    box = flood_fill(img, pixel_array, x, y, color, visited)
                    if box and (box[2]-box[0] >= min_box_size and box[3]-box[1] >= min_box_size):
                        results[name].append(box)
    return results

def generate_entities_from_boxes(boxes):
    """
    Erzeugt Entity-Dictionaries aus den Bounding Boxes.
    Rückgabe: Dict {kategorie: [entity-dict, ...]}
    """
    entities = {}
    for key, boxlist in boxes.items():
        entities[key] = []
        for box in boxlist:
            min_x, min_y, max_x, max_y = box
            entity = {
                "type": key,
                "rect": (min_x, min_y, max_x-min_x, max_y-min_y),
                "center": ((min_x+max_x)//2, (min_y+max_y)//2),
                "bbox": box
            }
            entities[key].append(entity)
    return entities
