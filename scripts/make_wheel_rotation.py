#!/usr/bin/env python3
"""24 转盘：代码局部刚体旋转（生成式重做两次都失败后的路线）。

只在预先声明的轮盘内部环形区域做刚性旋转；背景、人物、外圈、支架、
中央轮毂与橙红指针全部锁死。符合 Round 2 三通道评审的 Q2①「局部线稿运动放宽」。
输出 90 帧 / 15fps / 6.0s / 720x405，再由 build_figurative_gifs.py 的 ffmpeg 双遍调色板转 GIF。
"""
import numpy as np
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "charts-v2" / "frames" / "转盘定格.png"
OUT = ROOT / "motion-v2" / "source" / "24-code-frames"
CX, CY = 368.0, 202.0
R_IN, R_OUT = 25.0, 112.0
ANGLE = 130.0           # 净转角；避开约 18 根辐条的 20° 对称周期整数倍（120° 会混叠）
FPS, SEC = 15, 6.0
N = int(FPS * SEC)
FREEZE_AT = 4.6         # 末段冻结 1.4s


def smooth(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def angle_at(t):
    if t < 0.6:
        return 0.0
    if t >= FREEZE_AT:
        return ANGLE
    return ANGLE * smooth((t - 0.6) / (FREEZE_AT - 0.6))


def build_mask(H, W):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((X - CX) ** 2 + (Y - CY) ** 2)
    ann = np.clip((r - R_IN) / 2.0, 0, 1) * np.clip((R_OUT - r) / 2.0, 0, 1)
    # 顶部固定指针 + 支架：不参与旋转，保证橙红单焦点与固定结构不动
    fixed = ((X > 348) & (X < 390) & (Y > 40) & (Y < 112)).astype(np.float32)
    # 中央轮毂：不参与旋转
    hub = (r < R_IN).astype(np.float32)
    return np.clip(ann * (1 - fixed) * (1 - hub), 0, 1).astype(np.float32)[..., None]


def main():
    if not OUT.exists():
        OUT.mkdir(parents=True)
    base = Image.open(SRC).convert("RGB").resize((720, 405), Image.LANCZOS)
    W, H = base.size
    mask = build_mask(H, W)
    b = np.asarray(base).astype(np.float32)
    path = []
    for i in range(N):
        t = i / FPS
        a = angle_at(t)
        if a == 0:
            out = b
        else:
            rot = np.asarray(base.rotate(a, resample=Image.BICUBIC,
                                         center=(CX, CY), expand=False,
                                         fillcolor=(255, 255, 255))).astype(np.float32)
            out = b * (1 - mask) + rot * mask
        im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        p = OUT / f"f{i:03d}.png"
        im.save(p)
        path.append(p)
    print(f"frames {len(path)} -> {OUT}")
    print(f"net rotation {ANGLE:.0f} deg, freeze from {FREEZE_AT}s of {SEC}s")
    print(f"moving region: annulus r∈[{R_IN:.0f},{R_OUT:.0f}] around ({CX:.0f},{CY:.0f}); "
          f"hub, pointer, stand, figures, background locked")


if __name__ == "__main__":
    main()
