# clickDuck

一个基于 **OpenCV + MSS + PyAutoGUI** 的小脚本：  
实时检测屏幕中的运动目标，当目标出现“向上移动”特征时执行自动点击。

## 功能

- 帧差法运动检测（含去噪和轮廓筛选）
- 简单目标跟踪（最近邻匹配）
- 仅对“向上运动”目标点击
- 点击冷却控制，避免过度连点
- 启动倒计时与 PyAutoGUI failsafe
- 运行 `23` 秒后自动结束

## 环境要求

- Python 3.9+
- Windows（当前脚本按 Windows 场景使用）

## 安装依赖

```bash
pip install opencv-python mss numpy pyautogui
```

## 运行

```bash
python click_upward_objects.py
```

启动后会有倒计时，运行过程中将鼠标移到屏幕左上角可触发 `pyautogui` 紧急停止。

## 参数说明（`click_upward_objects.py`）

- `ROI`：截图区域，`None` 表示全屏；也可设置为 `(left, top, width, height)`
- `MIN_CONTOUR_AREA`：最小轮廓面积，过滤小噪点
- `UPWARD_DY_THRESHOLD`：判定“向上移动”的最小位移
- `MAX_MATCH_DISTANCE`：目标匹配最大距离
- `TRACK_TTL`：轨迹超时清理时间
- `CLICK_COOLDOWN`：同一轨迹两次点击最小间隔
- `FRAME_INTERVAL`：每帧处理间隔
- `RUN_DURATION_SECONDS`：脚本总运行时长（默认 23 秒）

## 注意事项

本项目仅供学习图像处理与自动化控制用途。请遵守你所使用软件/平台的相关规则与条款。
