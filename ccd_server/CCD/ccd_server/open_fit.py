from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np
import os

# 1. 定义FITS文件路径（注意Windows路径用r前缀避免转义）
fits_path = r"D:\yangyuanming\CCD\videodata\aaa\Stem1_CRYOTRAP_Sat Dec  6 2025_18.05.10_18.fits"

# 2. 检查文件是否存在
if not os.path.exists(fits_path):
    print(f"错误：文件不存在 → {fits_path}")
    exit()

try:
    # 3. 打开FITS文件（使用with语句自动关闭）
    with fits.open(fits_path) as hdul:
        # 3.1 查看FITS文件结构（HDU列表）
        print("=== FITS文件结构 ===")
        hdul.info()  # 打印所有HDU的类型、尺寸、名称
        
        # 3.2 提取主数据HDU（通常是PRIMARY或第一个IMAGE扩展）
        # 优先选择包含图像数据的HDU（跳过表数据）
        data_hdu = None
        for hdu in hdul:
            if isinstance(hdu, fits.PrimaryHDU) or isinstance(hdu, fits.ImageHDU):
                if hdu.data is not None:  # 确保有数据
                    data_hdu = hdu
                    break
        
        if data_hdu is None:
            print("错误：FITS文件中未找到图像数据HDU")
            exit()
        
        # 3.3 提取数据和头信息
        data = data_hdu.data
        header = data_hdu.header
        
        # 3.4 检查数据维度
        print(f"\n=== 数据信息 ===")
        print(f"数据维度：{data.ndim}D")
        print(f"数据形状：{data.shape}")
        print(f"数据类型：{data.dtype}")
        
        # 4. 显示图像（根据维度处理）
        plt.figure(figsize=(10, 8))
        
        if data.ndim == 2:
            # 4.1 二维图像（单张）
            plt.imshow(data, cmap='gray', origin='lower')
            plt.colorbar(label='像素值')
            plt.title(f"2D FITS图像\n{os.path.basename(fits_path)}")
        
        elif data.ndim == 3:
            # 4.2 三维图像（图像序列，如时间/波长序列）
            # 显示中间帧（可根据需求修改索引）
            mid_frame = data.shape[0] // 2
            plt.imshow(data[mid_frame], cmap='gray', origin='lower')
            plt.colorbar(label='像素值')
            plt.title(f"3D FITS序列 - 第{mid_frame+1}/{data.shape[0]}帧\n{os.path.basename(fits_path)}")
            
            # 可选：保存所有帧为单独图像（按需启用）
            # save_frames = False
            # if save_frames:
            #     output_dir = r"D:\yangyuanming\CCD\output_frames"
            #     os.makedirs(output_dir, exist_ok=True)
            #     for i in range(data.shape[0]):
            #         plt.imsave(f"{output_dir}/frame_{i:04d}.png", data[i], cmap='gray')
            #     print(f"已保存{data.shape[0]}帧到 {output_dir}")
        
        elif data.ndim > 3:
            # 4.3 高维数据（如4D：时间×波长×X×Y）
            # 显示前两个维度的切片（按需调整）
            slice_data = data[0, 0] if data.ndim == 4 else data[0]
            plt.imshow(slice_data, cmap='gray', origin='lower')
            plt.colorbar(label='像素值')
            plt.title(f"{data.ndim}D FITS数据 - 切片显示\n{os.path.basename(fits_path)}")
        
        plt.xlabel("X像素")
        plt.ylabel("Y像素")
        plt.tight_layout()
        plt.show()
        
        # 5. 查看FITS头信息（可选，包含曝光时间、温度等元数据）
        print("\n=== 前20条FITS头信息 ===")
        for key, value in list(header.items())[:20]:
            print(f"{key:20} = {value}")

except Exception as e:
    print(f"打开FITS文件时出错：{e}")