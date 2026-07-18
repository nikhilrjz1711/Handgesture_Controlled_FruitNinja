import cv2


class GameUI:

    def draw(self, frame, scoreboard, highscore, level):

        # Score
        cv2.putText(
            frame,
            f"Score : {scoreboard.score}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255,255,255),
            2
        )

        # High Score
        cv2.putText(
            frame,
            f"High Score : {highscore}",
            (20,75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2
        )

        # Level
        cv2.putText(
            frame,
            f"Level : {level}",
            (20,110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,0),
            2
        )

        # Hearts
        x = 1050

        for i in range(scoreboard.lives):

            cv2.putText(
                frame,
                "❤",
                (x,40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,0,255),
                3
            )

            x += 40