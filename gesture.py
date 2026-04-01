import cv2
import mediapipe as mp
import numpy as np
import time
import random
import os
from pygame import mixer

# --- 1. CONFIGURATION & ASSETS ---
WIDTH, HEIGHT = 800, 600
LIVES = 3
SCORE = 0

mixer.init()
def load_sfx(file):
    try:
        return mixer.Sound(file)
    except:
        print(f"⚠️ Warning: Audio {file} tidak ditemukan!")
        return None

sfx_slice = load_sfx("suara_tebas.mp3")
sfx_bomb = load_sfx("suara_bom.mp3")

def load_img(file, w, h):
    try:
        img = cv2.imread(file, cv2.IMREAD_UNCHANGED)
        if img is None: return None
        if img.shape[2] < 4:
            return None
        return cv2.resize(img, (w, h))
    except:
        return None

img_semangka = load_img("buah_semangka.png", 80, 80)
img_jeruk = load_img("buah_jeruk.png", 70, 70)
img_bom = load_img("buah_bom.png", 90, 90)

buah_types = [
    {"img": img_semangka, "score": 10, "type": "fruit"},
    {"img": img_jeruk, "score": 15, "type": "fruit"},
    {"img": img_bom, "score": -50, "type": "bomb"}
]

# --- 2. CLASS FRUIT LOGIC ---
class Fruit:
    def __init__(self):
        choice = random.choice([b for b in buah_types if b["img"] is not None])
        self.img = choice["img"]
        self.score_val = choice["score"]
        self.type = choice["type"]
        
        self.x = random.randint(100, WIDTH - 100)
        self.y = HEIGHT + 50
        self.speed_x = random.randint(-4, 4)
        
        # UPGRADE: Lompatan lebih tinggi (Angka lebih negatif = lebih tinggi)
        self.speed_y = random.randint(-25, -20) 
        self.grav = 0.50 # Gravitasi sedikit lebih ringan agar melayang lama
        
        self.sliced = False
        self.active = True

    def update(self):
        self.x += self.speed_x
        self.speed_y += self.grav
        self.y += self.speed_y
        
        if self.y > HEIGHT + 100:
            self.active = False
            return True 
        return False

    def draw(self, frame):
        if self.active and self.img is not None and not self.sliced:
            h_img, w_img = self.img.shape[:2]
            y1, y2 = int(self.y - h_img/2), int(self.y + h_img/2)
            x1, x2 = int(self.x - w_img/2), int(self.x + w_img/2)

            y1_f, y2_f = max(0, y1), min(HEIGHT, y2)
            x1_f, x2_f = max(0, x1), min(WIDTH, x2)

            if y2_f > y1_f and x2_f > x1_f:
                y1_i, y2_i = y1_f - y1, y2_f - y1
                x1_i, x2_i = x1_f - x1, x2_f - x1
                
                img_crop = self.img[y1_i:y2_i, x1_i:x2_i]
                h_crop, w_crop = img_crop.shape[:2]
                
                # Safety check ROI
                if y1_f + h_crop <= HEIGHT and x1_f + w_crop <= WIDTH:
                    roi = frame[y1_f:y1_f+h_crop, x1_f:x1_f+w_crop]
                    overlay = img_crop[:, :, :3]
                    mask = img_crop[:, :, 3]
                    mask_inv = cv2.bitwise_not(mask)
                    
                    try:
                        img_bg = cv2.bitwise_and(roi, roi, mask=mask_inv)
                        img_fg = cv2.bitwise_and(overlay, overlay, mask=mask)
                        frame[y1_f:y1_f+h_crop, x1_f:x1_f+w_crop] = cv2.add(img_bg, img_fg)
                    except: pass

    def is_sliced(self, tx, ty):
        if self.active and not self.sliced and self.img is not None:
            h, w = self.img.shape[:2]
            if (self.x - w/2 < tx < self.x + w/2) and \
               (self.y - h/2 < ty < self.y + h/2):
                self.sliced = True
                return True
        return False

