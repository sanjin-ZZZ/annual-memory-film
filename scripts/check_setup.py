"""检查本机制作工具。只读，不安装或联网。"""
from pathlib import Path
import shutil
import sys


def check():
    ok = sys.version_info >= (3, 11)
    print("Python", sys.version.split()[0], "可用" if ok else "需要 3.11 或更新版本")
    for name in ("ffmpeg", "ffprobe"):
        found = shutil.which(name)
        print(name, "可用" if found else "缺失，无法生成导演台")
        ok = ok and bool(found)
    blender = shutil.which("blender") or Path("/Applications/Blender.app/Contents/MacOS/Blender").is_file()
    print("Blender", "已找到" if blender else "未在常用位置找到，仅 3D 制作需要")
    print(f"当前目录所在磁盘可用 {shutil.disk_usage(Path.cwd()).free / 2**30:.1f} GiB")
    print("请另行确认浏览器播放、字体、录音授权和渲染预算。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(check())
