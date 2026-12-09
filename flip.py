import sys
from typing import List, NoReturn, TextIO, cast

import utility
from data import Header, Pixel, Image

HORIZONTAL_OUT_FILE = 'flip_horizontal.ppm'
VERTICAL_OUT_FILE = 'flip_vertical.ppm'
NUM_ARGS = 2
INPUT_ARG = 1
PROG_NAME = 'flip.py'

INVALID_P3_FORMAT = 'invalid P3 header format'


def check_args(argv: List[str]) -> bool:
    return len(argv) == NUM_ARGS


def prog_name(argv: List[str]) -> str:
    return argv[0] if argv and argv[0] else PROG_NAME


def error(msg: str) -> NoReturn:
    print(msg, file=sys.stderr)
    raise SystemExit(1)


def usage(name: str) -> None:
    error('usage: {} image.ppm'.format(name))


def open_file(name: str, mode: str) -> TextIO:
    try:
        return cast(TextIO, open(name, mode))
    except IOError as e:
        error('{}: {}'.format(name, e.strerror))


def write_header(out: TextIO, header: Header) -> None:
    print('P3', file=out)
    print('{} {}'.format(header.width, header.height), file=out)
    print(header.max_color, file=out)


def write_pixels(out: TextIO, pixels: List[Pixel]) -> None:
    for pixel in pixels:
        print('{} {} {}'.format(pixel.red, pixel.green, pixel.blue), file=out)


def image_rows(image: Image) -> List[List[Pixel]]:
    width = image.header.width
    return [image.pixels[start:start + width]
            for start in range(0, len(image.pixels), width)]


def flip_horizontal(image: Image) -> List[Pixel]:
    rows = image_rows(image)
    return [pixel for row in rows for pixel in reversed(row)]


def flip_vertical(image: Image) -> List[Pixel]:
    rows = image_rows(image)
    return [pixel for row in reversed(rows) for pixel in row]


def convert_flip(input_image_path: str) -> None:
    with open_file(input_image_path, 'r') as infile:
        image = utility.get_image(infile)

    horizontal_pixels = flip_horizontal(image)
    with open_file(HORIZONTAL_OUT_FILE, 'w') as out:
        write_header(out, image.header)
        write_pixels(out, horizontal_pixels)

    vertical_pixels = flip_vertical(image)
    with open_file(VERTICAL_OUT_FILE, 'w') as out:
        write_header(out, image.header)
        write_pixels(out, vertical_pixels)


def main(argv: List[str]) -> None:
    try:
        if not check_args(argv):
            usage(prog_name(argv))
        convert_flip(argv[INPUT_ARG])
    except utility.MalformedPixelError as err:
        error(str(err))
    except utility.P3InvalidHeaderError:
        error(INVALID_P3_FORMAT)
    except utility.PartialPixelError as err:
        error(str(err))


if __name__ == '__main__':
    main(sys.argv)
