import math
import sys
from typing import List, NoReturn, TextIO, cast

import utility
from data import Header, Pixel

OUT_FILE = 'faded.ppm'
NUM_ARGS = 5
INPUT_ARG = 1
CENTER_ROW_ARG = 2
CENTER_COL_ARG = 3
RADIUS_ARG = 4
PROG_NAME = 'fade.py'

INVALID_P3_FORMAT = 'invalid P3 header format'
INVALID_ARGUMENT = 'invalid integer argument'
INVALID_RADIUS = 'radius must be positive'


def check_args(argv: List[str]) -> bool:
    return len(argv) == NUM_ARGS


def prog_name(argv: List[str]) -> str:
    return argv[0] if argv and argv[0] else PROG_NAME


def error(msg: str) -> NoReturn:
    print(msg, file=sys.stderr)
    raise SystemExit(1)


def usage(name: str) -> None:
    error('usage: {} image.ppm center_row center_col radius'.format(name))


def open_file(name: str, mode: str) -> TextIO:
    try:
        return cast(TextIO, open(name, mode))
    except IOError as e:
        error('{}: {}'.format(name, e.strerror))


def write_header(out: TextIO, header: Header) -> None:
    print('P3', file=out)
    print('{} {}'.format(header.width, header.height), file=out)
    print(header.max_color, file=out)


def fade_pixel(pixel: Pixel, row: int, col: int,
            center_row: int, center_col: int, radius: int) -> Pixel:
    distance = math.hypot(row - center_row, col - center_col)
    factor = max(0.2, (radius - distance) / radius)

    return Pixel(int(pixel.red * factor),
                 int(pixel.green * factor),
                 int(pixel.blue * factor))


def convert_fade(input_image_path: str, center_row: int,
                center_col: int, radius: int,
                output_image_path: str = OUT_FILE) -> None:
    with open_file(input_image_path, 'r') as infile:
        image = utility.get_image(infile)

    with open_file(output_image_path, 'w') as out:
        write_header(out, image.header)
        for idx, pixel in enumerate(image.pixels):
            row = idx // image.header.width
            col = idx % image.header.width
            faded = fade_pixel(pixel, row, col,
                            center_row, center_col, radius)
            print('{} {} {}'.format(faded.red, faded.green, faded.blue), file=out)


def main(argv: List[str]) -> None:
    try:
        if not check_args(argv):
            usage(prog_name(argv))

        try:
            center_row = int(argv[CENTER_ROW_ARG])
            center_col = int(argv[CENTER_COL_ARG])
            radius = int(argv[RADIUS_ARG])
        except ValueError:
            error(INVALID_ARGUMENT)

        if radius <= 0:
            error(INVALID_RADIUS)

        convert_fade(argv[INPUT_ARG], center_row, center_col, radius)
    except utility.MalformedPixelError as err:
        error(str(err))
    except utility.P3InvalidHeaderError:
        error(INVALID_P3_FORMAT)
    except utility.PartialPixelError as err:
        error(str(err))


if __name__ == '__main__':
    main(sys.argv)
