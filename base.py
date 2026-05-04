# base.py 电赛视觉全能工具库（所有功能封装在一起）
from maix import image
from maix.image import ApriltagFamilies


# ============== 1. 二值化处理 ==============
def process_binary(img, thresholds, invert=True):
    # 双边滤波：保边降噪，提升画面清晰度
    img.bilateral(2, color_sigma=0.1, space_sigma=1)
    return img.binary(thresholds, invert=invert)

# ============== 2. AprilTag识别 ==============
def detect_apriltags(img, family=ApriltagFamilies.TAG36H11, draw=True):
    tags = img.find_apriltags(families=family)
    if draw and tags:
        for tag in tags:
            corners = tag.corners()
            for i in range(4):
                img.draw_line(
                    corners[i][0], corners[i][1],
                    corners[(i+1)%4][0], corners[(i+1)%4][1],
                    image.COLOR_GREEN, 2
                )
    return tags

# ============== 3. 条形码/二维码识别 ==============
def detect_barcodes(img, draw=True):
    barcodes = img.find_barcodes()
    if draw and barcodes:
        for b in barcodes:
            rect = b.rect()
            img.draw_rect(rect[0], rect[1], rect[2], rect[3], image.COLOR_BLUE, 2)
            img.draw_string(0, 0, f"code: {b.payload()}", image.COLOR_GREEN)
    return barcodes

# ============== 4. 颜色色块(Blob)识别 ==============
def detect_blobs(img, thresholds, area=1000, draw=True):
    blobs = img.find_blobs(thresholds, area_threshold=area, pixels_threshold=area)
    if draw and blobs:
        for b in blobs:
            corners = b.corners()
            for i in range(4):
                img.draw_line(
                    corners[i][0], corners[i][1],
                    corners[(i+1)%4][0], corners[(i+1)%4][1],
                    image.COLOR_RED, 2
                )
    return blobs

    # ============== 5. 直线检测（电赛核心！新增）==============
def detect_lines(img, threshold=1500, draw=True):
    # 抗干扰ROI：只检测画面中间区域，过滤杂讯
    roi = [0, 80, img.width(), 80]
    lines = img.find_lines(roi=roi, threshold=threshold, theta_margin=20, rho_margin=20)
    if draw and lines:
        line = lines[0]
        # 画直线
        img.draw_line(line.x1(), line.y1(), line.x2(), line.y2(), image.COLOR_RED, 2)
        # 显示角度（电赛最有用的数据）
        img.draw_string(10, 10, f"Angle:{line.theta()}", image.COLOR_GREEN)
    return lines

    # ============== 6. 专用QR二维码识别==============
qr_detector = image.QRCodeDetector()  # 全局初始化，效率更高
def detect_qrcodes(img, draw=True):
    qrcodes = qr_detector.detect(img)
    if draw and qrcodes:
        for q in qrcodes:
            corners = q.corners()
            for i in range(4):
                img.draw_line(corners[i][0], corners[i][1], corners[(i+1)%4][0], corners[(i+1)%4][1], image.COLOR_RED, 2)
            img.draw_string(0, 0, "QR: " + q.payload(), image.COLOR_BLUE)
    return qrcodes

    # ====================7. 漫水填充 ======================
def fix_track_line(img, x=160, y=200, color=image.COLOR_WHITE, tolerance=0.05):
    """
    漫水填充：修复循迹赛道断线、去噪
    默认坐标：画面中心下方(160,200)，适配320x240摄像头
    """
    img.flood_fill(x, y, tolerance, tolerance, color)

