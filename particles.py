import random
import cv2


class Particle:

    def __init__(self,x,y,color):

        self.x=x
        self.y=y

        self.dx=random.randint(-6,6)
        self.dy=random.randint(-6,6)

        self.life=20

        self.color=color

    def update(self):

        self.x+=self.dx
        self.y+=self.dy

        self.dy+=0.4

        self.life-=1

    def draw(self,frame):

        if self.life>0:

            cv2.circle(frame,(int(self.x),int(self.y)),3,self.color,-1)