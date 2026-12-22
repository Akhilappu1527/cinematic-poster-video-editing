import unittest

from cinematic_poster_checker.cli import evaluate


def sample(width=1080, height=1920, fps="30/1", duration="12.0", audio=True):
    streams = [{"codec_type": "video", "width": width, "height": height,
                "avg_frame_rate": fps}]
    if audio:
        streams.append({"codec_type": "audio"})
    return {"streams": streams, "format": {"duration": duration}}


class EvaluateTests(unittest.TestCase):
    def test_good_export_passes(self):
        self.assertTrue(all(c.ok for c in evaluate(sample())))

    def test_low_resolution_fails(self):
        checks = evaluate(sample(width=540, height=960))
        self.assertFalse(checks[0].ok)

    def test_missing_audio_fails(self):
        checks = evaluate(sample(audio=False))
        self.assertFalse(checks[-1].ok)

    def test_no_video_stream(self):
        checks = evaluate({"streams": [], "format": {}})
        self.assertEqual(len(checks), 1)
        self.assertFalse(checks[0].ok)

    def test_long_duration_fails(self):
        checks = evaluate(sample(duration="90"))
        self.assertFalse([c for c in checks if c.name == "duration"][0].ok)


if __name__ == "__main__":
    unittest.main()
