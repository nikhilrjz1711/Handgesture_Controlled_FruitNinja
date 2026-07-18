import cv2


class StartMenu:

    def show(self, frame):

        cv2.putText(
            frame,
            "VIRTUAL FRUIT NINJA",
            (260, 220),
            cv2.FONT_HERSHEY_DUPLEX,
            2,
            (255, 255, 255),
            3
        )

        cv2.putText(
            frame,
            "Slice Fruits With Your Hand",
            (340, 300),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "Press SPACE To Start",
            (390, 380),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )