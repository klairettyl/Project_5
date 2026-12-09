import sys
from typing import List, NoReturn, TextIO, cast

import utility
from data import Header, Pixel

OUT_FILE = 'sepia.ppm'
NUM_ARGS = 2
INPUT_ARG = 1
PROG_NAME = 'sepia.py'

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


def sepia_pixel(pixel: Pixel, max_color: int) -> Pixel:
    red = int(0.393 * pixel.red + 0.769 * pixel.green + 0.189 * pixel.blue)
    green = int(0.349 * pixel.red + 0.686 * pixel.green + 0.168 * pixel.blue)
    blue = int(0.272 * pixel.red + 0.534 * pixel.green + 0.131 * pixel.blue)

    return Pixel(min(red, max_color),
                 min(green, max_color),
                 min(blue, max_color))


def convert_sepia(input_image_path: str, output_image_path: str = OUT_FILE) -> None:
    with open_file(input_image_path, 'r') as infile:
        image = utility.get_image(infile)

    with open_file(output_image_path, 'w') as out:
        write_header(out, image.header)
        for pixel in image.pixels:
            converted = sepia_pixel(pixel, image.header.max_color)
            print('{} {} {}'.format(converted.red, converted.green, converted.blue), file=out)


def main(argv: List[str]) -> None:
    try:
        if not check_args(argv):
            usage(prog_name(argv))
        convert_sepia(argv[INPUT_ARG], OUT_FILE)
    except utility.MalformedPixelError as err:
        error(str(err))
    except utility.P3InvalidHeaderError:
        error(INVALID_P3_FORMAT)
    except utility.PartialPixelError as err:
        error(str(err))


if __name__ == '__main__':
    main(sys.argv)
