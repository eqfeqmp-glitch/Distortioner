import unittest
from PIL import Image, ImageChops

from distortioner import content_aware_distort


class DistortionTests(unittest.TestCase):
    def setUp(self):
        # A small, high-contrast pattern gives seam carving meaningful content.
        self.image = Image.new("RGB", (96, 72), "white")
        for x in range(20, 75):
            for y in range(15, 58):
                self.image.putpixel((x, y), (20, 80, 180))
        for x in range(10, 90, 10):
            for y in range(8, 65):
                self.image.putpixel((x, y), (0, 0, 0))

    def test_zero_intensity_preserves_pixels_and_size(self):
        result = content_aware_distort(self.image, 0)
        self.assertEqual(result.size, self.image.size)
        self.assertIsNone(ImageChops.difference(result, self.image).getbbox())

    def test_zero_intensity_preserves_large_original_exactly(self):
        large = Image.new('RGB', (900, 700), (10, 30, 90))
        large.putpixel((450, 350), (255, 0, 0))
        result = content_aware_distort(large, 0)
        self.assertEqual(result.size, large.size)
        self.assertIsNone(ImageChops.difference(result, large).getbbox())

    def test_positive_intensity_changes_pixels(self):
        result = content_aware_distort(self.image, 35)
        self.assertEqual(result.size, self.image.size)
        self.assertIsNotNone(ImageChops.difference(result, self.image).getbbox())

    def test_intensity_is_clamped(self):
        low = content_aware_distort(self.image, -100)
        zero = content_aware_distort(self.image, 0)
        high = content_aware_distort(self.image, 100)
        ninety = content_aware_distort(self.image, 90)
        self.assertIsNone(ImageChops.difference(low, zero).getbbox())
        self.assertIsNone(ImageChops.difference(high, ninety).getbbox())

    def test_small_image_keeps_dimensions(self):
        tiny = Image.new("RGB", (3, 3), "red")
        result = content_aware_distort(tiny, 90)
        self.assertEqual(result.size, (3, 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
