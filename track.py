from maix import image

def track_line(img, area_threshold=100, draw=True):
    """
    颜色线性回归循迹（封装到base.py）
    :param img: 摄像头图像
    :param area_threshold: 噪点过滤阈值
    :param draw: 是否绘制调试信息
    :return: angle(角度), rho(位置), offset(偏移量)
    """
    # ================= 颜色阈值配置 =================
    # 绿色线（你当前使用的）
    #thresholds = [[0, 80, -120, -10, 0, 30]]
    # 红色线 thresholds = [[0, 80, 40, 80, 10, 80]]
    # 蓝色线 thresholds = [[0, 80, 30, 100, -120, -60]]
    # 黑色线 
    thresholds = [(0, 30,-128, 127, -128, 127)]
    x1, y1 = 0, img.height() // 2
    x2, y2 = img.width(), img.height()


    # 核心寻线
    lines = img.get_regression(thresholds, area_threshold=area_threshold)
    
    # 默认值
    angle = 0
    offset = 0
    

    if lines:
        line = lines[0]
        theta = line.theta()
        rho = line.rho()
        
        # 角度转换（适配控车）
        if theta > 90:
            angle = 270 - theta
        else:
            angle = 90 - theta
            
        # 计算offset
        offset=rho-x2/2
        # 计算与画面中心的偏移


        # 绘制调试信息
        if draw:
            img.draw_line(line.x1(), line.y1(), line.x2(), line.y2(), image.COLOR_GREEN, 2)
            img.draw_string(0, 0, f"Angle:{angle} | Offset:{offset}", image.COLOR_BLUE)

    return angle, offset