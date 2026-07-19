import os
import cv2
import numpy as np
import wave
import math
import struct
import random

def make_dirs():
    dirs = [
        "game_assets/background",
        "game_assets/fruits",
        "game_assets/bomb",
        "game_assets/sounds"
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"Created directory: {d}")

def create_background():
    width, height = 1280, 720
    # Warm wood base color (BGR: 107, 154, 195)
    bg = np.zeros((height, width, 3), dtype=np.uint8)
    bg[:] = (107, 154, 195)
    
    # 1. Add wood grain (horizontal organic lines)
    import random
    random.seed(42) # Seed to keep it deterministic
    
    # Draw horizontal wood planks (slats)
    slat_w = 213 # 6 slats across 1280px
    for i in range(1, 6):
        x = i * slat_w
        # Slat shadow line
        cv2.line(bg, (x, 0), (x, height), (75, 110, 150), 3, cv2.LINE_AA)
        # Slat highlight line
        cv2.line(bg, (x+2, 0), (x+2, height), (135, 185, 225), 1, cv2.LINE_AA)
        
    # Draw organic wood grain lines
    for _ in range(160):
        y = random.randint(0, height)
        h_grain = random.randint(1, 3)
        color = (random.randint(85, 95), random.randint(125, 135), random.randint(165, 175))
        # Draw curved/wavy grain lines using sine waves
        pts = []
        for x in range(0, width + 100, 100):
            wave_y = y + int(12 * math.sin(x * 0.005 + y))
            pts.append([x, wave_y])
        pts = np.array(pts, dtype=np.int32)
        cv2.polylines(bg, [pts], False, color, h_grain, cv2.LINE_AA)
        
    # Add a few wood knots
    for _ in range(4):
        kx = random.randint(100, width - 100)
        ky = random.randint(100, height - 100)
        for r in range(10, 50, 8):
            cv2.ellipse(bg, (kx, ky), (r, r // 2), 15, 0, 360, (80, 120, 160), 1, cv2.LINE_AA)
            
    # 2. Draw oriental waves in the center/background (using stylized circles/arcs)
    wave_color = (85, 130, 170)
    for cx, cy in [(200, 550), (450, 600), (700, 580), (950, 620), (1200, 560)]:
        for r in range(80, 240, 25):
            cv2.circle(bg, (cx, cy), r, wave_color, 2, cv2.LINE_AA)
            
    # 3. Add sword slash marks (greyish dark lines)
    slashes = [
        ((150, 100), (450, 400)),
        ((1100, 200), (850, 500)),
        ((300, 550), (600, 250)),
        ((800, 100), (1050, 350))
    ]
    for p1, p2 in slashes:
        # Dark slash cut
        cv2.line(bg, p1, p2, (60, 90, 120), 2, cv2.LINE_AA)
        # Sidelight on the cut to make it look carved/engraved into wood
        p1_light = (p1[0] + 1, p1[1] + 1)
        p2_light = (p2[0] + 1, p2[1] + 1)
        cv2.line(bg, p1_light, p2_light, (125, 175, 215), 1, cv2.LINE_AA)
        
    path = "game_assets/background/background_plain.png"
    cv2.imwrite(path, bg)
    print(f"Generated classic wood background: {path}")

def create_apple():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    
    # Left lobe
    cv2.circle(img, (34, 44), 19, (35, 35, 220, 255), -1, cv2.LINE_AA)
    # Right lobe
    cv2.circle(img, (46, 44), 19, (35, 35, 220, 255), -1, cv2.LINE_AA)
    # Bottom indent
    cv2.circle(img, (40, 52), 17, (35, 35, 220, 255), -1, cv2.LINE_AA)
    
    # White shiny highlight
    cv2.circle(img, (28, 36), 6, (120, 120, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (28, 36), 2, (255, 255, 255, 255), -1, cv2.LINE_AA)
    
    # Brown Stem
    pts = np.array([[40, 28], [39, 22], [36, 16]], dtype=np.int32)
    cv2.polylines(img, [pts], False, (20, 45, 80, 255), 3, cv2.LINE_AA)
    
    # Green Leaf
    cv2.ellipse(img, (44, 18), (7, 4), -30, 0, 360, (40, 180, 40, 255), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/apple.png"
    cv2.imwrite(path, img)
    print(f"Generated apple: {path}")

def create_banana():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    
    banana_mask = np.zeros((80, 80), dtype=np.uint8)
    cv2.ellipse(banana_mask, (35, 45), (32, 22), 25, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(banana_mask, (42, 39), (32, 22), 25, 0, 360, 0, -1, cv2.LINE_AA)
    
    img[banana_mask > 0] = (25, 225, 245, 255) # Yellow
    
    # Brown tips at ends
    cv2.circle(img, (13, 62), 4, (15, 65, 95, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (58, 24), 3, (15, 65, 95, 255), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/banana.png"
    cv2.imwrite(path, img)
    print(f"Generated banana: {path}")

def create_orange():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    
    # Orange circle
    cv2.circle(img, (40, 40), 24, (25, 125, 245, 255), -1, cv2.LINE_AA)
    
    # Segment circles
    cv2.circle(img, (40, 40), 20, (55, 165, 255, 255), 1, cv2.LINE_AA)
    # Radial segment lines
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x2 = int(40 + 20 * math.cos(rad))
        y2 = int(40 + 20 * math.sin(rad))
        cv2.line(img, (40, 40), (x2, y2), (255, 255, 255, 120), 1, cv2.LINE_AA)
        
    # Small green leaf
    cv2.ellipse(img, (40, 14), (6, 3), 15, 0, 360, (35, 155, 35, 255), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/orange.png"
    cv2.imwrite(path, img)
    print(f"Generated orange: {path}")

def create_watermelon():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    
    # Green rind (semi-circle)
    cv2.ellipse(img, (40, 35), (28, 28), 0, 0, 180, (45, 155, 45, 255), -1, cv2.LINE_AA)
    # Inner light green/white rim
    cv2.ellipse(img, (40, 35), (25, 25), 0, 0, 180, (205, 255, 205, 255), -1, cv2.LINE_AA)
    # Red pulp
    cv2.ellipse(img, (40, 35), (22, 22), 0, 0, 180, (55, 55, 245, 255), -1, cv2.LINE_AA)
    
    # Black seeds
    seeds = [(28, 42), (35, 48), (45, 48), (52, 42), (40, 43)]
    for sx, sy in seeds:
        cv2.circle(img, (sx, sy), 2, (15, 15, 15, 255), -1, cv2.LINE_AA)
        
    path = "game_assets/fruits/watermelon.png"
    cv2.imwrite(path, img)
    print(f"Generated watermelon: {path}")

def create_bomb():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    
    # Black body
    cv2.circle(img, (40, 45), 22, (25, 25, 25, 255), -1, cv2.LINE_AA)
    
    # Fuse
    pts = np.array([[40, 23], [43, 17], [48, 12]], dtype=np.int32)
    cv2.polylines(img, [pts], False, (105, 105, 105, 255), 2, cv2.LINE_AA)
    
    # Spark
    cv2.circle(img, (48, 12), 6, (25, 185, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (48, 12), 3, (105, 255, 255, 255), -1, cv2.LINE_AA)
    
    # Shiny gloss reflection
    cv2.ellipse(img, (32, 37), (6, 3), -30, 0, 360, (255, 255, 255, 190), -1, cv2.LINE_AA)
    
    path = "game_assets/bomb/bomb.png"
    cv2.imwrite(path, img)
    print(f"Generated bomb: {path}")

def create_apple_green():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    cv2.circle(img, (34, 44), 19, (55, 195, 80, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (46, 44), 19, (55, 195, 80, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 52), 17, (55, 195, 80, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (28, 36), 6, (140, 235, 160, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (28, 36), 2, (255, 255, 255, 255), -1, cv2.LINE_AA)
    pts = np.array([[40, 28], [39, 22], [36, 16]], dtype=np.int32)
    cv2.polylines(img, [pts], False, (20, 45, 80, 255), 3, cv2.LINE_AA)
    cv2.ellipse(img, (44, 18), (7, 4), -30, 0, 360, (40, 180, 40, 255), -1, cv2.LINE_AA)
    path = "game_assets/fruits/apple_green.png"
    cv2.imwrite(path, img)
    print(f"Generated green apple: {path}")

def create_pineapple():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    cv2.ellipse(img, (40, 20), (5, 14), 0, 0, 360, (40, 155, 45, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (32, 23), (4, 12), -25, 0, 360, (35, 135, 40, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (48, 23), (4, 12), 25, 0, 360, (35, 135, 40, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (40, 49), (21, 26), 0, 0, 360, (35, 175, 240, 255), -1, cv2.LINE_AA)
    
    import random
    random.seed(123)
    for offset in range(-15, 20, 8):
        cv2.line(img, (20, 40 + offset), (60, 58 + offset), (20, 115, 185, 200), 2, cv2.LINE_AA)
        cv2.line(img, (60, 40 + offset), (20, 58 + offset), (20, 115, 185, 200), 2, cv2.LINE_AA)
        
    mask = np.zeros((80, 80), dtype=np.uint8)
    cv2.ellipse(mask, (40, 49), (21, 26), 0, 0, 360, 255, -1)
    for y in range(80):
        for x in range(80):
            if mask[y, x] == 0 and y > 30:
                img[y, x, 3] = 0
                
    path = "game_assets/fruits/pineapple.png"
    cv2.imwrite(path, img)
    print(f"Generated pineapple: {path}")

def create_strawberry():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    pts = np.array([[40, 68], [22, 42], [23, 28], [40, 34], [57, 28], [58, 42]], dtype=np.int32)
    cv2.fillPoly(img, [pts], (45, 45, 235, 255), cv2.LINE_AA)
    
    seeds = [(32, 40), (48, 40), (40, 44), (35, 48), (45, 48), (40, 54), (43, 60), (37, 60)]
    for sx, sy in seeds:
        cv2.circle(img, (sx, sy), 1, (115, 245, 255, 255), -1, cv2.LINE_AA)
        
    cv2.ellipse(img, (40, 28), (8, 4), 0, 0, 360, (40, 160, 45, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (33, 29), (6, 3), -20, 0, 360, (40, 160, 45, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (47, 29), (6, 3), 20, 0, 360, (40, 160, 45, 255), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/strawberry.png"
    cv2.imwrite(path, img)
    print(f"Generated strawberry: {path}")

def create_coconut():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    cv2.circle(img, (40, 40), 24, (35, 65, 95, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 40), 18, (245, 250, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 40), 12, (200, 215, 225, 255), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/coconut.png"
    cv2.imwrite(path, img)
    print(f"Generated coconut: {path}")

def create_kiwi():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    cv2.circle(img, (40, 40), 24, (45, 80, 115, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 40), 20, (65, 195, 120, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 40), 6, (200, 245, 210, 255), -1, cv2.LINE_AA)
    
    for angle in range(0, 360, 30):
        rad = math.radians(angle)
        sx = int(40 + 11 * math.cos(rad))
        sy = int(40 + 11 * math.sin(rad))
        cv2.circle(img, (sx, sy), 1, (20, 20, 20, 255), -1, cv2.LINE_AA)
        
    path = "game_assets/fruits/kiwi.png"
    cv2.imwrite(path, img)
    print(f"Generated kiwi: {path}")

def create_lemon():
    img = np.zeros((80, 80, 4), dtype=np.uint8)
    cv2.circle(img, (40, 40), 24, (35, 220, 245, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (40, 40), 20, (95, 240, 255, 255), -1, cv2.LINE_AA)
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x2 = int(40 + 20 * math.cos(rad))
        y2 = int(40 + 20 * math.sin(rad))
        cv2.line(img, (40, 40), (x2, y2), (255, 255, 255, 200), 1, cv2.LINE_AA)
    cv2.circle(img, (28, 28), 3, (255, 255, 255, 180), -1, cv2.LINE_AA)
    
    path = "game_assets/fruits/lemon.png"
    cv2.imwrite(path, img)
    print(f"Generated lemon: {path}")

def generate_audio_assets():
    def write_wav(filepath, sample_rate, data_generator, num_samples):
        with wave.open(filepath, 'w') as wav_file:
            wav_file.setparams((1, 2, sample_rate, num_samples, 'NONE', 'not compressed'))
            for i in range(num_samples):
                value = data_generator(i)
                data = struct.pack('<h', value)
                wav_file.writeframesraw(data)
        print(f"Generated audio: {filepath}")

    # 1. Slice sound
    sr = 44100
    slice_samples = int(sr * 0.18)
    def slice_gen(i):
        t = i / sr
        freq = 300 + 1500 * (t / 0.18)
        env = math.sin(math.pi * (t / 0.18))
        return int(32767 * 0.35 * math.sin(2 * math.pi * freq * t) * env)

    write_wav("game_assets/sounds/slice.wav", sr, slice_gen, slice_samples)

    # 2. Explosion sound
    explosion_samples = int(sr * 0.45)
    def explosion_gen(i):
        t = i / sr
        noise = random.random() * 2.0 - 1.0
        bass_freq = 130 * (1.0 - t / 0.45)
        bass = math.sin(2 * math.pi * bass_freq * t)
        decay = math.exp(-7.0 * t)
        val = 0.65 * noise + 0.35 * bass
        return int(32767 * 0.45 * val * decay)

    write_wav("game_assets/sounds/explosion.wav", sr, explosion_gen, explosion_samples)

    # 3. Background Music (4 seconds loop)
    bg_samples = int(sr * 4.0)
    melody = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 261.63, 196.00]
    note_dur = 0.5
    
    def bg_gen(i):
        t = i / sr
        note_idx = int(t / note_dur) % len(melody)
        freq = melody[note_idx]
        note_t = t % note_dur
        decay = math.exp(-3.5 * note_t)
        val = 0.7 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * (2 * freq) * t)
        return int(32767 * 0.12 * val * decay)

    write_wav("game_assets/sounds/bgmusic.wav", sr, bg_gen, bg_samples)

if __name__ == "__main__":
    make_dirs()
    create_background()
    create_apple()
    create_banana()
    create_orange()
    create_watermelon()
    create_apple_green()
    create_pineapple()
    create_strawberry()
    create_coconut()
    create_kiwi()
    create_lemon()
    create_bomb()
    generate_audio_assets()
    print("All assets generated successfully!")
