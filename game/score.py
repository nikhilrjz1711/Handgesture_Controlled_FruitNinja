import cv2


class ScoreBoard:

    def __init__(self):

        self.score = 0
        self.lives = 3
        self.game_over_state = False

    def increase(self):

        if not self.game_over_state:
            self.score += 1

    def lose_life(self):

        if not self.game_over_state:

            self.lives -= 1

            if self.lives <= 0:
                self.lives = 0
                self.game_over_state = True

    def game_over(self):

        return self.game_over_state

    def draw(self, frame):

        # Score
        cv2.putText(
            frame,
            f"Score : {self.score}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # Lives
        cv2.putText(
            frame,
            f"Lives : {self.lives}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2
        )

        if self.game_over_state:

            # Dark overlay
            overlay = frame.copy()

            cv2.rectangle(
                overlay,
                (0, 0),
                (frame.shape[1], frame.shape[0]),
                (0, 0, 0),
                -1
            )

            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

            cv2.putText(
                frame,
                "GAME OVER",
                (370, 250),
                cv2.FONT_HERSHEY_DUPLEX,
                2,
                (0, 0, 255),
                4
            )

            cv2.putText(
                frame,
                f"Final Score : {self.score}",
                (420, 330),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Press R to Restart",
                (390, 390),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Press Q to Quit",
                (420, 430),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 255),
                2
            )