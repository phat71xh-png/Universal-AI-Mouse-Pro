import pyautogui

# --- SYSTEM SETTINGS ---
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

# --- UI CONSTANTS ---
BG_COLOR = "#121212"
BG_SECONDARY = "#1E1E1E"
ACCENT_GREEN = "#00FF00"
ACCENT_BLUE = "#2196F3"
ACCENT_ORANGE = "#FF9800"
ACCENT_RED = "#D32F2F"
TEXT_WHITE = "white"
TEXT_GRAY = "#888888"

# --- LOCALIZATION (EN/VI) ---
STRINGS = {
    "en": {
        "title": "Universal AI Mouse Pro v6.1",
        "header": "AI MOUSE GLOBAL PRO",
        "tab_control": " 🕹️ CONTROLS ",
        "tab_guide": " 📖 USER GUIDE ",
        "tab_settings": " ⚙️ SETTINGS ",
        "btn_collect": "1. COLLECT DATA",
        "btn_train": "2. TRAIN AI BRAIN",
        "btn_start": "3. START AI MOUSE",
        "btn_stop": "STOP ALL",
        "btn_clear": "🗑️ CLEAR DATA",
        "confirm_clear": "Are you sure? This will delete ALL your training samples.",
        "btn_stop_collect": "STOP COLLECTING",
        "btn_stop_ai": "STOP AI MOUSE",
        "log_ready": "SYSTEM: Ready. Start fresh or load existing model.",
        "stat_low": "LOW", "stat_mid": "GOOD", "stat_high": "BEST",
        "diag": "DIAGNOSIS",
        "cam_standby": "CAMERA STANDBY",
        "dataset_title": " DATASET STATUS ",
        "gestures": ["Rest", "Move", "L-Click", "R-Click", "Scroll Down", "Scroll Up", "Double Click"],
        "near": "NEAR", "mid": "MID", "far": "FAR",
        "recording": "RECORDING", "samples": "SAMPLES", "sample_unit": "samples", "dist": "DIST",
        "settings_title": "CHOOSE YOUR MODE",
        "param_speed": "Mouse Speed (Cursor movement speed)",
        "param_stability": "Mouse Stability (Smoothing factor)",
        "btn_reset": "RESTORE DEFAULTS", "btn_open_doc": "📄 Open Detailed Guide (Word)",
        "preset_std": "Standard Mode",
        "preset_prec": "Precision Mode",
        "guide_title": "AI MOUSE TRAINING ACADEMY",
        "guide_step1": "🧹 STEP 1: CLEAN START\nClick 'CLEAR DATA' if you want to teach the AI from scratch. Aim for 1000+ samples per gesture!",
        "guide_step2": "🖐️ STEP 2: GESTURE RECORDING\nHold keys 0-6 while posing. 1000 samples take only ~30 seconds! Move hand during recording.",
        "guide_step3": "🧠 STEP 3: TRAIN AI BRAIN\nClick 'TRAIN AI BRAIN' to process your samples. Wait a few seconds until you see 'SUCCESS!'",
        "guide_step4": "🎨 STEP 4: PRACTICE & CREATIVE\nMaster the control in 5-10 mins. Feel free to create your own unique gestures!",
        "guide_note": "⚠️ IMPORTANT: You can use it immediately without recording, but you MUST CAREFULLY CHECK the gesture guide (below or in Word file) to match the pre-trained poses. Because every hand is unique, initial smoothness may vary—record your own data for 100% precision!",
        "guide_gestat": "HAND POSES GUIDE:\n- [0] Rest: Spread hand naturally facing camera.\n- [1] Move: Point only your index finger up (like a laser).\n- [2] L-Click:  Index and thumb form an L shape .\n- [3] R-Click: Open 2 fingers (Index, Middle).\n- [4] Scroll Down: Clench your hand into a fist.\n- [5] Scroll Up: Open hand, back facing camera, fingers pointing down.\n- [6] Double Click: Raise 3 fingers (Thumb, Index, Pinky).",
        "pro_tip": "PRO TIP: Control feels like learning to ride a bike—be patient for the first few minutes!"
    },
    "vi": {
        "title": "Chuột AI Phổ Quát Pro v6.1",
        "header": "TRUNG TÂM ĐIỀU KHIỂN CHUỘT AI",
        "tab_control": " 🕹️ ĐIỀU KHIỂN ",
        "tab_guide": " 📖 HƯỚNG DẪN ",
        "tab_settings": " ⚙️ CÀI ĐẶT ",
        "btn_collect": "1. THU THẬP DỮ LIỆU",
        "btn_train": "2. HUẤN LUYỆN AI",
        "btn_start": "3. BẮT ĐẦU SỬ DỤNG",
        "btn_stop": "DỪNG TẤT CẢ",
        "btn_clear": "🗑️ XÓA DỮ LIỆU CŨ",
        "confirm_clear": "Bạn có chắc chắn? Hành động này sẽ xóa sạch TOÀN BỘ các mẫu đã thu thập.",
        "btn_stop_collect": "DỪNG THU THẬP",
        "btn_stop_ai": "DỪNG CHUỘT AI",
        "log_ready": "HỆ THỐNG: Đã sẵn sàng. Hãy bắt đầu thu thập hoặc tải mô hình cũ.",
        "stat_low": "YẾU", "stat_mid": "KHÁ", "stat_high": "TỐT",
        "diag": "TRẠNG THÁI",
        "cam_standby": "CAMERA ĐANG CHỜ",
        "dataset_title": " DỮ LIỆU HIỆN TẠI ",
        "gestures": ["[0]Nghỉ ", "[1]Di chuyển ", "[2]Click trái ", "[3]Click phải ", "[4]Cuộn xuống ", "[5]Cuộn lên ", "[6]Double Click "],
        "near": "GẦN", "mid": "VỪA", "far": "XA",
        "recording": "ĐANG GHI", "samples": "MẪU", "sample_unit": "mẫu", "dist": "KHOẢNG CÁCH",
        "settings_title": "CHỌN CHẾ ĐỘ SỬ DỤNG",
        "param_speed": "Tốc độ di chuyển (Độ nhạy)",
        "param_stability": "Độ ổn định / Mượt (Độ đầm)",
        "btn_reset": "KHÔI PHỤC MẶC ĐỊNH", "btn_open_doc": "📄 Mở tài liệu hướng dẫn (Word)",
        "btn_save": "LƯU CÀI ĐẶT",
        "preset_std": "Chế độ Cơ bản",
        "preset_prec": "Chế độ Chính xác",
        "guide_title": "HỌC VIỆN HUẤN LUYỆN CHUỘT AI",
        "pro_tip": "MẸO CHUYÊN GIA: Điều khiển chuột AI giống như tập đi xe đạp—hãy kiên nhẫn để làm quen lực nhé!",
        "guide_step1": "🧹 BƯỚC 1: LÀM SẠCH\nNhấn 'XÓA DỮ LIỆU CŨ' nếu dạy lại từ đầu. Mục tiêu: 1000+ mẫu mỗi cử chỉ!",
        "guide_step2": "🖐️ BƯỚC 2: TƯ THẾ TAY\nGiữ phím 0-6. Thu thập 1000 mẫu chỉ mất 30 giây! Hãy đưa tay lại gần/xa khi ghi.",
        "guide_step3": "🧠 BƯỚC 3: HUẤN LUYỆN AI\nNhấn 'HUẤN LUYỆN AI' để máy học các mẫu đã thu thập. Đợi vài giây cho đến khi hiện 'Success!'",
        "guide_step4": "🎨 BƯỚC 4: TỰ DO SÁNG TẠO\nBạn có thể tự chế cử chỉ theo ý mình. Hãy kiên nhẫn luyện tập 5-10 phút để làm quen nhé!",
        "guide_note": "⚠️ CHÚ Ý: Bạn có thể dùng ngay không cần thu dữ liệu. Tuy nhiên, bạn PHẢI XEM KỸ mô tả cử chỉ (bảng dưới hoặc file Word) để làm đúng tư thế mẫu. Vì cấu tạo tay mỗi người là khác nhau, độ mượt mà ban đầu có thể chưa tuyệt đối—hãy thu thêm mẫu của chính bạn để AI đạt độ nhạy tốt nhất!",
        "guide_gestat": "CÁC TƯ THẾ CHUẨN:\n- [0] Nghỉ: Xòe bàn tay tự nhiên hướng về phía Camera.\n- [1] Di chuyển: Chỉ duy nhất ngón trỏ lên trời như bút laser.\n- [2] Click trái:  Ngón trỏ và ngón cái tạo thành chữ L .\n- [3] Click phải: Xòe 2 ngón tay (Trỏ, Giữa).\n- [4] Cuộn xuống: Nắm bàn tay lại như đang nắm đấm.\n- [5] Cuộn lên: Xòe bàn tay, đưa mu bàn tay hướng vào camera, các ngón tay xòe hướng xuống đất.\n- [6] Double Click: Giơ 3 ngón tay (Cái,Trỏ,Út).",
    }
}
