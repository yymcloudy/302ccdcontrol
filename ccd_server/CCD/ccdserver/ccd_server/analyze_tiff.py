from PIL import Image
import os

tiff_path = r"D:\yangyuanming\CCD\ccdtest_Sun Dec  7 2025_01.05.55_21.tif"
output_file = r"D:\yangyuanming\CCD\tiff_result.txt"

with open(output_file, 'w', encoding='utf-8') as f:
    f.write(f"正在解析TIFF文件: {tiff_path}\n")
    f.write(f"文件存在: {os.path.exists(tiff_path)}\n\n")
    
    if os.path.exists(tiff_path):
        img = Image.open(tiff_path)
        f.write(f"格式: {img.format}\n")
        f.write(f"大小: {img.size}\n")
        f.write(f"模式: {img.mode}\n\n")
        
        # 获取图片数量
        if hasattr(img, 'n_frames'):
            count = img.n_frames
            f.write(f"使用n_frames属性: {count} 张图片\n")
        else:
            count = 1
            img.seek(0)
            try:
                while True:
                    img.seek(count)
                    count += 1
            except EOFError:
                pass
            f.write(f"手动遍历结果: {count} 张图片\n")
        
        f.write(f"\n=== 总结 ===\n")
        f.write(f"该TIFF文件共包含 {count} 张图片\n")
        
        # 显示前几张图片的详细信息
        f.write(f"\n=== 前5张图片信息 ===\n")
        for i in range(min(5, count)):
            try:
                img.seek(i)
                f.write(f"第 {i+1} 张: 大小={img.size}, 模式={img.mode}\n")
            except Exception as e:
                f.write(f"第 {i+1} 张读取失败: {e}\n")
        
        img.close()
    else:
        f.write("文件不存在!\n")

print(f"结果已保存到: {output_file}")