# --- 3. MEDIAPIPE SETUP ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, model_complexity=0, min_detection_confidence=0.8)

# --- 4. MAIN GAME LOOP ---
cap = cv2.VideoCapture(0)
cap.set(3, WIDTH)
cap.set(4, HEIGHT)

fruits = []
pTime = 0
game_over = False
window_name = "Fruit Gesture"

# Buat Window dulu agar property-nya bisa terbaca
cv2.namedWindow(window_name)

while True:
    if game_over:
        bg_over = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
        cv2.putText(bg_over, "GAME OVER", (WIDTH//2-180, HEIGHT//2), 
                    cv2.FONT_HERSHEY_DUPLEX, 2, (0, 0, 255), 3)
        cv2.putText(bg_over, f"SCORE: {SCORE}", (WIDTH//2-80, HEIGHT//2+80), 
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)
        cv2.putText(bg_over, "Press 'R' to Restart or 'Q' to Quit", (WIDTH//2-220, HEIGHT//2+140), 
                    cv2.FONT_HERSHEY_PLAIN, 1.2, (200, 200, 200), 1)
        
        cv2.imshow(window_name, bg_over)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('r'):
            SCORE, LIVES, game_over, fruits = 0, 3, False, []
        elif key == ord('q') or cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break
        continue

    success, img = cap.read()
    if not success: break
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    # Spawn Rate sedikit ditingkatkan
    if random.random() < 0.05 and len(fruits) < 5:
        fruits.append(Fruit())

    tip_x, tip_y = -1, -1
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            tip_x = int(handLms.landmark[8].x * WIDTH)
            tip_y = int(handLms.landmark[8].y * HEIGHT)
            cv2.circle(img, (tip_x, tip_y), 15, (0, 255, 255), -1)

    for fruit in fruits[:]:
        if fruit.update(): 
            # Jika kamu tidak ingin Game Over saat diam, hapus bagian nyawa berkurang di sini:
            if fruit.type == "fruit" and not fruit.sliced:
                # LIVES -= 1 # <--- Hapus/Komen baris ini kalau mau "Mode Santai"
                pass 
            fruits.remove(fruit)
            continue
        
        if tip_x != -1 and fruit.is_sliced(tip_x, tip_y):
            if fruit.type == "fruit":
                SCORE += fruit.score_val
                if sfx_slice: sfx_slice.play()
                cv2.line(img, (tip_x-50, tip_y-50), (tip_x+50, tip_y+50), (255, 255, 255), 10)
            else: # BOMB
                LIVES -= 1
                SCORE = max(0, SCORE - 50)
                if sfx_bomb: sfx_bomb.play()
                cv2.circle(img, (tip_x, tip_y), 120, (0, 0, 255), -1)
            fruits.remove(fruit)
        
        fruit.draw(img)

    if LIVES <= 0: game_over = True

    # --- HUD ---
    cTime = time.time()
    fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
    pTime = cTime
    
    cv2.rectangle(img, (0, 0), (230, 110), (0, 0, 0), -1)
    cv2.putText(img, f'FPS: {int(fps)}', (20, 35), cv2.FONT_HERSHEY_PLAIN, 1.8, (255, 0, 255), 2)
    cv2.putText(img, f'SCORE: {SCORE}', (20, 85), cv2.FONT_HERSHEY_PLAIN, 1.8, (0, 255, 0), 2)
    
    for i in range(3):
        color = (0, 0, 255) if i < LIVES else (60, 60, 60)
        cv2.putText(img, "X", (WIDTH-160 + (i*50), 55), cv2.FONT_HERSHEY_DUPLEX, 1.8, color, 3)

    cv2.imshow(window_name, img)
    # Cek tombol silang atau tekan 'q'
    if cv2.waitKey(1) & 0xFF == ord('q') or cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
        break

cap.release()
cv2.destroyAllWindows()