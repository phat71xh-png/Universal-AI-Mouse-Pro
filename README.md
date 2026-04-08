# 🖱️ AI Mouse Pro: Universal Gesture Control

**AI Mouse Pro** is a cutting-edge Python application that transforms your hand gestures into mouse controls using AI and Computer Vision. 

This repository provides the **complete source code**. However, to ensure the best performance for your unique hand anatomy and environment, **you must record your own data and train your AI** (Zero-Data approach).

---

## 🌟 Key Features
- **Bilingual Interface**: Supporting both English and Vietnamese.
- **Zero-Data Start**: Record and train your own custom hand poses in minutes.
- **Precision Tracking**: Powered by MediaPipe and a professional Random Forest model.
- **Standalone Ready**: Includes scripts to package the project into a Windows `.exe`.

---

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Universal-AI-Mouse-Pro.git
   cd Universal-AI-Mouse-Pro
   ```

2. **Install dependencies:**
   Make sure you have Python 3.10+ installed.
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python ai_mouse_gui.py
   ```

---

## 🎓 Quick Start Guide (4 Steps)

Since this repository does not include pre-trained data (for privacy and accuracy), follow these steps:

1. **[1] CLEAN START**: Click **'CLEAR DATA'** in the Guide tab.
2. **[2] RECORD DATA**: Hold keys `0-6` while showing hand poses to the camera. Aim for ~1000 samples per gesture (takes ~30 secs).
3. **[3] TRAIN AI**: Click **'TRAIN AI BRAIN'**. The system will create your unique `gesture_model.pkl`.
4. **[4] CONTROL**: Switch to the **'CONTROL'** tab and enjoy your AI-powered mouse!

---

## 📄 License
This project is open-source and free for educational purposes. 

*Developed with ❤️ for Advanced Agentic Coding.*
