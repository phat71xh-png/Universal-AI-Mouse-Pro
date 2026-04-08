import numpy as np

def extract_features(hand_landmarks):
    try:
        landmarks = hand_landmarks.landmark
        wrist, mcp = landmarks[0], landmarks[9]
        scale = np.sqrt((wrist.x - mcp.x)**2 + (wrist.y - mcp.y)**2 + (wrist.z - mcp.z)**2)
        if scale < 0.0001: scale = 1.0
        features = []
        for lm in landmarks:
            features.extend([(lm.x - wrist.x)/scale, (lm.y - wrist.y)/scale, (lm.z - wrist.z)/scale])
        tips = [4, 8, 12, 16, 20]
        for t in tips:
            features.append(np.sqrt((landmarks[t].x - wrist.x)**2 + (landmarks[t].y - wrist.y)**2 + (landmarks[t].z - wrist.z)**2) / scale)
        for i in range(len(tips)-1):
            features.append(np.sqrt((landmarks[tips[i]].x - landmarks[tips[i+1]].x)**2 + (landmarks[tips[i]].y - landmarks[tips[i+1]].y)**2 + (landmarks[tips[i]].z - landmarks[tips[i+1]].z)**2) / scale)
        return features
    except: return [0.0]*72

class OneEuroFilter:
    def __init__(self, min_cutoff=1.0, beta=0.0):
        self.min_cutoff, self.beta = float(min_cutoff), float(beta)
        self.x_prev, self.dx_prev = None, 0.0
    def _low_pass_filter(self, x, x_prev, alpha): return alpha * x + (1.0 - alpha) * x_prev
    def __call__(self, x, dt=1.0):
        if self.x_prev is None: self.x_prev = x; return x
        alpha_d = 1.0 / (1.0 + 1.0 / (2.0 * np.pi * dt))
        dx = (x - self.x_prev) / dt
        dx_hat = self._low_pass_filter(dx, self.dx_prev, alpha_d)
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        alpha = 1.0 / (1.0 + 1.0 / (2.0 * np.pi * dt * cutoff))
        x_hat = self._low_pass_filter(x, self.x_prev, alpha)
        self.x_prev, self.dx_prev = x_hat, dx_hat
        return x_hat
