import json
import pygame
pygame.init()
pygame.display.set_mode((1, 1))  # Mini-Display für Image-Konvertierung!
from map_objects import find_all_objects_with_tolerance, generate_entities_from_boxes

boxes = find_all_objects_with_tolerance("assets/images/ERAM_Map_V2.png")
entities = generate_entities_from_boxes(boxes)

with open("assets/entities_cache.json", "w") as f:
    json.dump(entities, f)
print("Map-Entities wurden in assets/entities_cache.json gespeichert!")
