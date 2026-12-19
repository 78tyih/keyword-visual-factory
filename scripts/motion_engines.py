#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
motion_engines.py — 10 套互不相同、逐图独立的代码驱动动效引擎。

设计约束（对应 charts/motion/independent-motion-briefs.md）：
- 一张图 = 一个 engine = 一种几何主运动 + 一种时序；不得共用扫描线模板。
- 静态 PNG 的黑灰线稿逐帧不动；变化只发生在既有蓝色像素或白底上的小面积蓝色部件。
- 图内零文字；不引入第三种颜色；不用 Ken Burns / 呼吸 / 全宽竖线。
- 每个 engine 返回完整 RGB float32 帧，签名 (ctx, t, params) -> frame。
"""
from dataclasses import dataclass

import numpy as np

BLUE = np.array([79, 140, 255], dtype=np.float32)   # #4F8CFF 既有强调色
DEEP = np.array([20, 70, 225], dtype=np.float32)    # 通电深蓝态
WHITE = np.array([255, 255, 255], dtype=np.float32)


@dataclass
class Ctx:
    arr: np.ndarray        # (H, W, 3) float32
    mask: np.ndarray       # (H, W) float32 蓝色像素强度
    allow: np.ndarray      # (H, W) float32 允许叠蓝点的区域（蓝像素或白底）
    X: np.ndarray
    Y: np.ndarray
    H: int
    W: int

    @property
    def white(self):
        return (self.arr.min(axis=2) > 225).astype(np.float32)


def ease(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def smooth(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def apply_tint(ctx, frame, power, color=DEEP, strength=0.95):
    """power 是调用方自己算好的 (H,W) 0..1 强度；调用方负责乘 ctx.mask。"""
    a = (np.clip(power, 0, 1) * strength)[..., None]
    return frame * (1 - a) + color * a


def add_dot(ctx, frame, cx, cy, r=8, color=BLUE, alpha=0.95):
    """局部高斯亮点；只在允许区域（白底或既有蓝像素）生效，不覆盖黑灰线稿。"""
    cx, cy = float(cx), float(cy)
    pad = 3 * r
    x0, x1 = max(0, int(cx - pad)), min(ctx.W, int(cx + pad + 1))
    y0, y1 = max(0, int(cy - pad)), min(ctx.H, int(cy + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (r / 2.1) ** 2))
    a = (g * alpha * ctx.allow[y0:y1, x0:x1])[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + color * a
    return frame


def add_ring(ctx, frame, cx, cy, radius, thin=2.2, color=BLUE, alpha=0.9,
             half=None):
    """细圆环（可只画上/下半）；只在允许区域生效，不压线稿。"""
    if radius <= 1:
        return frame
    pad = radius + thin * 3
    x0, x1 = max(0, int(cx - pad)), min(ctx.W, int(cx + pad + 1))
    y0, y1 = max(0, int(cy - pad)), min(ctx.H, int(cy + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    g = np.exp(-((rr - radius) ** 2) / (2 * thin ** 2))
    if half == "upper":
        g *= (yy < cy)
    elif half == "lower":
        g *= (yy >= cy)
    a = (g * alpha * ctx.allow[y0:y1, x0:x1])[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + color * a
    return frame


def add_hline(ctx, frame, x0, x1, y, thin=1.6, color=BLUE, alpha=0.9):
    """短水平线（液面/波前），只在卡片或指定区域内使用，绝非全宽扫描。"""
    x0, x1 = max(0, int(x0)), min(ctx.W, int(x1))
    y = float(y)
    y0, y1 = max(0, int(y - 6)), min(ctx.H, int(y + 7))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((yy - y) ** 2) / (2 * thin ** 2))
    a = (g * alpha * ctx.allow[y0:y1, x0:x1])[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + color * a
    return frame


def add_vline(ctx, frame, x, y0, y1, thin=3.0, color=BLUE, alpha=0.9):
    """短竖直液柱（局部，非全宽扫描头）。"""
    x = float(x)
    y0, y1 = max(0, int(y0)), min(ctx.H, int(y1))
    x0, x1 = max(0, int(x - 9)), min(ctx.W, int(x + 10))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - x) ** 2) / (2 * thin ** 2))
    a = (g * alpha * ctx.allow[y0:y1, x0:x1])[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + color * a
    return frame


def add_streak_h(ctx, frame, cx, cy, length=44, r=7.0, color=BLUE, alpha=0.95):
    """水平短光条（沿管路行进的流光拖尾），长度有限，绝非全宽扫描。"""
    cx, cy = float(cx), float(cy)
    x0, x1 = max(0, int(cx - length - 3 * r)), min(ctx.W, int(cx + 3 * r + 1))
    y0, y1 = max(0, int(cy - 3 * r)), min(ctx.H, int(cy + 3 * r + 1))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    along = np.clip((xx - (cx - length)) / length, 0, 1)
    g = np.exp(-((yy - cy) ** 2) / (2 * r ** 2)) * along
    a = (g * alpha * ctx.allow[y0:y1, x0:x1])[..., None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + color * a
    return frame


def add_streak_v(ctx, frame, x, y0, y1, r=6.0, color=BLUE, alpha=0.92):
    """竖直生长液柱：从 y0 长到 y1 的整根可见亮柱（局部，非全宽扫描头）。"""
    x = float(x)
    ya, yb = max(0, int(y0)), min(ctx.H, int(y1))
    xa, xb = max(0, int(x - 3 * r)), min(ctx.W, int(x + 3 * r + 1))
    if xb <= xa or yb <= ya:
        return frame
    yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
    g = np.exp(-((xx - x) ** 2) / (2 * r ** 2))
    a = (g * alpha * ctx.allow[ya:yb, xa:xb])[..., None]
    frame[ya:yb, xa:xb] = frame[ya:yb, xa:xb] * (1 - a) + color * a
    return frame


def add_rect_fill(ctx, frame, x0, x1, y0, y1, color=BLUE, alpha=0.30):
    """矩形区域的淡蓝填充（段内通电带）；乘 allow，不覆盖黑灰线稿。"""
    xa, xb = max(0, int(x0)), min(ctx.W, int(x1))
    ya, yb = max(0, int(y0)), min(ctx.H, int(y1))
    if xb <= xa or yb <= ya:
        return frame
    a = (alpha * ctx.allow[ya:yb, xa:xb])[..., None]
    frame[ya:yb, xa:xb] = frame[ya:yb, xa:xb] * (1 - a) + color * a
    return frame


def peak_positions(profile, n, min_gap, smooth_win=9):
    """从一维密度剖面取彼此间隔 >= min_gap 的 n 个峰位置。"""
    k = np.ones(smooth_win, dtype=np.float32) / smooth_win
    s = np.convolve(profile.astype(np.float32), k, mode="same")
    idx = np.argsort(s)[::-1]
    picked = []
    for i in idx:
        if s[i] <= 0:
            break
        if all(abs(int(i) - j) >= min_gap for j in picked):
            picked.append(int(i))
        if len(picked) >= n:
            break
    return sorted(picked)


def rounded_rect_path(box, corner_r, W, H, n=180):
    """圆角矩形闭环路径，返回按弧长均匀采样的 (n,2) 像素坐标数组。"""
    x0, y0, x1, y1 = box
    x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H
    r = corner_r * min(W, H)
    segs = [
        ("l", (x0 + r, y0), (x1 - r, y0)),
        ("a", (x1 - r, y0), (x1, y0 + r), (x1 - r, y0), -np.pi / 2, 0),
        ("l", (x1, y0 + r), (x1, y1 - r)),
        ("a", (x1, y1 - r), (x1 - r, y1), (x1 - r, y1 - r), 0, np.pi / 2),
        ("l", (x1 - r, y1), (x0 + r, y1)),
        ("a", (x0 + r, y1), (x0, y1 - r), (x0 + r, y1 - r), np.pi / 2, np.pi),
        ("l", (x0, y1 - r), (x0, y0 + r)),
        ("a", (x0, y0 + r), (x0 + r, y0), (x0 + r, y0 + r), np.pi, 3 * np.pi / 2),
    ]
    pts = []
    for seg in segs:
        if seg[0] == "l":
            a, b = np.array(seg[1], float), np.array(seg[2], float)
            L = np.linalg.norm(b - a)
            cnt = max(2, int(L / 8))
            for u in np.linspace(0, 1, cnt, endpoint=False):
                pts.append(a + (b - a) * u)
        else:
            _, _, _, c, a0, a1 = seg
            c = np.array(c, float)
            L = abs(a1 - a0) * r
            cnt = max(2, int(L / 8))
            for u in np.linspace(a0, a1, cnt, endpoint=False):
                pts.append(c + r * np.array([np.cos(u), np.sin(u)]))
    pts = np.array(pts, dtype=np.float32)
    # 按累计弧长重采样到均匀 n 点（闭合）
    d = np.sqrt(((np.roll(pts, -1, axis=0) - pts) ** 2).sum(axis=1))
    cum = np.concatenate([[0], np.cumsum(d)[:-1]])
    total = cum[-1] + d[-1]
    target = np.linspace(0, total, n, endpoint=False)
    out = np.empty((n, 2), dtype=np.float32)
    for axis in (0, 1):
        out[:, axis] = np.interp(target, np.concatenate([cum, [total]]),
                                 np.concatenate([pts[:, axis], [pts[0, axis]]]))
    return out


def bezier(p0, p1, p2, u):
    u = float(u)
    a = (1 - u) ** 2 * np.array(p0, float) + 2 * (1 - u) * u * np.array(p1, float) + u ** 2 * np.array(p2, float)
    return a


# ---------------------------------------------------------------------------
# 01 · west-east-flow：多道水平管路，三组不同速流光点，末端汇聚
# ---------------------------------------------------------------------------
def eng_lane_particles(ctx, t, p):
    frame = ctx.arr.copy()
    rows = (ctx.mask > 0.25).sum(axis=1)
    lanes = peak_positions(rows, p.get("lanes", 9), max(8, ctx.H // 22))
    if not lanes:
        lanes = [ctx.H // 2]
    power = np.zeros((ctx.H, ctx.W), np.float32)
    for k, ly in enumerate(lanes):
        d = p["phases"][k % len(p["phases"])] * 0.55
        tt = np.clip((t - d) / (1 - d), 0, 1)
        hx = 0.10 * ctx.W + 0.80 * ctx.W * ease(tt)
        strip = np.exp(-((ctx.Y - ly) / 9.0) ** 2)
        power += strip * (ctx.X < hx) * ctx.mask * 1.0
        # 沿各条管路行进的短光条 + 光点：多道不同速，不是一条全宽扫描线
        add_streak_h(ctx, frame, hx, ly, length=110, r=11.0, alpha=1.0)
        add_dot(ctx, frame, hx, ly, r=16, color=BLUE, alpha=1.0)
    frame = apply_tint(ctx, frame, power, DEEP, 0.95)
    if t > 0.84:
        cx, cy = p["converge_at"]
        add_dot(ctx, frame, cx * ctx.W, cy * ctx.H,
                r=10 + 16 * (t - 0.84) / 0.16, color=BLUE, alpha=0.8)
    return frame


# ---------------------------------------------------------------------------
# 02 · arc-relay：五条贝塞尔弧错时逐点接力，终点地球亮环
# ---------------------------------------------------------------------------
def eng_bezier_relay(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    gx, gy = p["globe"]
    power = np.zeros((H, W), np.float32)
    for k in range(p.get("arcs", 5)):
        d = k * 0.075
        u = ease(np.clip((t - d) / 0.62, 0, 1))
        p0 = (0.53 * W, (0.20 + 0.09 * k) * H)
        p2 = ((gx - 0.03) * W, (gy - 0.16 + 0.055 * k) * H)
        p1 = (0.68 * W, (0.03 + 0.075 * k) * H)
        for s in np.linspace(0, u, 34):
            x, y = bezier(p0, p1, p2, s)
            add_dot(ctx, frame, x, y, r=5.0, color=BLUE, alpha=0.9)
        # 沿弧回退的渐变拖尾 + 明确的接力头
        for s in np.linspace(max(0, u - 0.11), u, 9):
            x, y = bezier(p0, p1, p2, s)
            add_dot(ctx, frame, x, y, r=4 + 9 * (s - (u - 0.11)) / 0.11,
                    color=BLUE, alpha=0.95)
        ux, uy = bezier(p0, p1, p2, u)
        add_dot(ctx, frame, ux, uy, r=16, color=BLUE, alpha=1.0)
        # 强化弧上既有蓝像素
        for s in np.linspace(0, u, 24):
            x, y = bezier(p0, p1, p2, s)
            power += np.exp(-(((ctx.X - x) ** 2 + (ctx.Y - y) ** 2) / (2 * 9 ** 2))) * ctx.mask
    frame = apply_tint(ctx, frame, power, DEEP, 0.55)
    if t > 0.86:
        add_ring(ctx, frame, gx * W, gy * H,
                radius=p["ring_max_r"] * min(W, H) * (t - 0.86) / 0.14,
                thin=2.0, alpha=0.85)
    return frame


# ---------------------------------------------------------------------------
# 03 · stage-relay：七段整段通电接力 + 段间亮点 + 右侧图标逐个亮
# ---------------------------------------------------------------------------
def eng_segment_relay(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    n = p.get("segments", 7)
    power = np.zeros((H, W), np.float32)
    for k in range(n):
        tk = k * 0.105
        a = smooth((t - tk) / 0.06)
        if a > 0:
            x0, x1 = k * W / n, (k + 1) * W / n
            power += ((ctx.X >= x0) & (ctx.X < x1)) * ctx.mask * a * 0.95
            # 段内通电带：限该段宽度，点亮后保留；七段依次填满，不是连续横扫
            add_rect_fill(ctx, frame, x0 + 0.04 * (x1 - x0), x0 + 0.96 * (x1 - x0),
                          0.425 * H, 0.535 * H, alpha=0.34 * a)
            add_hline(ctx, frame, x0 + 0.12 * (x1 - x0), x0 + 0.88 * (x1 - x0),
                      0.48 * H, thin=3.0, alpha=0.85 * a)
            add_streak_h(ctx, frame, x0 + (x1 - x0) * a, 0.48 * H,
                        length=0.42 * (x1 - x0), r=9.0, alpha=0.9 * a)
        # 段间传递亮点：短促、离散
        hand = (k + 1) * W / n
        tk2 = (k + 1) * 0.105
        if 0 <= t - tk2 < 0.07:
            add_dot(ctx, frame, hand, 0.48 * H, r=14, color=BLUE,
                    alpha=0.98 * (1 - (t - tk2) / 0.07))
    frame = apply_tint(ctx, frame, power, DEEP, 0.95)
    ox, oy = p["icon_origin"]
    for k in range(p.get("icons", 8)):
        if t > 0.72 + k * 0.028:
            x = (ox + 0.032 * (k % 4)) * W
            y = (oy + 0.078 * (k // 4) + 0.018 * (k % 3)) * H
            add_dot(ctx, frame, x, y, r=6, color=BLUE, alpha=0.9)
    return frame


# ---------------------------------------------------------------------------
# 04 · radial-burst：以上半芯片为圆心的半径波，上下反向错时，波前为圆弧
# ---------------------------------------------------------------------------
def eng_radial_wave(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    cx, cy = p["center_top"][0] * W, p["center_top"][1] * H
    bx, by = p["center_bottom"][0] * W, p["center_bottom"][1] * H
    Ru = np.sqrt((ctx.X - cx) ** 2 + (ctx.Y - cy) ** 2)
    Rl = np.sqrt((ctx.X - bx) ** 2 + (ctx.Y - by) ** 2)
    w = p.get("wave_width", 0.09) * W
    fu = 0.72 * W * ease(t / 0.72)
    fd = 0.72 * W * (1 - ease(np.clip((t - p["lower_delay"]) / 0.72, 0, 1)))
    upper = (ctx.Y < 0.5 * H).astype(np.float32)
    lower = 1 - upper
    # 波前是瞬时高亮；波过之后保持通电态，使终态明显不同于起始
    wave_u = np.exp(-((Ru - fu) / (w * 1.6)) ** 2)
    wave_l = np.exp(-((Rl - fd) / (w * 1.6)) ** 2)
    held_u = np.clip((fu - Ru) / w + 1, 0, 1)
    held_l = np.clip((Rl - fd) / w + 1, 0, 1)
    power = (upper * (0.75 * held_u * wave_u + 0.55 * held_u)
             + lower * (0.75 * held_l * wave_l + 0.55 * held_l)) * ctx.mask
    frame = apply_tint(ctx, frame, power * 0.9, DEEP, 0.95)
    if t < 0.74:
        add_ring(ctx, frame, cx, cy, fu, thin=9.0, alpha=0.55, half="upper")
        add_ring(ctx, frame, cx, cy, fu, thin=4.0, alpha=1.0, half="upper")
    if t > p["lower_delay"]:
        add_ring(ctx, frame, bx, by, fd, thin=9.0, alpha=0.55, half="lower")
        add_ring(ctx, frame, bx, by, fd, thin=4.0, alpha=1.0, half="lower")
    return frame


# ---------------------------------------------------------------------------
# 05 · vertical-fall：多根竖管错时下落灌注，触地后地面管线铺开
# ---------------------------------------------------------------------------
def eng_column_injection(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    cols = (ctx.mask > 0.35).sum(axis=0)
    xs = peak_positions(cols, p.get("pipes", 7), max(10, W // 26), smooth_win=5)
    if not xs:
        xs = [int(W * 0.5)]
    power = np.zeros((H, W), np.float32)
    for k, x in enumerate(xs):
        d = k * p.get("stagger", 0.09) * 0.6
        tt = ease(np.clip((t - d) / (1 - d), 0, 1))
        y_head = 0.16 * H + 0.64 * H * tt
        strip = np.exp(-((ctx.X - x) / 6.0) ** 2) * ctx.mask
        power += strip * (ctx.Y > 0.16 * H) * (ctx.Y < y_head) * 1.0
        # 整根生长液柱：白色背景上也可见，主运动是垂直向下且各柱错时
        add_streak_v(ctx, frame, x, 0.16 * H, y_head, r=6.5, alpha=0.92)
        # 明显下落的液柱前端：短亮段 + 大光头，保证逐帧可见
        add_streak_v(ctx, frame, x, max(0.16 * H, y_head - 52), y_head,
                     r=9.0, alpha=1.0)
        add_dot(ctx, frame, x, y_head, r=15, color=BLUE, alpha=1.0)
    if t > 0.62:
        spread = (t - 0.62) / 0.38
        ground = (ctx.Y > 0.72 * H) * ctx.mask
        power += ground * np.clip(1 - abs(ctx.X - 0.5 * W) / (0.55 * W * spread + 1), 0, 1) * smooth(spread) * 0.8
    frame = apply_tint(ctx, frame, power, DEEP, 0.95)
    for k in range(p.get("indicators", 9)):
        if t > 0.78 + k * 0.018:
            x = (0.10 + 0.035 * k) * W
            add_dot(ctx, frame, x, 0.67 * H, r=4.5, color=BLUE, alpha=0.9)
    return frame


# ---------------------------------------------------------------------------
# 06 · ring-expand：三圈同心环外扩，触到分支时沿分支接力，卡片角点收尾
# ---------------------------------------------------------------------------
def eng_concentric_rings(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    cx, cy = p["center"][0] * W, p["center"][1] * H
    R = np.sqrt((ctx.X - cx) ** 2 + (ctx.Y - cy) ** 2)
    power = np.zeros((H, W), np.float32)
    rmax = 0.36 * min(W, H)
    for k in range(p.get("rings", 3)):
        d = k * p.get("ring_delay", 0.22) * 0.8
        u = ease(np.clip((t - d) / 0.55, 0, 1))
        r = rmax * u
        if r > 2:
            add_ring(ctx, frame, cx, cy, r, thin=2.0, alpha=0.80)
            power += ctx.mask * np.exp(-((R - r) / 14.0) ** 2) * 0.9
    frame = apply_tint(ctx, frame, power, DEEP, 0.85)
    if t > 0.80:
        for k in range(p.get("card_corners", 6)):
            col = 0.13 if k < 3 else 0.85
            row = 0.22 + (k % 3) * 0.24
            add_dot(ctx, frame, col * W, row * H, r=5.5, color=BLUE, alpha=0.9)
    return frame


# ---------------------------------------------------------------------------
# 07 · band-reveal：四横带依次由淡到实 + 折线自绘 + 环图角度填充
# ---------------------------------------------------------------------------
def eng_band_draw(ctx, t, p):
    W, H = ctx.W, ctx.H
    frame = WHITE + (ctx.arr - WHITE) * 0.24
    n = p.get("bands", 4)
    for k in range(n):
        y0, y1 = k * H / n, (k + 1) * H / n
        u = smooth((t - k * p.get("band_delay", 0.16)) / 0.22)
        a = 0.24 + 0.76 * u
        band = ((ctx.Y >= y0) & (ctx.Y < y1))[..., None]
        target = WHITE + (ctx.arr - WHITE) * a
        frame = np.where(band, target, frame)
    # 中部折线自绘（沿正弦路径按弧长）
    if t > 0.30:
        u = ease(np.clip((t - 0.30) / 0.55, 0, 1))
        x0, x1 = 0.565 * W, 0.685 * W
        for s in np.linspace(0, u, 40):
            x = x0 + (x1 - x0) * s
            y = 0.55 * H - 0.055 * H * (1 - s) + 0.018 * H * np.sin(3 * np.pi * s)
            add_dot(ctx, frame, x, y, r=4.5, color=BLUE, alpha=0.9)
        hx = x0 + (x1 - x0) * u
        hy = 0.55 * H - 0.055 * H * (1 - u) + 0.018 * H * np.sin(3 * np.pi * u)
        add_dot(ctx, frame, hx, hy, r=15, color=BLUE, alpha=1.0)
    # 底部环图按角度顺时针填蓝
    if t > 0.72:
        u = ease((t - 0.72) / 0.28)
        cx, cy = p["donut_center"][0] * W, p["donut_center"][1] * H
        r = p["donut_r"] * W
        for s in np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * u, 40):
            add_dot(ctx, frame, cx + r * np.cos(s), cy + r * np.sin(s),
                    r=3.5, color=BLUE, alpha=0.95)
    return frame


# ---------------------------------------------------------------------------
# 08 · column-cascade：三列错时自上而下瀑布 + 外框顺时针接力点
# ---------------------------------------------------------------------------
def eng_three_column_cascade(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    power = np.zeros((H, W), np.float32)
    for k, (xa, xb) in enumerate(p["columns"]):
        d = p["delays"][k]
        u = ease(np.clip((t - d) / (1 - d), 0, 1))
        front = 0.10 * H + 0.82 * H * u
        col = (ctx.X >= xa * W) & (ctx.X < xb * W)
        power += col * ctx.mask * (ctx.Y < front) * 0.92
        if u < 0.99:
            # 列内水平前沿随 y 下落（垂直运动），与整幅横扫无关
            add_hline(ctx, frame, xa * W + 8, xb * W - 8, front, thin=4.0, alpha=0.95)
            add_dot(ctx, frame, (xa + xb) / 2 * W, front, r=12, color=BLUE, alpha=1.0)
    frame = apply_tint(ctx, frame, power, DEEP, 0.95)
    path = rounded_rect_path([0.035, 0.035, 0.965, 0.965], 0.02, W, H, n=140)
    u = ease(t)
    for s in np.linspace(0, u, 70):
        j = min(len(path) - 1, int(s * (len(path) - 1)))
        add_dot(ctx, frame, path[j, 0], path[j, 1], r=4.5, color=BLUE, alpha=0.85)
    head = path[min(len(path) - 1, int(u * (len(path) - 1)))]
    add_dot(ctx, frame, head[0], head[1], r=12, color=BLUE, alpha=1.0)
    return frame


# ---------------------------------------------------------------------------
# 09 · bar-fill：六卡液位由下往上涨 + 弧线接力 + 底部流程链
# ---------------------------------------------------------------------------
def eng_card_level_fill(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    n = p.get("cards", 6)
    xa0, xb0 = p["card_x"]
    ytop, ybot = p["card_top"] * H, p["card_bottom"] * H
    power = np.zeros((H, W), np.float32)
    for k in range(n):
        xa = (xa0 + (xb0 - xa0) * k / n + 0.008) * W
        xb = (xa0 + (xb0 - xa0) * (k + 1) / n - 0.008) * W
        d = k * p.get("stagger", 0.11) * 0.7
        u = ease(np.clip((t - d) / (1 - d), 0, 1))
        level = ybot - (ybot - ytop) * 0.88 * u
        rect = (ctx.X >= xa) & (ctx.X < xb) & (ctx.Y > level) & (ctx.Y < ybot)
        fill = rect * ctx.allow
        frame = apply_tint(ctx, frame, fill * 0.42, BLUE, 1.0)
        power += rect * ctx.mask * 0.85
        add_hline(ctx, frame, xa + 6, xb - 6, level, thin=3.2, alpha=1.0)
        add_dot(ctx, frame, (xa + xb) / 2, level, r=11, color=BLUE, alpha=1.0)
        # 顶部弧线接力
        if t > d:
            sx, sy = 0.5 * W, 0.27 * H
            ex = (xa + xb) / 2
            for s in np.linspace(0, ease(np.clip((t - d) / 0.4, 0, 1)), 14):
                x = sx + (ex - sx) * s
                y = sy + (ytop - sy) * (s ** 1.6)
                add_dot(ctx, frame, x, y, r=2.8, color=BLUE, alpha=0.8)
    frame = apply_tint(ctx, frame, power, DEEP, 0.85)
    if t > 0.80:
        for k in range(5):
            if t > 0.80 + k * 0.035:
                add_dot(ctx, frame, (0.20 + 0.15 * k) * W, 0.855 * H,
                        r=6, color=BLUE, alpha=0.9)
    return frame


# ---------------------------------------------------------------------------
# 10 · loop-relay：外围圆角矩形闭环顺时针跑满一圈 + 中心齿轮环 + 双箭头通电
# ---------------------------------------------------------------------------
def eng_closed_loop_relay(ctx, t, p):
    frame = ctx.arr.copy()
    W, H = ctx.W, ctx.H
    path = rounded_rect_path(p["loop_box"], p["corner_r"], W, H, n=200)
    u = ease(t)
    power = np.zeros((H, W), np.float32)
    for s in np.linspace(0, u, 90):
        j = min(len(path) - 1, int(s * (len(path) - 1)))
        add_dot(ctx, frame, path[j, 0], path[j, 1], r=7.0, color=BLUE, alpha=0.95)
        power += np.exp(-(((ctx.X - path[j, 0]) / 14.0) ** 2
                          + ((ctx.Y - path[j, 1]) / 14.0) ** 2)) * ctx.mask
    frame = apply_tint(ctx, frame, np.clip(power, 0, 1), DEEP, 0.85)
    # 沿闭环的渐变拖尾
    for s in np.linspace(max(0, u - 0.055), u, 10):
        j = min(len(path) - 1, int(s * (len(path) - 1)))
        add_dot(ctx, frame, path[j, 0], path[j, 1],
                r=5 + 9 * (s - (u - 0.055)) / 0.055, color=BLUE, alpha=0.95)
    head = path[min(len(path) - 1, int(u * (len(path) - 1)))]
    add_dot(ctx, frame, head[0], head[1], r=16, color=BLUE, alpha=1.0)
    if t > 0.80:
        gx, gy = p["gear"][0] * W, p["gear"][1] * H
        add_ring(ctx, frame, gx, gy, 0.045 * W * (t - 0.80) / 0.20,
                 thin=2.4, alpha=0.85)
    power = np.zeros((H, W), np.float32)
    for k, (ax, ay) in enumerate(p["arrows"]):
        if t > 0.88 + k * 0.055:
            power += np.exp(-(((ctx.X - ax * W) / (0.035 * W)) ** 2
                              + ((ctx.Y - ay * H) / (0.045 * H)) ** 2)) * ctx.mask * 0.95
    return apply_tint(ctx, frame, power, DEEP, 0.95)


ENGINES = {
    "lane_particles": eng_lane_particles,
    "bezier_relay": eng_bezier_relay,
    "segment_relay": eng_segment_relay,
    "radial_wave": eng_radial_wave,
    "column_injection": eng_column_injection,
    "concentric_rings": eng_concentric_rings,
    "band_draw": eng_band_draw,
    "three_column_cascade": eng_three_column_cascade,
    "card_level_fill": eng_card_level_fill,
    "closed_loop_relay": eng_closed_loop_relay,
}
