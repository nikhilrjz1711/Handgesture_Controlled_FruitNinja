import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import urllib.request
import os


class HandDetector:

    def __init__(
        self,
        mode=False,
        maxHands=1,
        detectionCon=0.6,
        trackCon=0.5
    ):
        # We need a model file. We will store it in the same directory as this file.
        model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
        
        # Download if it doesn't exist
        if not os.path.exists(model_path):
            print("Downloading Hand Landmarker model...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            urllib.request.urlretrieve(url, model_path)
            print("Download completed!")
            
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=maxHands,
            min_hand_detection_confidence=detectionCon,
            min_hand_presence_confidence=trackCon
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.results = None

    def findHands(self, img, draw=False):
        # MediaPipe Tasks API expects mp.Image object
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
        
        self.results = self.detector.detect(mp_image)
        
        if draw and self.results.hand_landmarks:
            for hand_landmarks in self.results.hand_landmarks:
                h, w, _ = img.shape
                # Draw circles at each landmark
                for lm in hand_landmarks:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(img, (cx, cy), 5, (255, 0, 255), -1)
                # Draw lines between connections
                connections = [
                    (0, 1), (1, 2), (2, 3), (3, 4),
                    (0, 5), (5, 6), (6, 7), (7, 8),
                    (5, 9), (9, 10), (10, 11), (11, 12),
                    (9, 13), (13, 14), (14, 15), (15, 16),
                    (13, 17), (17, 18), (18, 19), (19, 20),
                    (0, 17)
                ]
                for p1, p2 in connections:
                    lm1 = hand_landmarks[p1]
                    lm2 = hand_landmarks[p2]
                    pt1 = (int(lm1.x * w), int(lm1.y * h))
                    pt2 = (int(lm2.x * w), int(lm2.y * h))
                    cv2.line(img, pt1, pt2, (0, 255, 0), 2)
                    
        return img

    def findPosition(self, img, handNo=0):
        lmList = []
        if self.results and self.results.hand_landmarks and len(self.results.hand_landmarks) > handNo:
            myHand = self.results.hand_landmarks[handNo]
            h, w, _ = img.shape
            for idx, lm in enumerate(myHand):
                cx = int(lm.x * w)
                cy = int(lm.y * h)
                lmList.append([idx, cx, cy])
        return lmList