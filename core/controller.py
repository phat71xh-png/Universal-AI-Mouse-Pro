import time
import pyautogui
import numpy as np

class AIController:
    def __init__(self):
        self.is_dragging = False
        self.click_start_time = None
        self.last_click_time = 0
        self.click_start_pos = (0, 0)
        self.drag_threshold_time = 0.35
        self.drag_threshold_dist = 35
        self.double_click_triggered = False
        
    def process_click(self, gesture, x, y):
        now = time.time()
        
        # Double Click Logic
        if gesture == 6:
            if not self.double_click_triggered:
                pyautogui.doubleClick()
                self.double_click_triggered = True
                return "DOUBLE CLICK", "#FF00FF"
            return "HOLDING DC", "#FF00FF"
        
        if gesture != 6: 
            self.double_click_triggered = False
            
        # Left Click / Drag Logic
        if gesture == 2:
            if self.click_start_time is None:
                self.click_start_time, self.click_start_pos = now, (x, y)
                return "READY", "#FF0000"
            
            duration = now - self.click_start_time
            dist = np.sqrt((x - self.click_start_pos[0])**2 + (y - self.click_start_pos[1])**2)
            
            if not self.is_dragging and (duration > self.drag_threshold_time or dist > self.drag_threshold_dist):
                pyautogui.mouseDown(button='left')
                self.is_dragging = True
                
            if self.is_dragging:
                pyautogui.moveTo(x, y, _pause=False)
                return "DRAGGING", "#FF00FF"
            return "HOLDING", "#FF0000"
        else:
            if self.click_start_time is not None:
                if not self.is_dragging:
                    if (now - self.last_click_time) < 0.4: 
                        pyautogui.doubleClick()
                    else: 
                        pyautogui.click()
                    self.last_click_time = now
                else: 
                    pyautogui.mouseUp(button='left')
                self.click_start_time, self.is_dragging = None, False
            return None, None
