import cv2
import numpy as np


def load_png(path, size=(80, 80)):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)

    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")

    img = cv2.resize(img, size)

    return img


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


def load_background(path, width, height):

    bg = cv2.imread(path)

    if bg is None:
        raise FileNotFoundError(f"Background not found: {path}")

    bg = cv2.resize(bg, (width, height))

    return bg