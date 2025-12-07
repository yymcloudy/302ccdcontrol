# 先在命令行里装一次：
# pip install sif_parser

import sif_parser
import numpy as np

# 你的文件路径
path = r"D:\yangyuanming\CCD\ccdtest_Sun Dec  7 2025_01.28.12_23.sif"

# 读取数据和元信息
data, info = sif_parser.np_open(path)

print("data.shape =", data.shape)

# 一般 data 形状是 (n_frames, height, width)
if data.ndim == 3:
    n_frames, h, w = data.shape
    print(f"这个 SIF 里共有 {n_frames} 帧，每帧尺寸为 {h} x {w}")
elif data.ndim == 2:
    # 只有一帧（height, width）
    h, w = data.shape
    print(f"这个 SIF 里只有 1 帧，尺寸为 {h} x {w}")
else:
    print("维度有点奇怪，data.ndim =", data.ndim)

# 如果你想顺便看一下第 0 帧的最大/最小值：
if data.ndim >= 2:
    frame0 = np.array(data[0])
    print("第 0 帧: min =", frame0.min(), ", max =", frame0.max())

# 如果想看 info 里的关键字段：
print("\n部分元信息：")
for k in list(info.keys())[:10]:
    print(k, ":", info[k])
