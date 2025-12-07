#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PIL import Image
import os
import sys

def count_tiff_frames(filepath):
    """计算TIFF文件中的帧数"""
    if not os.path.exists(filepath):
        return f"错误：文件不存在 {filepath}"

    try:
        img = Image.open(filepath)

        # 尝试使用n_frames属性
        if hasattr(img, 'n_frames'):
            count = img.n_frames
        else:
            # 手动遍历
            img.seek(0)
            count = 1
            try:
                while True:
                    img.seek(count)
                    count += 1
            except EOFError:
                pass

        img.close()
        return count

    except Exception as e:
        return f"错误：{str(e)}"

if __name__ == "__main__":
    tiff_path = r"D:\yangyuanming\CCD\ccdtest_Sun Dec  7 2025_01.05.55_21.tif"
    result = count_tiff_frames(tiff_path)
    print(f"TIFF文件中的图片数量: {result}")
