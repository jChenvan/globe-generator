import json
import os
from PIL import Image, ImageDraw

def get_hex_digits(num):
    hex_string = hex(num)[2:]
    if len(hex_string) < 2:
        hex_string = '0' + hex_string
    return hex_string

class ColorTracker:
    def __init__(self) -> None:
        self.red = 255
        self.green = 255
        self.blue = 255

    def read_color(self):
        return (self.red, self.green, self.blue)
    
    def read_hex(self):
        return get_hex_digits(self.red) + get_hex_digits(self.green) + get_hex_digits(self.blue)

    def next_color(self):
        self.blue -= 15
        if self.blue < 0:
            self.blue = 255
            self.green -= 15
        if self.green < 0:
            self.green = 255
            self.red -= 15

def load_border_data():
    with open('border_data.json') as f:
        return json.load(f)

def preprocess_border_data(coords, width, height):
    processed = []

    for c in coords:
        x = c[0]
        y = c[1]
        new_x = (x + 180) * width / 360
        new_y = (90 - y) * height / 180

        processed.append((new_x, new_y))

    return processed

def create_globe_texture(width = 4096, height = 2048):
    texture = Image.new('RGB', (width, height))
    texture_draw = ImageDraw.Draw(texture)

    border_data = load_border_data()

    color_tracker = ColorTracker()

    color_map = {}

    for feature in border_data['features']:
        name = feature['properties']['NAME']
        raw_border_coordinates = feature['geometry']['coordinates']
        geo_type = feature['geometry']['type']

        border_coordinates = raw_border_coordinates

        if geo_type == 'MultiPolygon':
            merged_border_coordinates = []
            for x in border_coordinates:
                for y in x:
                    merged_border_coordinates.append(y)
            border_coordinates = merged_border_coordinates
        
        border_coordinates = list(map(lambda x: preprocess_border_data(x, width, height), border_coordinates))

        for poly in border_coordinates:
            texture_draw.polygon(poly, fill=color_tracker.read_color(), width=0)

        color_map[name] = color_tracker.read_hex()

        color_tracker.next_color()

    texture = texture_draw._image

    return texture, color_map

if __name__ == '__main__':
    img, color_map = create_globe_texture()
    os.makedirs("./output", exist_ok=True)
    img.save('./output/texture.png')
    with open('./output/color_map.json', 'w') as f:
        json.dump(color_map, f, indent = 2)