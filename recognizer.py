class GestureRecognizer:

    def __init__(self):

        self.tipIds = [4, 8, 12, 16, 20]

    def fingersUp(self, lmList):

        fingers = []

        if len(lmList) == 0:
            return fingers

        # Thumb
        if lmList[self.tipIds[0]][1] > lmList[self.tipIds[0]-1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # Other Fingers
        for id in range(1, 5):

            if lmList[self.tipIds[id]][2] < lmList[self.tipIds[id]-2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def detectGesture(self, fingers):

        if fingers == [0, 1, 0, 0, 0]:
            return "FORWARD"

        elif fingers == [0, 1, 1, 0, 0]:
            return "BACKWARD"

        elif fingers == [1, 0, 0, 0, 0]:
            return "JUMP"

        elif fingers == [0, 0, 0, 0, 0]:
            return "ATTACK"

        elif fingers == [1, 1, 1, 1, 1]:
            return "PAUSE"

        else:
            return "NONE"