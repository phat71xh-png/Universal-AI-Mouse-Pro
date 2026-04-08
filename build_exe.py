import os
import subprocess
import sys

def build():
    print("--- AI MOUSE PRO - BUILD SYSTEM ---")
    
    # 1. Cài đặt PyInstaller nếu chưa có
    try:
        import PyInstaller
        print("[1] PyInstaller is already installed.")
    except ImportError:
        print("[1] Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # 2. Xây dựng lệnh PyInstaller
    # -D: Tạo thư mục (Onedir - Ổn định nhất)
    # -w: Không hiện cửa sổ đen (Windowed)
    # --noconfirm: Ghi đè mà không hỏi
    # --clean: Dọn dẹp rác khi build
    # --add-data: Đính kèm các file cần thiết
    
    # Lưu ý: Cú pháp add-data trên Windows dùng dấu ';'
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name", "AI_Mouse_Pro",
        "--add-data", "constants.py;.",
        "--add-data", "*.docx;.",
        "--add-data", "core;core",
        "--add-data", "train_model.py;.",
        "ai_mouse_gui.py"
    ]
    
    # 3. Thực thi đóng gói
    print(f"[2] Running: {' '.join(cmd)}")
    try:
        subprocess.check_call(cmd)
        print("\n" + "="*40)
        print("✅ BUILD SUCCESSFUL!")
        print(f"Your application is ready in: {os.path.join(os.getcwd(), 'dist', 'AI_Mouse_Pro')}")
        print("="*40)
    except Exception as e:
        print(f"\n❌ BUILD FAILED: {e}")

if __name__ == "__main__":
    build()
