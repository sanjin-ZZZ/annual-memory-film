"""用 FFmpeg 在新目录生成 12 秒静音演示，验证两个版本的本地导演台。"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def make_demo(folder):
    if folder == ROOT or ROOT in folder.parents:
        raise SystemExit("请选择 Skill 外的新目录，例如 ../film-demo")
    if folder.exists():
        raise SystemExit("目录已存在，换一个新目录以免覆盖已有文件。")
    if sys.version_info < (3, 11):
        raise SystemExit("需要 Python 3.11 或更新版本。")
    doc = json.loads((ROOT / "assets/director/project.example.json").read_text(encoding="utf-8"))
    doc.update(project="timing-demo", title="12 秒导演台体验 · 静音", demo=True,
               start={"id": "sketch-01", "time": 0})
    for v in doc["versions"]:
        v["tracks"] = {"mix": "media/mix.m4a"}
        v["lines"] = [{"id": "a", "at": 0, "text": "这是静音测试画面。点下一句跳到第六秒。"},
                      {"id": "b", "at": 6, "text": "在这里加一条批注，再切到声音版对照位置。"}]
        v["sections"] = [[0, "播放"], [6, "试试批注"]]
        if v["video"]:
            v["shots"] = [[0, "测试画面"], [6, "批注位置"]]
    media = folder / "media"
    media.mkdir(parents=True)
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i"]
    subprocess.run([*ffmpeg, "anullsrc=r=48000:cl=mono", "-t", "12", "-c:a", "aac",
                    media / "mix.m4a"], check=True)
    subprocess.run([*ffmpeg, "testsrc2=size=640x360:rate=24", "-t", "12", "-an",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", media / "sketch.mp4"], check=True)
    src = folder / "project.json"
    out = folder / "导演台.html"
    src.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, ROOT / "scripts/build_director.py", src, out], check=True)
    print("请在浏览器中打开", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Skill 目录外的全新演示文件夹")
    make_demo(parser.parse_args().folder.expanduser().resolve())
