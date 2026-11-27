import cv2
from pathlib import Path
from datetime import datetime
import os
import time


def take_picture(outdir: Path = Path("captures")) -> Path:
    """Capture a USB-camera image and return the saved JPEG path.
    Requires a Windows DirectShow camera; relative outdir paths use this
    module's directory.
    """
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), outdir)
    outdir = Path(outdir)
    outdir.mkdir(exist_ok=True)

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not camera.isOpened():
        camera.release()
        raise RuntimeError("Could not open USB camera")

    try:
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        time.sleep(5)
        ok, frame = camera.read()

        if not ok or frame is None or frame.size == 0:
            raise ValueError("Camera failed to provide a valid frame")

        time.sleep(0.1)
        if frame is None:
            raise RuntimeError("Camera failed to provide a valid frame")

        outfile = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S-%f.jpg"
        )
        outpath = outdir / outfile
        if not cv2.imwrite(str(outpath), frame):
            raise RuntimeError("Could not save image correctly")
        return outpath
    finally:
        camera.release()
