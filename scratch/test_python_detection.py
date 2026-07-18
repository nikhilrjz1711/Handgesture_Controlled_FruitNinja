import cv2
import time
from gestures.detector import HandDetector

def test_detector():
    print("Initializing HandDetector...")
    detector = HandDetector()
    
    print("Opening VideoCapture...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return
        
    print("Webcam opened successfully. Capturing 100 frames...")
    
    hands_detected = 0
    for i in range(100):
        success, frame = cap.read()
        if not success:
            print("Failed to read frame.")
            break
            
        frame = detector.findHands(frame)
        lmList = detector.findPosition(frame)
        
        if len(lmList) > 0:
            hands_detected += 1
            print(f"Frame {i}: Detected hand! Index finger tip: {lmList[8]}")
        else:
            if i % 10 == 0:
                print(f"Frame {i}: No hand detected.")
                
        time.sleep(0.05)
        
    cap.release()
    print(f"Finished. Hands detected in {hands_detected}/100 frames.")

if __name__ == "__main__":
    test_detector()
