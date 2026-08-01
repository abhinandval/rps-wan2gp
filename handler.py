import base64
import os
import sys
from functools import cache
from pathlib import Path


MAX_VIDEO_BYTES = 7_500_000
MODEL_TYPE = "t2v_1.3B"


class InputError(ValueError):
    """Raised when a request is outside the proof-of-concept API."""


class OutputTooLargeError(ValueError):
    """Raised when a video cannot fit in a Serverless result."""


def validate_input(data: object) -> dict[str, str]:
    if not isinstance(data, dict):
        raise InputError("input must be an object")
    prompt = data.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise InputError("prompt must be a non-empty string")
    return {"prompt": prompt.strip()}


def encode_video(path: Path) -> str:
    if path.stat().st_size > MAX_VIDEO_BYTES:
        raise OutputTooLargeError("generated video exceeds the Serverless result budget")
    return "data:video/mp4;base64," + base64.b64encode(path.read_bytes()).decode()


def run_generation(data: object, session: object) -> dict[str, str]:
    request = validate_input(data)
    settings = session.get_default_settings(MODEL_TYPE)
    settings.update(
        prompt=request["prompt"],
        resolution="832x480",
        video_length=17,
        num_inference_steps=20,
    )
    result = session.submit_task(settings).result()
    if not result.success or not result.generated_files:
        errors = list(result.errors or [])
        raise RuntimeError(f"WanGP failed: {errors[0] if errors else 'no output file returned'}")
    return {"video": encode_video(Path(result.generated_files[0]))}


def handle_job(job: object, session: object) -> dict[str, str]:
    try:
        if not isinstance(job, dict):
            raise InputError("job must be an object")
        return run_generation(job.get("input"), session)
    except (InputError, OutputTooLargeError, RuntimeError) as error:
        return {"error": str(error)}


@cache
def get_session() -> object:
    root = Path(os.environ.get("WANGP_ROOT", "/opt/wan2gp"))
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from shared.api import init

    return init(root=root, output_dir=root / "outputs", cli_args=["--attention", "sdpa", "--profile", "4"])


def handler(job: object) -> dict[str, str]:
    try:
        return handle_job(job, get_session())
    except Exception as error:
        return {"error": str(error)}


if __name__ == "__main__":
    import runpod

    runpod.serverless.start({"handler": handler})
