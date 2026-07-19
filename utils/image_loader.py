import cv2
import numpy as np
import functools


def load_png(path, size=(80, 80)):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)

    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")

    img = cv2.resize(img, size)

    return img


@functools.lru_cache(maxsize=64)
def load_png_cached(path, size=(90, 90)):
    """Load and cache a PNG image (with alpha channel) at the given size."""
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")
    img = cv2.resize(img, size)
    return img


def rotate_image(img, angle_deg):
    """Rotate a BGRA image by angle_deg (degrees) around its center.
    Returns a new image of the same size with the rotated content.
    Transparent regions are filled with zeros (fully transparent).
    """
    h, w = img.shape[:2]
    cx, cy = w // 2, h // 2
    M = cv2.getRotationMatrix2D((cx, cy), -angle_deg, 1.0)  # negative = clockwise
    # Use BORDER_CONSTANT with 0 to keep transparent borders
    rotated = cv2.warpAffine(
        img, M, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0)
    )
    return rotated


def overlay(background, overlay_img, x, y):

    h, w = overlay_img.shape[:2]

    if x < 0 or y < 0:
        return

    if x + w > background.shape[1]:
        return

    if y + h > background.shape[0]:
        return

    if overlay_img.shape[2] == 4:

        alpha = overlay_img[:, :, 3] / 255.0

        for c in range(3):
            background[y:y+h, x:x+w, c] = (
                alpha * overlay_img[:, :, c] +
                (1 - alpha) * background[y:y+h, x:x+w, c]
            )

    else:
        background[y:y+h, x:x+w] = overlay_img


def overlay_rotated(background, img, cx, cy):
    """Overlay a pre-rotated image centred at (cx, cy) on background."""
    h, w = img.shape[:2]
    x = cx - w // 2
    y = cy - h // 2

    # Compute valid region (clamp to frame bounds)
    x0 = max(x, 0)
    y0 = max(y, 0)
    x1 = min(x + w, background.shape[1])
    y1 = min(y + h, background.shape[0])

    if x0 >= x1 or y0 >= y1:
        return

    # Corresponding region in the overlay image
    ix0 = x0 - x
    iy0 = y0 - y
    ix1 = ix0 + (x1 - x0)
    iy1 = iy0 + (y1 - y0)

    src = img[iy0:iy1, ix0:ix1]
    dst = background[y0:y1, x0:x1]

    if src.shape[2] == 4:
        alpha = src[:, :, 3:4] / 255.0
        dst[:] = (alpha * src[:, :, :3] + (1 - alpha) * dst).astype(np.uint8)
    else:
        dst[:] = src[:, :, :3]


def load_background(path, width, height):

    bg = cv2.imread(path)

    if bg is None:
        raise FileNotFoundError(f"Background not found: {path}")

    bg = cv2.resize(bg, (width, height))

    return bg