import io
import unittest

from data import Header, Image, Pixel, MalformedPixelError, PartialPixelError
import utility
import sepia
import fade
import flip


class SepiaTests(unittest.TestCase):
    def test_sepia_truncates_channels(self):
        pixel = Pixel(100, 50, 25)
        result = sepia.sepia_pixel(pixel, 255)
        self.assertEqual(result, Pixel(82, 73, 57))

    def test_sepia_clips_to_custom_max_color(self):
        pixel = Pixel(255, 255, 255)
        result = sepia.sepia_pixel(pixel, 100)
        self.assertEqual(result, Pixel(100, 100, 100))


class FadeTests(unittest.TestCase):
    def test_fade_is_full_scale_at_center(self):
        pixel = Pixel(101, 202, 50)
        result = fade.fade_pixel(pixel, 10, 20, 10, 20, 100)
        self.assertEqual(result, Pixel(101, 202, 50))

    def test_fade_uses_twenty_percent_minimum_scale(self):
        pixel = Pixel(100, 200, 51)
        result = fade.fade_pixel(pixel, 0, 0, 100, 100, 10)
        self.assertEqual(result, Pixel(20, 40, 10))


class FlipTests(unittest.TestCase):
    def setUp(self):
        header = Header(3, 2, 255)
        pixels = [Pixel(1, 0, 0), Pixel(2, 0, 0), Pixel(3, 0, 0),
                Pixel(4, 0, 0), Pixel(5, 0, 0), Pixel(6, 0, 0)]
        self.image = Image(header, pixels)

    def test_horizontal_flip_on_nonsquare_image(self):
        result = flip.flip_horizontal(self.image)
        self.assertEqual(result,
                        [Pixel(3, 0, 0), Pixel(2, 0, 0), Pixel(1, 0, 0),
                        Pixel(6, 0, 0), Pixel(5, 0, 0), Pixel(4, 0, 0)])

    def test_vertical_flip_on_nonsquare_image(self):
        result = flip.flip_vertical(self.image)
        self.assertEqual(result,
                        [Pixel(4, 0, 0), Pixel(5, 0, 0), Pixel(6, 0, 0),
                        Pixel(1, 0, 0), Pixel(2, 0, 0), Pixel(3, 0, 0)])


class ParsingTests(unittest.TestCase):
    def test_get_image_reads_synthetic_p3(self):
        stream = io.StringIO("P3\n2 2\n255\n1 2 3 4 5 6\n7 8 9 10 11 12\n")
        image = utility.get_image(stream)
        self.assertEqual(image.header, Header(2, 2, 255))
        self.assertEqual(image.pixels,
                        [Pixel(1, 2, 3), Pixel(4, 5, 6),
                        Pixel(7, 8, 9), Pixel(10, 11, 12)])

    def test_create_pixel_rejects_partial_and_malformed_pixels(self):
        with self.assertRaises(PartialPixelError):
            utility._create_pixel(['1', '2'], 0, 0)
        with self.assertRaises(MalformedPixelError):
            utility._create_pixel(['1', 'bad', '3'], 0, 1)


class ArgumentTests(unittest.TestCase):
    def test_sepia_check_args_requires_one_input(self):
        self.assertTrue(sepia.check_args(['sepia.py', 'image.ppm']))
        self.assertFalse(sepia.check_args(['sepia.py']))

    def test_fade_check_args_requires_four_arguments(self):
        self.assertTrue(fade.check_args(['fade.py', 'image.ppm', '1', '2', '10']))
        self.assertFalse(fade.check_args(['fade.py', 'image.ppm', '1', '2']))


if __name__ == '__main__':
    unittest.main()
