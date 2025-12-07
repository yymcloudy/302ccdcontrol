from PIL import Image
import matplotlib.pyplot as plt

# 图像路径
image_path = r"D:\yangyuanming\CCD\videodata\aaa\Stem_CRYOTRAP_Sat Dec  6 2025_18.00.54_16.tif"

try:
    # 打开图像
    img = Image.open(image_path)
    
    # 显示图像
    plt.imshow(img)
    plt.axis('off')  # 关闭坐标轴
    plt.title('TIFF Image')
    plt.show()
    
    # 可选：打印图像信息
    print(f"图像格式: {img.format}")
    print(f"图像大小: {img.size}")
    print(f"图像模式: {img.mode}")
    
except Exception as e:
    print(f"打开图像时出错: {e}")