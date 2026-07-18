import pygame


class SoundManager:

    def __init__(self):

        pygame.mixer.init()

        self.slice = pygame.mixer.Sound("game_assets/sounds/slice.wav")
        self.explosion = pygame.mixer.Sound("game_assets/sounds/explosion.wav")

        pygame.mixer.music.load("game_assets/sounds/bgmusic.wav")
        pygame.mixer.music.set_volume(0.4)

    def play_music(self):
        pygame.mixer.music.play(-1)

    def play_slice(self):
        self.slice.play()

    def play_explosion(self):
        self.explosion.play()