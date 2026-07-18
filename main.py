import cv2

from gestures.detector import HandDetector
from utils.fps import FPS

from game.sound import SoundManager
from game.game_engine import GameEngine
from game.score import ScoreBoard


def main():

    width = 1280
    height = 720

    cap = cv2.VideoCapture(0)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    # Create resizable window that scales to fit screen when maximized
    cv2.namedWindow("Virtual Fruit Ninja", cv2.WINDOW_NORMAL)

    # Load Background
    background = cv2.imread("game_assets/background/background_plain.png")

    if background is None:
        raise FileNotFoundError(
            "Background image not found! Check game_assets/background/background_plain.png"
        )

    background = cv2.resize(background, (width, height))

    # Hand Detector
    detector = HandDetector()

    # FPS Counter
    fpsCounter = FPS()

    # Game
    game = GameEngine(width, height)

    # Score
    scoreboard = ScoreBoard()

    # Sounds
    sound = SoundManager()
    sound.play_music()

    while True:

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        # Detect Hand
        frame = detector.findHands(frame)
        lmList = detector.findPosition(frame)

        # Draw everything on background
        game_frame = background.copy()

        finger = None

        if len(lmList) != 0:

            finger = (lmList[8][1], lmList[8][2])

            # Glow Cursor
            cv2.circle(game_frame, finger, 18, (255, 120, 255), 2, cv2.LINE_AA)
            cv2.circle(game_frame, finger, 10, (255, 0, 255), -1, cv2.LINE_AA)
            cv2.circle(game_frame, finger, 4, (255, 255, 255), -1, cv2.LINE_AA)

        # ---------------- GAME ----------------

        if not scoreboard.game_over():

            game.spawn_objects()

            game.update()

            game.check_collisions(
                finger,
                scoreboard,
                sound
            )

        # Draw Fruits & Bombs
        game.draw(game_frame)

        # Draw Score
        scoreboard.draw(game_frame)

        # FPS
        fps = fpsCounter.calculateFPS()

        cv2.putText(
            game_frame,
            f"FPS : {fps}",
            (1080, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2
        )

        cv2.putText(
            game_frame,
            "Move your INDEX finger to slice fruits",
            (300, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.imshow(
            "Virtual Fruit Ninja",
            game_frame
        )

        key = cv2.waitKey(1) & 0xFF

        # Quit
        if key == ord("q"):
            break

        # Restart
        if key == ord("r"):

            if scoreboard.game_over():

                scoreboard = ScoreBoard()
                game = GameEngine(width, height)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()