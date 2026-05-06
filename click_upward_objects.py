import time
from dataclasses import dataclass
from typing import Dict

import cv2
import mss
import numpy as np
import pyautogui


'''
你可以按实际游戏区域修改这里；None 表示全屏
ROI 的格式是：

left：区域左上角 x
top：区域左上角 y
width：区域宽度
height：区域高度
'''
ROI = None

# 参数
MIN_CONTOUR_AREA = 350
UPWARD_DY_THRESHOLD = 2.5  # 连续两帧中心点至少上移这么多像素才算“向上运动”
MAX_MATCH_DISTANCE = 70.0
TRACK_TTL = 0.5
CLICK_COOLDOWN = 0.4
FRAME_INTERVAL = 0.03
RUN_DURATION_SECONDS = 23


@dataclass
class Track:
    x: float
    y: float
    last_seen: float
    last_click: float


def detect_motion_centers(prev_gray: np.ndarray, gray: np.ndarray) -> np.ndarray:
    diff = cv2.absdiff(prev_gray, gray)
    _, motion_mask = cv2.threshold(diff, 20, 255, cv2.THRESH_BINARY)
    motion_mask = cv2.morphologyEx(
        motion_mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=1
    )
    motion_mask = cv2.dilate(motion_mask, np.ones((3, 3), np.uint8), iterations=2)

    contours, _ = cv2.findContours(motion_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    centers = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < MIN_CONTOUR_AREA:
            continue
        x, y, w, h = cv2.boundingRect(cnt)
        centers.append((x + w / 2.0, y + h / 2.0))
    return np.array(centers, dtype=np.float32)


def nearest_track_id(tracks: Dict[int, Track], cx: float, cy: float) -> int:
    best_id = -1
    best_dist = MAX_MATCH_DISTANCE
    for tid, t in tracks.items():
        dist = ((t.x - cx) ** 2 + (t.y - cy) ** 2) ** 0.5
        if dist < best_dist:
            best_dist = dist
            best_id = tid
    return best_id


def main():
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0
    next_track_id = 1
    tracks: Dict[int, Track] = {}

    print("4 秒后开始。把鼠标移动到左上角可紧急停止（PyAutoGUI failsafe）。")
    for remaining in range(4, 0, -1):
        print(f"倒计时{remaining}秒...")
        time.sleep(1)
    print("开始执行!!!")
    start_time = time.time()

    with mss.mss() as sct:
        if ROI is None:
            monitor = sct.monitors[1]
        else:
            left, top, width, height = ROI
            monitor = {"left": left, "top": top, "width": width, "height": height}

        prev_frame = np.array(sct.grab(monitor))
        prev_gray = cv2.GaussianBlur(
            cv2.cvtColor(prev_frame, cv2.COLOR_BGRA2GRAY), (5, 5), 0
        )

        while True:
            now = time.time()
            if (now - start_time) >= RUN_DURATION_SECONDS:
                print(f"已运行 {RUN_DURATION_SECONDS} 秒，程序结束。")
                break
            frame = np.array(sct.grab(monitor))
            gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGRA2GRAY), (5, 5), 0)
            centers = detect_motion_centers(prev_gray, gray)

            active_ids = set()
            for cx, cy in centers:
                tid = nearest_track_id(tracks, float(cx), float(cy))
                if tid == -1:
                    tid = next_track_id
                    next_track_id += 1
                    tracks[tid] = Track(x=float(cx), y=float(cy), last_seen=now, last_click=0.0)
                    active_ids.add(tid)
                    continue

                track = tracks[tid]
                dy = track.y - float(cy)  # dy > 0 代表当前点更靠上
                track.x = float(cx)
                track.y = float(cy)
                track.last_seen = now
                active_ids.add(tid)

                if dy >= UPWARD_DY_THRESHOLD and (now - track.last_click) >= CLICK_COOLDOWN:
                    abs_x = int(monitor["left"] + cx)
                    abs_y = int(monitor["top"] + cy)
                    pyautogui.click(abs_x, abs_y)
                    track.last_click = now

            stale_ids = [tid for tid, t in tracks.items() if (now - t.last_seen) > TRACK_TTL]
            for tid in stale_ids:
                tracks.pop(tid, None)

            prev_gray = gray
            time.sleep(FRAME_INTERVAL)


if __name__ == "__main__":
    main()
