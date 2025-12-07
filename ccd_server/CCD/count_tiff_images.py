from PIL import Image

# 你的 tiff 文件路径
path = r"D:\yangyuanming\CCD\ccdtest_Sun Dec  7 2025_01.05.55_21.tif"

img = Image.open(path)

# 多帧 tiff 的帧数
n_frames = getattr(img, "n_frames", 1)

print("这份 tiff 里有多少张图：", n_frames)
