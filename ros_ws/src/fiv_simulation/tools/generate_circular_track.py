from math import hypot
from pathlib import Path


SIZE = 500
RESOLUTION = 0.05
INNER_RADIUS = 5.5
OUTER_RADIUS = 8.5


def generate_map(output_path):
    center = (SIZE - 1) / 2.0
    with Path(output_path).open('w', encoding='ascii', newline='\n') as image:
        image.write(f'P2\n{SIZE} {SIZE}\n255\n')
        for row in range(SIZE):
            y = (center - row) * RESOLUTION
            pixels = []
            for col in range(SIZE):
                x = (col - center) * RESOLUTION
                radius = hypot(x, y)
                pixels.append(
                    '255' if INNER_RADIUS <= radius <= OUTER_RADIUS else '0'
                )
            image.write(' '.join(pixels) + '\n')


if __name__ == '__main__':
    generate_map(Path(__file__).parents[1] / 'maps' / 'circular_track.pgm')
