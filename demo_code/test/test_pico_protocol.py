import unittest

from demo_code.pico.main import parse_frame


class PicoProtocolTests(unittest.TestCase):
    def test_accepts_neutral_frame(self):
        self.assertEqual(parse_frame('C,7,0.0,0.0\n'), (7, 0.0, 0.0))

    def test_parses_motion_values_for_firmware_disarm_check(self):
        self.assertEqual(parse_frame('C,8,0.1,-0.2\n'), (8, 0.1, -0.2))

    def test_rejects_malformed_nonfinite_and_out_of_bound_frames(self):
        self.assertIsNone(parse_frame('C,not-a-sequence,0,0'))
        self.assertIsNone(parse_frame('C,9,nan,0'))
        self.assertIsNone(parse_frame('C,10,0.26,0'))
        self.assertIsNone(parse_frame('C,11,0,0.31'))


if __name__ == '__main__':
    unittest.main()
