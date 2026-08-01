import tempfile
import unittest
from pathlib import Path

from handler import (
    InputError,
    OutputTooLargeError,
    encode_video,
    handle_job,
    run_generation,
    validate_input,
)


class ValidateInputTests(unittest.TestCase):
    def test_accepts_a_nonempty_prompt(self) -> None:
        self.assertEqual(
            validate_input({"prompt": "A red kite above a quiet beach"}),
            {"prompt": "A red kite above a quiet beach"},
        )

    def test_rejects_a_blank_prompt(self) -> None:
        with self.assertRaisesRegex(InputError, "prompt must be a non-empty string"):
            validate_input({"prompt": "  "})


class EncodeVideoTests(unittest.TestCase):
    def test_returns_a_data_url_for_a_small_mp4(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "result.mp4"
            video.write_bytes(b"mp4")

            self.assertEqual(
                encode_video(video),
                "data:video/mp4;base64,bXA0",
            )

    def test_rejects_video_larger_than_the_serverless_result_budget(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "result.mp4"
            video.write_bytes(b"x" * 7_500_001)

            with self.assertRaises(OutputTooLargeError):
                encode_video(video)


class RunGenerationTests(unittest.TestCase):
    def test_returns_wangp_error_when_generation_fails(self) -> None:
        class Result:
            success = False
            generated_files: list[str] = []
            errors = ["model weights unavailable"]

        class Job:
            def result(self) -> Result:
                return Result()

        class Session:
            def get_default_settings(self, model_type: str) -> dict[str, object]:
                return {"model_type": model_type}

            def submit_task(self, settings: dict[str, object]) -> Job:
                return Job()

        with self.assertRaisesRegex(RuntimeError, "WanGP failed: model weights unavailable"):
            run_generation({"prompt": "A paper boat in a puddle"}, Session())

    def test_returns_the_generated_video_from_wangp(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "result.mp4"
            video.write_bytes(b"mp4")

            class Result:
                success = True
                generated_files = [str(video)]

            class Job:
                def result(self) -> Result:
                    return Result()

            class Session:
                def get_default_settings(self, model_type: str) -> dict[str, object]:
                    self.assertEqual(model_type, "t2v_1.3B")
                    return {"model_type": model_type}

                def submit_task(self, settings: dict[str, object]) -> Job:
                    self.assertEqual(settings["prompt"], "A paper boat in a puddle")
                    self.assertEqual(settings["resolution"], "832x480")
                    self.assertEqual(settings["video_length"], 17)
                    return Job()

                def assertEqual(self, left: object, right: object) -> None:
                    if left != right:
                        raise AssertionError(f"{left!r} != {right!r}")

            self.assertEqual(
                run_generation({"prompt": "A paper boat in a puddle"}, Session()),
                {"video": "data:video/mp4;base64,bXA0"},
            )


class HandleJobTests(unittest.TestCase):
    def test_returns_an_error_for_an_invalid_runpod_payload(self) -> None:
        self.assertEqual(
            handle_job({"input": {"prompt": ""}}, object()),
            {"error": "prompt must be a non-empty string"},
        )


if __name__ == "__main__":
    unittest.main()
