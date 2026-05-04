# 1. 导入需要的工具
from maix import camera, app, display, uart   # app=程序管家，display=屏幕，image=画图
from my_key import KeyMode             # 导入我们封装好的按键切换工具
from base import *
from track import *

# 2. 定义程序主类（和你之前按键代码一模一样！固定写法）
class App:
    # 初始化：程序启动只执行一次
    def __init__(self):
        self.serial = uart.UART("/dev/ttyS0", 115200)  
        self.disp = display.Display()    # 初始化屏幕
        self.key = KeyMode()             # 初始化按键（自动支持切换模式）
        self.LINE_THRESHOLD = [(0, 50, -128, 127, -128, 50)]
        self.TARGET_THRESHOLD = [(0, 100, 15, 127, -128, 127)]
        self.cam = camera.Camera(320, 240)
    def line_track(self, img):
        img.draw_string(0, 10, "Mode: Line Track", image.Color.from_rgb(255,255,255), 1.5)
        # 调用你封装的 专业循迹函数！
        angle, offset =track_line(img, area_threshold=100, draw=True)
        # 串口发送循迹数据（角度+偏移，直接用）
        self.serial.write(f"line,{angle},{offset}\n".encode())

    def object_detect(self, img):
        img.draw_string(0, 10, "Mode: Object Detect", image.Color.from_rgb(255,255,255), 1.5)
        # 红色目标阈值（和你之前一致）
        TARGET_THRESHOLD = [(0, 80, 20, 127, 20, 127)]
        # 调用你封装的 色块识别函数！
        blobs = detect_blobs(img, TARGET_THRESHOLD, area=1000, draw=True)
        # 只发送最大目标，串口不拥堵
        if blobs:
            max_blob = max(blobs, key=lambda b: b.area())
            self.serial.write(f"target,{max_blob.cx()},{max_blob.cy()}\n".encode())


    # 主循环：程序一直跑的核心
    def run(self):
        # 🔥 只要程序不停止，就无限循环
        while not app.need_exit():
            # 1. 创建一张空白画布
            img = self.cam.read()
            # 2. 获取当前模式（0=巡线 1=识别）
            mode = self.key.get_mode()

            # 3. 根据模式显示文字
            if mode == 0:
                self.line_track(img)
            else:
                self.object_detect(img)

            # 4. 把画布显示到屏幕上
            self.disp.show(img)

# 3. 启动程序！固定写法
if __name__ == "__main__":
    App().run()