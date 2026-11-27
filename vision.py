import numpy as np
import numpy.typing as npt
import cv2
from pathlib import Path
from scipy.ndimage import center_of_mass, find_objects, label, sum as ndi_sum
import matplotlib.pyplot as plt


def restrict_visual_field(
    rgb_img: npt.NDArray[np.uint8],
    anchor_size: int = 1000
) -> npt.NDArray[np.uint8]:
    """Crop to the detected gel field; requires a visible calibration region.
    anchor_size is the minimum accepted region area in pixels.
    """
    hsv = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2HSV)
    orange_mask = cv2.inRange(
        hsv,                      # hardcoded:
        np.array([115, 35, 105]), # lower hue-sat-vals for blue detection
        np.array([132, 200, 145]) # upper hsvs for blue detection
    ) > 0

    labels, n = label(orange_mask) # denoise
    sizes = ndi_sum(orange_mask, labels, index=np.arange(1, n+1))
    mask = np.isin(labels, np.where(sizes >= anchor_size)[0] + 1)

    ys, xs = np.where(mask)
    cropped = rgb_img[
        ys.min():ys.max()+1,
        xs.min():xs.max()+1
    ]

    return cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB) # RGB return

def find_blue_coords(
    rgb_img: npt.NDArray[np.uint8],
    spot_size: int = 500
) -> npt.NDArray[np.float64]:
    """Return blue-spot centers as (y, x) pixels and their boolean mask.
    Expects RGB input; spot_size is the minimum spot area in pixels.
    """
    hsv = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2HSV)
    blue_mask = cv2.inRange(
        hsv,
        np.array([110, 150, 90]),
        np.array([125, 255, 180])
    ) > 0

    labels, n = label(blue_mask)
    sizes = ndi_sum(blue_mask, labels, index=np.arange(1, n+1))
    spot_mask = np.isin(labels, np.where(sizes >= spot_size)[0] + 1)
    labels, n = label(spot_mask) # recompute labels from denoised spots

    centroids = center_of_mass(
        spot_mask,
        labels,
        index=np.arange(1, n+1)
    )
    return np.asarray(centroids, dtype=np.float64).reshape(-1, 2), spot_mask

def find_blue_bboxes(
    rgb_img: npt.NDArray[np.uint8],
    spot_size: int = 500,
    minimum_width: float = 150,
    minimum_height: float = 100
) -> npt.NDArray[np.float64]:
    """Return (cy, cx, h/2, w/2), enforcing minimum full sizes in pixels.

    Expansion preserves each box's center and may extend beyond the image.
    """
    if not (
        np.isfinite([minimum_width, minimum_height]).all() and
        min(minimum_width, minimum_height) >= 0
    ):
        raise ValueError(
            "minimum_width and minimum_height must be finite and nonnegative"
        )

    _, spot_mask = find_blue_coords(rgb_img, spot_size)
    labels, _ = label(spot_mask)

    boxes = []
    for region in find_objects(labels):
        if region is None:
            continue
        ys, xs = region
        height = max(ys.stop - ys.start, minimum_height)
        width = max(xs.stop - xs.start, minimum_width)
        center_y = (ys.start + ys.stop - 1) / 2
        center_x = (xs.start + xs.stop - 1) / 2
        boxes.append((center_y, center_x, height / 2, width / 2))

    return np.asarray(boxes, dtype=np.float64).reshape(-1, 4)

def convert_mm(
    arr_in: npt.NDArray[np.float64],
    mm_per_px_y: float,
    mm_per_px_x: float
) -> npt.NDArray[np.float64]:
    """Convert (y, x) pixel coordinates to millimeters, rounded to 0.1 mm."""
    return np.round(arr_in * np.array([mm_per_px_y, mm_per_px_x]), 1)

def center(
    arr_in: npt.NDArray[np.float64],
    center_x: float = 68.6, # hardcoded from empirical gel box measurement
    center_y: float = 47.8  # ditto ^
) -> npt.NDArray[np.float64]:
    """Express (y, x) millimeter coordinates relative to the gel box center.
    Override the default center for a different calibration.
    """
    return np.round(arr_in - np.array([center_y, center_x]), 1)

def show_vision(
    original: npt.NDArray[np.uint8],  # BGR
    cropped: npt.NDArray[np.uint8],   # RGB
    mask: npt.NDArray[np.bool_],      # Blue spot mask
    bboxes: npt.NDArray[np.float64]   # (cy, cx, h/2, w/2) in pixels
) -> None:
    # Overlay detected spots in red
    """Display the original image, cropped field, and detected spots/boxes.
    Uses an interactive plot; close the window to resume execution.
    """
    overlay = cropped.copy()
    overlay[mask] = [255, 0, 0]
    overlay = cv2.addWeighted(cropped, 0.6, overlay, 0.4, 0)

    fig, axs = plt.subplots(1, 3, figsize=(18, 6))

    axs[0].imshow(cv2.cvtColor(original, cv2.COLOR_BGR2RGB))
    axs[0].set_title("Original")
    axs[1].imshow(cropped)
    axs[1].set_title("Cropped")
    axs[2].imshow(overlay)
    for cy, cx, half_h, half_w in bboxes:
        axs[2].add_patch(plt.Rectangle(
            (cx - half_w, cy - half_h), 2 * half_w, 2 * half_h,
            fill=False, edgecolor="lime"
        ))
    axs[2].set_title("Detected Blue Spots")

    for ax in axs:
        ax.axis("off")

    plt.tight_layout()
    plt.show()

def bbox_detect(
    infile: Path,
    field_h: float = 95.5,
    field_w: float = 137.1,
    verbose: bool = True,
    minimum_width: float = 150,
    minimum_height: float = 100
) -> npt.NDArray[np.float64]:
    """Return (N, 4) boxes as (cy, cx, h/2, w/2) in millimeters.

    Centers are relative to the gel box center; minimum sizes are in pixels.
    """
    img: npt.NDArray[np.uint8] = cv2.imread(str(infile)) # BGR
    if img is None:
        raise ValueError("no image taken")
    cropped_img = restrict_visual_field(img) # RGB
    bboxes = find_blue_bboxes(
        cropped_img,
        minimum_width=minimum_width,
        minimum_height=minimum_height
    )
    if verbose:
        _, spot_mask = find_blue_coords(cropped_img)
        show_vision(img, cropped_img, spot_mask, bboxes)

    px_h, px_w = cropped_img.shape[:2]
    scale = np.array([field_h / px_h, field_w / px_w] * 2)
    boxes_mm = np.round(bboxes * scale, 1)
    boxes_mm[:, :2] = center(boxes_mm[:, :2])
    return boxes_mm
