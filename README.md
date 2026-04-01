# 🍎 Fruit Gesture: AI-Powered Fruit Ninja Clone

Project **Fruit Gesture** adalah game interaktif berbasis *Computer Vision* yang terinspirasi dari game populer "Fruit Ninja". Game ini menggunakan kamera laptop untuk mendeteksi gerakan jari pengguna secara real-time sebagai pengganti mouse atau touch screen.



## 🚀 Fitur Utama
- **Hand Tracking Real-time:** Menggunakan library MediaPipe untuk mendeteksi 21 titik koordinat tangan dengan latensi rendah.
- **Gesture Slicing:** Menggunakan ujung jari telunjuk (Landmark 8) sebagai "pedang" untuk membelah buah.
- **Physics Engine Sederhana:** Simulasi gravitasi dan gerak parabola pada buah yang muncul di layar.
- **Alpha Blending:** Teknik penggabungan gambar PNG transparan (RGBA) ke dalam frame video tanpa merusak background.
- **Dynamic Clipping:** Menangani error *out-of-bounds* pada OpenCV saat objek berada di pinggir frame layar.
- **Sound Effects (SFX):** Integrasi suara tebasan dan ledakan bom menggunakan Pygame Mixer.

## 🛠️ Tech Stack
- **Python 3.12.10**
- **OpenCV:** Untuk pemrosesan gambar dan rendering GUI.
- **MediaPipe:** Untuk ekstraksi landmark tangan berbasis AI.
- **Pygame Mixer:** Untuk manajemen audio.
- **NumPy:** Untuk manipulasi array koordinat dan masking.

## 📁 Struktur Aset
Pastikan file berikut berada di folder yang sama dengan `gesture.py`:
- 🍉 `buah_semangka.png` (PNG 32-bit Transparan)
- 🍊 `buah_jeruk.png` (PNG 32-bit Transparan)
- 💣 `buah_bom.png` (PNG 32-bit Transparan)
- 🔊 `suara_tebas.mp3`
- 🔊 `suara_bom.mp3`

## ⚙️ Cara Instalasi
Ketik perintah berikut di terminal (VS Code) kamu:
```powershell
pip install opencv-python mediapipe pygame numpy
