import os


class HighScoreManager:

    def __init__(self, filename="highscore.txt"):

        self.filename = filename
        self.highscore = self.load_highscore()

    def load_highscore(self):

        if not os.path.exists(self.filename):

            with open(self.filename, "w") as file:
                file.write("0")

            return 0

        try:

            with open(self.filename, "r") as file:
                return int(file.read())

        except:

            return 0

    def save_highscore(self, score):

        if score > self.highscore:

            self.highscore = score

            with open(self.filename, "w") as file:
                file.write(str(score))

    def get_highscore(self):

        return self.highscore