import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from cinematic_poster_checker import __version__
from cinematic_poster_checker.cli import evaluate, main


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


class MainTests(unittest.TestCase):
    def run_checker(self, *args, data=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        if data is None:
            data = sample()
        with patch("cinematic_poster_checker.cli.probe", return_value=data), \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["synthetic.mp4", *args])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_version_prints_package_version_and_exits_without_probing(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("cinematic_poster_checker.cli.probe") as probe, \
                redirect_stdout(stdout), redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as raised:
                main(["--version"])
        self.assertEqual(raised.exception.code, 0)
        self.assertEqual(stdout.getvalue(), __version__ + "\n")
        self.assertEqual(stderr.getvalue(), "")
        probe.assert_not_called()

    def test_json_reports_typed_metrics_and_check_results(self):
        code, output, errors = self.run_checker("--json")
        self.assertEqual(code, 0)
        self.assertEqual(errors, "")
        report = json.loads(output)
        self.assertEqual(report["resolution"], {"width": 1080, "height": 1920})
        self.assertEqual(report["fps"], 30.0)
        self.assertEqual(report["duration"], 12.0)
        self.assertIs(report["audio_present"], True)
        self.assertIs(report["ok"], True)
        self.assertEqual(report["checks"], [c.__dict__ for c in evaluate(sample())])
        self.assertNotIn("loudness_lufs", report)
        self.assertNotIn("true_peak_db", report)
        self.assertNotIn("near_still_ratio", report)

    def test_json_reports_resolution_gate_at_custom_threshold(self):
        for width, expected in [(1920, 0), (1919, 1)]:
            with self.subTest(width=width):
                code, output, errors = self.run_checker(
                    "--json", "--min-width", "1920", data=sample(width=width, height=1080))
                self.assertEqual(code, expected)
                self.assertEqual(errors, "")
                report = json.loads(output)
                self.assertEqual(report["resolution"], {"width": width, "height": 1080})
                self.assertIs(report["ok"], expected == 0)
                results = {check["name"]: check["ok"] for check in report["checks"]}
                self.assertIs(results["resolution"], expected == 0)
                self.assertTrue(all(ok for name, ok in results.items() if name != "resolution"))

    def test_json_reports_optional_analysis_and_gate_failure(self):
        with patch("cinematic_poster_checker.cli.loudness", return_value=(-14.2, -1.5)), \
                patch("cinematic_poster_checker.cli.near_still_ratio", return_value=0.2):
            code, output, errors = self.run_checker("--json", "--loudness", "--motion")
        self.assertEqual(code, 1)
        self.assertEqual(errors, "")
        report = json.loads(output)
        self.assertEqual(report["loudness_lufs"], -14.2)
        self.assertEqual(report["true_peak_db"], -1.5)
        self.assertEqual(report["near_still_ratio"], 0.2)
        self.assertIs(report["ok"], False)
        self.assertEqual(report["checks"][-1]["name"], "near-still ratio")
        self.assertIs(report["checks"][-1]["ok"], False)

    def test_json_reports_missing_streams(self):
        code, output, errors = self.run_checker("--json", data=sample(audio=False))
        self.assertEqual(code, 1)
        self.assertEqual(errors, "")
        report = json.loads(output)
        self.assertIs(report["audio_present"], False)
        self.assertIs(report["ok"], False)

        code, output, errors = self.run_checker(
            "--json", data={"streams": [], "format": {}})
        self.assertEqual(code, 1)
        self.assertEqual(errors, "")
        report = json.loads(output)
        self.assertIsNone(report["resolution"])
        self.assertIsNone(report["fps"])
        self.assertIs(report["audio_present"], False)
        self.assertIs(report["ok"], False)

    def test_non_finite_analysis_is_valid_json(self):
        with patch("cinematic_poster_checker.cli.loudness",
                   return_value=(float("-inf"), float("-inf"))):
            code, output, errors = self.run_checker("--json", "--loudness")
        self.assertEqual(code, 1)
        self.assertEqual(errors, "")
        report = json.loads(output)
        self.assertIsNone(report["loudness_lufs"])
        self.assertIsNone(report["true_peak_db"])

    def test_default_text_output_is_unchanged(self):
        code, output, errors = self.run_checker()
        self.assertEqual(code, 0)
        self.assertEqual(errors, "")
        self.assertEqual(output, "\n".join([
            "PASS  resolution: 1080x1920 (long edge >= 1080px)",
            "PASS  frame rate: 30.00 fps (>= 24.0)",
            "PASS  duration: 12.00s (0 < duration <= 60.0s)",
            "PASS  audio stream: present",
            "",
        ]))

    def test_quiet_pass_prints_nothing_and_exits_zero(self):
        code, output, errors = self.run_checker("--quiet")
        self.assertEqual(code, 0)
        self.assertEqual(output, "")
        self.assertEqual(errors, "")

    def test_quiet_failure_prints_nothing_and_exits_one(self):
        code, output, errors = self.run_checker(
            "--quiet", data=sample(audio=False))
        self.assertEqual(code, 1)
        self.assertEqual(output, "")
        self.assertEqual(errors, "")

    def test_quiet_suppresses_json_output_too(self):
        code, output, errors = self.run_checker("--quiet", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(output, "")
        self.assertEqual(errors, "")

    def test_quiet_probe_error_still_uses_stderr_and_exit_code_two(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("cinematic_poster_checker.cli.probe", side_effect=RuntimeError("no probe")), \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["synthetic.mp4", "--quiet"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "error: no probe\n")

    def test_quiet_optional_gates_pass_prints_nothing_and_exits_zero(self):
        with patch("cinematic_poster_checker.cli.loudness",
                   return_value=(-14.2, -1.5)), \
                patch("cinematic_poster_checker.cli.near_still_ratio",
                      return_value=0.1):
            code, output, errors = self.run_checker(
                "--quiet", "--loudness", "--motion")
        self.assertEqual(code, 0)
        self.assertEqual(output, "")
        self.assertEqual(errors, "")

    def test_quiet_optional_gate_failure_prints_nothing_and_exits_one(self):
        with patch("cinematic_poster_checker.cli.loudness",
                   return_value=(-20.0, -0.5)):
            code, output, errors = self.run_checker("--quiet", "--loudness")
        self.assertEqual(code, 1)
        self.assertEqual(output, "")
        self.assertEqual(errors, "")

    def test_quiet_analysis_error_still_uses_stderr_and_exit_code_two(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("cinematic_poster_checker.cli.probe",
                   return_value=sample()), \
                patch("cinematic_poster_checker.cli.loudness",
                      side_effect=RuntimeError("no loudness result")), \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["synthetic.mp4", "--quiet", "--loudness"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "error: no loudness result\n")

    def test_probe_error_still_uses_stderr_and_exit_code_two(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("cinematic_poster_checker.cli.probe", side_effect=RuntimeError("no probe")), \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["synthetic.mp4", "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "error: no probe\n")


if __name__ == "__main__":
    unittest.main()
