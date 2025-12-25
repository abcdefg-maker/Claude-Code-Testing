#!/usr/bin/env python3
"""
╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
│  祖玛 - Zuma Clone  ヾ(≧▽≦*)o                                │
│  经典消除游戏，柔和配色版                                      │
│  包含特殊球、多种轨道、暂停菜单和背景音乐！                      │
╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
"""

import pygame
import math
import random
import sys
import numpy as np
from typing import List, Tuple, Optional

# ╭──────────────────────────────────────────────────────────────╮
# │  初始化 pygame 和音频系统 (๑•̀ㅂ•́)و✧                         │
# │  这是一切的开始，让我们的游戏引擎苏醒吧！                       │
# ╰──────────────────────────────────────────────────────────────╯
pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)


# ╭──────────────────────────────────────────────────────────────╮
# │  音效生成函数 ♪(´▽｀)                                        │
# │  使用 numpy 来合成各种美妙的声音~                             │
# ╰──────────────────────────────────────────────────────────────╯
def create_sound(frequency: float, duration: float, volume: float = 0.3,
                 wave_type: str = 'sine', fade_out: bool = True) -> pygame.mixer.Sound:
    """
    生成合成音效 ♫(ノ゜∇゜)ノ♩

    参数说明：
    - frequency: 频率，决定声音的高低（Hz）
    - duration: 持续时间（秒）
    - volume: 音量大小（0.0 ~ 1.0）
    - wave_type: 波形类型 ('sine' 正弦波, 'square' 方波, 'triangle' 三角波)
    - fade_out: 是否添加淡出效果，让声音更自然~

    返回：pygame.mixer.Sound 对象，可以直接播放哦！
    """
    # 采样率：每秒44100个采样点，这是CD音质的标准 (｡◕‿◕｡)
    sample_rate = 44100
    # 计算总共需要多少个采样点
    n_samples = int(duration * sample_rate)
    # 生成时间轴数组，从0到duration，共n_samples个点
    t = np.linspace(0, duration, n_samples, False)

    # ═══════════════════════════════════════════════════════════
    # 根据波形类型生成不同的声波 ～(つˆДˆ)つ
    # ═══════════════════════════════════════════════════════════
    if wave_type == 'sine':
        # 正弦波：最基础、最柔和的声音，像流水一样顺滑~
        wave = np.sin(2 * np.pi * frequency * t)
    elif wave_type == 'square':
        # 方波：听起来比较"电子"，有点像老式游戏机的声音
        wave = np.sign(np.sin(2 * np.pi * frequency * t))
    elif wave_type == 'triangle':
        # 三角波：介于正弦波和方波之间，声音比较清脆
        wave = 2 * np.abs(2 * (t * frequency - np.floor(t * frequency + 0.5))) - 1
    elif wave_type == 'sawtooth':
        # 锯齿波：有点像电吉他失真的感觉 🎸
        wave = 2 * (t * frequency - np.floor(t * frequency + 0.5))
    else:
        # 默认使用正弦波，最安全的选择~
        wave = np.sin(2 * np.pi * frequency * t)

    # ═══════════════════════════════════════════════════════════
    # 添加淡出效果，让声音结束时不会突然中断 ╰(*°▽°*)╯
    # ═══════════════════════════════════════════════════════════
    if fade_out:
        # 创建一个从1渐变到0的数组，乘以波形就能实现淡出
        fade = np.linspace(1, 0, n_samples)
        wave = wave * fade

    # ═══════════════════════════════════════════════════════════
    # 转换为16位整数音频格式 (◕ᴗ◕✿)
    # 32767 是16位有符号整数的最大值
    # ═══════════════════════════════════════════════════════════
    wave = (wave * volume * 32767).astype(np.int16)

    # 创建立体声：左右声道相同，这样两个耳朵听到一样的声音
    stereo_wave = np.column_stack((wave, wave))

    # 返回可以播放的 Sound 对象！
    return pygame.mixer.Sound(buffer=stereo_wave)


def create_bgm() -> pygame.mixer.Sound:
    """
    创建背景音乐 ♪♫♪ ヽ(・ω・ゞ)

    使用多种频率的正弦波叠加，创造出舒缓的氛围音乐~
    这是一段循环播放的旋律，会让玩家感到放松 (◠‿◠)

    返回：pygame.mixer.Sound 对象
    """
    sample_rate = 44100
    # 背景音乐持续4秒，然后循环播放
    duration = 4.0
    n_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, n_samples, False)

    # ═══════════════════════════════════════════════════════════
    # 创建和弦进行：C -> Am -> F -> G（经典流行和弦）(ﾉ◕ヮ◕)ﾉ*:・ﾟ✧
    # 每个和弦持续1秒
    # ═══════════════════════════════════════════════════════════
    wave = np.zeros(n_samples)

    # 定义音符频率（Hz）- 这些是标准的钢琴音符频率
    notes = {
        'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23,
        'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
        'C5': 523.25, 'E5': 659.25, 'G5': 783.99
    }

    # 和弦定义：每个和弦由三个音符组成（三和弦）
    chords = [
        ['C4', 'E4', 'G4'],   # C大三和弦 - 明亮开朗 ☀️
        ['A4', 'C5', 'E5'],   # Am小三和弦 - 稍微忧郁 🌙
        ['F4', 'A4', 'C5'],   # F大三和弦 - 温暖柔和 🌸
        ['G4', 'B4', 'D4'],   # G大三和弦 - 期待感 ⭐
    ]

    # 每个和弦的采样点数
    samples_per_chord = n_samples // 4

    for chord_idx, chord in enumerate(chords):
        # 计算当前和弦的起始和结束位置
        start = chord_idx * samples_per_chord
        end = start + samples_per_chord
        t_chord = t[start:end] - t[start]  # 重置时间轴

        # 为和弦中的每个音符生成波形并叠加
        for note in chord:
            freq = notes[note]
            # 使用较低的音量，避免叠加后太响
            wave[start:end] += np.sin(2 * np.pi * freq * t_chord) * 0.15

        # 添加低音（比根音低一个八度）
        root_freq = notes[chord[0]] / 2
        wave[start:end] += np.sin(2 * np.pi * root_freq * t_chord) * 0.1

    # ═══════════════════════════════════════════════════════════
    # 添加简单的节奏感：每拍加一点点强调 ♪(^∇^*)
    # ═══════════════════════════════════════════════════════════
    beat_samples = sample_rate // 2  # 每半秒一拍
    for i in range(8):  # 4秒内有8个半拍
        beat_start = i * beat_samples
        beat_end = min(beat_start + sample_rate // 10, n_samples)
        if beat_end > beat_start:
            beat_envelope = np.linspace(0.1, 0, beat_end - beat_start)
            wave[beat_start:beat_end] += beat_envelope * 0.05

    # ═══════════════════════════════════════════════════════════
    # 平滑处理：添加淡入淡出，避免循环时的爆音 (◕‿◕)
    # ═══════════════════════════════════════════════════════════
    fade_samples = sample_rate // 4  # 0.25秒的淡入淡出
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    wave[:fade_samples] *= fade_in
    wave[-fade_samples:] *= fade_out

    # 归一化音量，防止削波失真
    max_val = np.max(np.abs(wave))
    if max_val > 0:
        wave = wave / max_val * 0.3  # 保持较低音量

    # 转换为16位音频
    wave = (wave * 32767).astype(np.int16)
    stereo_wave = np.column_stack((wave, wave))

    return pygame.mixer.Sound(buffer=stereo_wave)


# ╭──────────────────────────────────────────────────────────────╮
# │  创建游戏音效 ♫(ノ゜∇゜)ノ♩                                   │
# │  每个音效都有其独特的用途哦~                                   │
# ╰──────────────────────────────────────────────────────────────╯
SOUNDS = {
    'shoot': create_sound(600, 0.1, 0.2, 'sine'),      # 发射音效：清脆的"噗"
    'match': create_sound(800, 0.15, 0.25, 'sine'),    # 消除音效：悦耳的"叮"
    'combo1': create_sound(900, 0.12, 0.25, 'sine'),   # 连击1：音调上升~
    'combo2': create_sound(1000, 0.12, 0.25, 'sine'),  # 连击2：继续上升~~
    'combo3': create_sound(1100, 0.12, 0.25, 'sine'),  # 连击3：最高音~~~
    'insert': create_sound(400, 0.08, 0.15, 'triangle'),  # 插入音效：低沉的"咚"
    'gameover': create_sound(200, 0.5, 0.3, 'square'),    # 游戏结束：沉重的警告音
    'win': create_sound(700, 0.3, 0.25, 'sine'),       # 胜利音效：欢快的"叮叮~"
    'bomb': create_sound(150, 0.3, 0.35, 'sawtooth'),  # 炸弹爆炸：轰隆隆！💥
    'rainbow': create_sound(1200, 0.2, 0.2, 'sine'),   # 彩虹球：梦幻的"闪~" 🌈
    'slow': create_sound(300, 0.25, 0.2, 'triangle'),  # 减速球：时间慢下来... ⏰
    'pause': create_sound(500, 0.1, 0.15, 'sine'),     # 暂停音效
}

# 创建背景音乐 ♪♫♪
BGM = create_bgm()


# ╭──────────────────────────────────────────────────────────────╮
# │  屏幕和游戏基础设置 (◕‿◕)                                    │
# │  这些常量定义了游戏的基本参数~                                 │
# ╰──────────────────────────────────────────────────────────────╯
SCREEN_WIDTH = 1000   # 屏幕宽度（像素）
SCREEN_HEIGHT = 700   # 屏幕高度（像素）
FPS = 60              # 帧率：每秒60帧，保证流畅的游戏体验！

# ═══════════════════════════════════════════════════════════════
# 球的属性设置 ⚽
# ═══════════════════════════════════════════════════════════════
BALL_RADIUS = 18      # 球的半径（像素）
BALL_SPEED = 0.4      # 球链的移动速度


# ╭──────────────────────────────────────────────────────────────╮
# │  柔和配色方案 🎨 (莫兰迪色系)                                  │
# │  低饱和度的颜色让眼睛更舒适~                                   │
# ╰──────────────────────────────────────────────────────────────╯
COLORS = {
    # 背景色系 - 深灰色调，营造沉稳氛围
    'bg': (45, 52, 54),              # 主背景：深灰色
    'bg_light': (55, 62, 64),        # 浅背景：用于装饰点

    # ═══════════════════════════════════════════════════════════
    # 普通球的颜色（柔和版莫兰迪色系）🔴🔵🟢🟡🟣
    # ═══════════════════════════════════════════════════════════
    'red': (192, 108, 108),          # 柔和红：像玫瑰花瓣
    'blue': (108, 142, 191),         # 柔和蓝：像天空
    'green': (118, 168, 130),        # 柔和绿：像嫩叶
    'yellow': (219, 197, 127),       # 柔和黄：像阳光
    'purple': (158, 128, 178),       # 柔和紫：像薰衣草

    # ═══════════════════════════════════════════════════════════
    # 特殊球的颜色 ✨
    # ═══════════════════════════════════════════════════════════
    'bomb': (80, 80, 80),            # 炸弹球：黑灰色，危险的感觉 💣
    'rainbow': (255, 200, 200),      # 彩虹球：会变色哦 🌈
    'slow': (150, 200, 255),         # 减速球：冰蓝色，冻结时间 ❄️

    # ═══════════════════════════════════════════════════════════
    # UI和装饰元素
    # ═══════════════════════════════════════════════════════════
    'track': (70, 80, 85),           # 轨道颜色：深灰蓝
    'track_border': (90, 100, 105),  # 轨道边框：稍亮一点
    'frog_body': (120, 155, 130),    # 青蛙身体：自然绿
    'frog_dark': (90, 125, 100),     # 青蛙深色部分
    'frog_belly': (180, 195, 175),   # 青蛙肚皮：浅绿色
    'gold': (205, 180, 120),         # 金色：用于高亮和奖励
    'text': (220, 220, 215),         # 主要文字：米白色
    'text_dark': (150, 150, 145),    # 次要文字：灰色
    'white': (255, 255, 255),        # 纯白色
    'hole': (25, 30, 32),            # 洞穴颜色：最深的黑

    # 暂停菜单专用颜色
    'menu_bg': (35, 42, 44),         # 菜单背景：半透明深色
    'menu_button': (80, 90, 95),     # 按钮颜色
    'menu_button_hover': (100, 115, 120),  # 按钮悬停颜色
}

# 普通球的颜色列表（用于随机生成）
BALL_COLORS = ['red', 'blue', 'green', 'yellow', 'purple']

# ═══════════════════════════════════════════════════════════════
# 特殊球类型定义 ✨
# ═══════════════════════════════════════════════════════════════
SPECIAL_BALL_TYPES = ['bomb', 'rainbow', 'slow']

# 特殊球出现概率（0.0 ~ 1.0）
SPECIAL_BALL_CHANCE = 0.08  # 8% 的概率出现特殊球，不要太多~


# ╭──────────────────────────────────────────────────────────────╮
# │  颜色处理工具函数 🎨                                          │
# │  让颜色变深或变浅，用于制作立体效果~                            │
# ╰──────────────────────────────────────────────────────────────╯
def get_darker_color(color: Tuple[int, int, int], factor: float = 0.7) -> Tuple[int, int, int]:
    """
    获取更深的颜色 (´・ω・`)

    参数：
    - color: 原始RGB颜色元组
    - factor: 变暗系数，越小越暗（0.0~1.0）

    返回：变暗后的颜色元组

    原理：将每个颜色分量乘以factor，数值变小就变暗啦~
    """
    return tuple(int(c * factor) for c in color)


def get_lighter_color(color: Tuple[int, int, int], factor: float = 1.3) -> Tuple[int, int, int]:
    """
    获取更浅的颜色 (◕ᴗ◕✿)

    参数：
    - color: 原始RGB颜色元组
    - factor: 变亮系数，越大越亮（>1.0）

    返回：变亮后的颜色元组

    原理：将每个颜色分量乘以factor，但不能超过255哦~
    """
    return tuple(min(255, int(c * factor)) for c in color)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  轨道路径类 Path ～(つˆДˆ)つ                                   │
# │  定义球链移动的轨道形状                                        │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Path:
    """
    轨道路径类 🛤️

    这个类负责管理球链移动的轨道。
    支持多种轨道形状：螺旋形、蛇形、8字形等~

    属性：
    - points: 轨道上所有点的坐标列表
    - path_type: 轨道类型名称
    """

    def __init__(self, path_type: str = 'spiral'):
        """
        初始化轨道 (｡◕‿◕｡)

        参数：
        - path_type: 轨道类型
            - 'spiral': 螺旋形（经典祖玛）
            - 'snake': 蛇形（来回蜿蜒）
            - 'figure8': 8字形（交叉路径）
        """
        self.points: List[Tuple[float, float]] = []
        self.path_type = path_type

        # 根据类型创建对应的轨道
        if path_type == 'spiral':
            self.create_spiral_path()
        elif path_type == 'snake':
            self.create_snake_path()
        elif path_type == 'figure8':
            self.create_figure8_path()
        else:
            # 默认使用螺旋形
            self.create_spiral_path()

    def create_spiral_path(self):
        """
        创建螺旋形轨道 🌀

        这是最经典的祖玛轨道！
        球从外圈开始，一圈一圈向中心移动~
        """
        # 螺旋中心点（屏幕中央）
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        points = []

        # 起始角度（从左上方开始）
        start_angle = math.pi * 1.2

        # ═══════════════════════════════════════════════════════
        # 螺旋参数设置 ╰(*°▽°*)╯
        # ═══════════════════════════════════════════════════════
        max_radius = 280     # 最大半径（外圈）
        min_radius = 80      # 最小半径（内圈）
        turns = 2.5          # 螺旋圈数
        points_per_turn = 100  # 每圈的点数，越多越平滑

        total_points = int(turns * points_per_turn)

        # 生成螺旋上的每个点
        for i in range(total_points):
            # t 从 0 到 1，表示在整个螺旋中的进度
            t = i / total_points

            # 半径从外向内逐渐减小
            radius = max_radius - (max_radius - min_radius) * t

            # 角度不断增加，形成螺旋
            angle = start_angle + t * turns * 2 * math.pi

            # 计算该点的坐标（极坐标转直角坐标）
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))

        self.points = points

    def create_snake_path(self):
        """
        创建蛇形轨道 🐍

        球在屏幕上来回蜿蜒前进~
        像贪吃蛇一样的路径！
        """
        points = []

        # ═══════════════════════════════════════════════════════
        # 蛇形参数设置 (◕ᴗ◕✿)
        # ═══════════════════════════════════════════════════════
        margin = 100          # 距离屏幕边缘的距离
        rows = 5              # 总共几行
        points_per_row = 60   # 每行的点数

        row_height = (SCREEN_HEIGHT - 2 * margin) / (rows - 1)

        for row in range(rows):
            y = margin + row * row_height

            # 奇数行从右向左，偶数行从左向右（形成蛇形）
            if row % 2 == 0:
                # 从左到右 →
                for i in range(points_per_row):
                    t = i / (points_per_row - 1)
                    x = margin + t * (SCREEN_WIDTH - 2 * margin)
                    points.append((x, y))
            else:
                # 从右到左 ←
                for i in range(points_per_row):
                    t = i / (points_per_row - 1)
                    x = (SCREEN_WIDTH - margin) - t * (SCREEN_WIDTH - 2 * margin)
                    points.append((x, y))

            # 添加转弯的过渡点（除了最后一行）
            if row < rows - 1:
                next_y = margin + (row + 1) * row_height
                for i in range(10):
                    t = i / 9
                    y_trans = y + t * (next_y - y)
                    # 转弯处的x坐标
                    if row % 2 == 0:
                        x_trans = SCREEN_WIDTH - margin
                    else:
                        x_trans = margin
                    points.append((x_trans, y_trans))

        self.points = points

    def create_figure8_path(self):
        """
        创建8字形轨道 ∞

        球沿着类似无穷符号的路径移动~
        中间会交叉，非常有趣！
        """
        points = []

        # ═══════════════════════════════════════════════════════
        # 8字形参数设置 (ﾉ◕ヮ◕)ﾉ*:・ﾟ✧
        # ═══════════════════════════════════════════════════════
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        # 8字形由两个圆组成
        radius_x = 200   # 水平方向的半径
        radius_y = 150   # 垂直方向的半径

        total_points = 300  # 总点数

        for i in range(total_points):
            # 参数方程：利萨如曲线 (Lissajous curve)
            # 当比例为 1:2 时形成8字形
            t = (i / total_points) * 2 * math.pi

            x = center_x + radius_x * math.sin(t)
            y = center_y + radius_y * math.sin(2 * t)

            points.append((x, y))

        self.points = points

    def get_position(self, t: float) -> Tuple[float, float]:
        """
        根据参数t获取路径上的位置 📍

        参数：
        - t: 路径参数（可以是小数），表示在路径上的位置

        返回：(x, y) 坐标元组

        原理：使用线性插值，让球在两个点之间平滑移动~
        """
        # 边界处理：如果t超出范围，就返回端点
        if t <= 0:
            return self.points[0]
        if t >= len(self.points) - 1:
            return self.points[-1]

        # 计算整数部分和小数部分
        index = int(t)
        frac = t - index  # 小数部分，用于插值

        if index >= len(self.points) - 1:
            return self.points[-1]

        # 获取当前点和下一个点
        p1 = self.points[index]
        p2 = self.points[index + 1]

        # 线性插值：p1 + (p2 - p1) * frac
        return (p1[0] + (p2[0] - p1[0]) * frac,
                p1[1] + (p2[1] - p1[1]) * frac)

    def get_direction(self, t: float) -> float:
        """
        获取路径在t处的方向角度 🧭

        参数：
        - t: 路径参数

        返回：方向角度（弧度），用于让球面朝正确的方向

        原理：计算两个相邻点之间的角度~
        """
        # 边界处理
        if t <= 0:
            p1, p2 = self.points[0], self.points[1]
        elif t >= len(self.points) - 2:
            p1, p2 = self.points[-2], self.points[-1]
        else:
            index = int(t)
            p1 = self.points[index]
            p2 = self.points[min(index + 1, len(self.points) - 1)]

        # 使用atan2计算角度（自动处理象限）
        return math.atan2(p2[1] - p1[1], p2[0] - p1[0])

    def draw(self, screen):
        """
        绘制轨道 🖌️

        轨道由三层组成，创造出立体效果：
        1. 外层边框（最亮）
        2. 中层阴影
        3. 内层主体（最深）
        """
        # ═══════════════════════════════════════════════════════
        # 第一层：绘制轨道阴影/深度效果
        # ═══════════════════════════════════════════════════════
        for i in range(len(self.points) - 1):
            pygame.draw.line(screen, COLORS['track'],
                           self.points[i], self.points[i + 1], BALL_RADIUS * 3)

        # ═══════════════════════════════════════════════════════
        # 第二层：绘制轨道边缘（稍微亮一点）
        # ═══════════════════════════════════════════════════════
        for i in range(len(self.points) - 1):
            pygame.draw.line(screen, COLORS['track_border'],
                           self.points[i], self.points[i + 1], BALL_RADIUS * 3 + 4)

        # ═══════════════════════════════════════════════════════
        # 第三层：重新绘制内部（覆盖边缘，形成凹槽效果）
        # ═══════════════════════════════════════════════════════
        for i in range(len(self.points) - 1):
            pygame.draw.line(screen, COLORS['track'],
                           self.points[i], self.points[i + 1], BALL_RADIUS * 3 - 2)

        # ═══════════════════════════════════════════════════════
        # 绘制终点洞穴 🕳️
        # 这是球链的目的地，如果球进洞就游戏结束！
        # ═══════════════════════════════════════════════════════
        end = self.points[-1]
        pygame.draw.circle(screen, COLORS['hole'], (int(end[0]), int(end[1])), BALL_RADIUS * 2)
        pygame.draw.circle(screen, COLORS['track_border'], (int(end[0]), int(end[1])), BALL_RADIUS * 2, 3)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  球类 Ball ⚽                                                 │
# │  包含普通球和特殊球的所有逻辑                                   │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Ball:
    """
    球类 ⚽

    这是游戏中最核心的对象之一！
    每个球都有颜色、位置、状态等属性。

    支持的球类型：
    - 普通球：红、蓝、绿、黄、紫
    - 炸弹球 💣：爆炸时消除周围的球
    - 彩虹球 🌈：可以匹配任何颜色
    - 减速球 ❄️：让球链暂时减速
    """

    def __init__(self, color_name: str, t: float = 0, is_special: bool = False):
        """
        初始化球 (｡◕‿◕｡)

        参数：
        - color_name: 球的颜色名称（如 'red', 'bomb', 'rainbow'）
        - t: 在轨道上的初始位置参数
        - is_special: 是否为特殊球
        """
        self.color_name = color_name
        self.is_special = is_special or color_name in SPECIAL_BALL_TYPES

        # 根据类型设置颜色
        if color_name in COLORS:
            self.color = COLORS[color_name]
        else:
            self.color = COLORS['white']  # 默认白色

        # ═══════════════════════════════════════════════════════
        # 位置和移动相关属性
        # ═══════════════════════════════════════════════════════
        self.t = t                    # 当前在路径上的位置参数
        self.x = 0                    # 当前x坐标（像素）
        self.y = 0                    # 当前y坐标（像素）
        self.target_t = t             # 目标位置（用于平滑移动）
        self.inserting = False        # 是否正在被插入

        # ═══════════════════════════════════════════════════════
        # 消除动画相关属性
        # ═══════════════════════════════════════════════════════
        self.removing = False         # 是否正在被消除
        self.remove_timer = 0         # 消除动画计时器
        self.scale = 1.0              # 缩放比例（用于消除动画）

        # ═══════════════════════════════════════════════════════
        # 彩虹球专用：颜色变换计时器 🌈
        # ═══════════════════════════════════════════════════════
        self.rainbow_timer = 0
        self.rainbow_index = 0

    def update(self, path: Path) -> bool:
        """
        更新球的状态 🔄

        参数：
        - path: 轨道对象，用于计算位置

        返回：
        - True: 球应该被移除（消除动画完成）
        - False: 球还在
        """
        # ═══════════════════════════════════════════════════════
        # 消除动画：球逐渐缩小直到消失 ✨
        # ═══════════════════════════════════════════════════════
        if self.removing:
            self.remove_timer += 1
            # 15帧内从1缩小到0
            self.scale = max(0, 1 - self.remove_timer / 15)
            return self.remove_timer >= 15  # 动画完成后返回True

        # ═══════════════════════════════════════════════════════
        # 平滑移动：让球缓缓移动到目标位置，而不是瞬移
        # ═══════════════════════════════════════════════════════
        if abs(self.t - self.target_t) > 0.1:
            # 使用插值，每帧移动20%的距离
            self.t += (self.target_t - self.t) * 0.2
        else:
            self.t = self.target_t

        # 根据t值从路径获取实际坐标
        self.x, self.y = path.get_position(self.t)

        # ═══════════════════════════════════════════════════════
        # 彩虹球颜色变换效果 🌈
        # ═══════════════════════════════════════════════════════
        if self.color_name == 'rainbow':
            self.rainbow_timer += 1
            if self.rainbow_timer >= 10:  # 每10帧换一次颜色
                self.rainbow_timer = 0
                self.rainbow_index = (self.rainbow_index + 1) % len(BALL_COLORS)
                # 混合白色和当前颜色，形成柔和的变色效果
                base_color = COLORS[BALL_COLORS[self.rainbow_index]]
                self.color = tuple((c + 255) // 2 for c in base_color)

        return False

    def draw(self, screen):
        """
        绘制球 🎨

        球由多层组成，创造出立体光泽效果：
        1. 阴影层
        2. 主体层
        3. 高光层
        4. 边缘线

        特殊球还有额外的装饰！
        """
        # 如果完全缩小了就不绘制
        if self.scale <= 0:
            return

        # 计算当前半径（考虑缩放动画）
        radius = int(BALL_RADIUS * self.scale)
        x, y = int(self.x), int(self.y)

        # ═══════════════════════════════════════════════════════
        # 第一层：球体阴影（在右下方）
        # ═══════════════════════════════════════════════════════
        shadow_color = get_darker_color(self.color, 0.5)
        pygame.draw.circle(screen, shadow_color, (x + 3, y + 3), radius)

        # ═══════════════════════════════════════════════════════
        # 第二层：球体主体
        # ═══════════════════════════════════════════════════════
        pygame.draw.circle(screen, self.color, (x, y), radius)

        # ═══════════════════════════════════════════════════════
        # 第三层：球体高光（在左上方，模拟光照）
        # ═══════════════════════════════════════════════════════
        highlight = get_lighter_color(self.color, 1.4)
        pygame.draw.circle(screen, highlight, (x - radius//3, y - radius//3), radius//3)

        # ═══════════════════════════════════════════════════════
        # 第四层：边缘线（增加立体感）
        # ═══════════════════════════════════════════════════════
        edge_color = get_darker_color(self.color, 0.8)
        pygame.draw.circle(screen, edge_color, (x, y), radius, 2)

        # ═══════════════════════════════════════════════════════
        # 特殊球的额外装饰 ✨
        # ═══════════════════════════════════════════════════════
        if self.color_name == 'bomb':
            # 炸弹球：画一个导火索 💣
            pygame.draw.line(screen, COLORS['gold'],
                           (x, y - radius), (x + 5, y - radius - 8), 3)
            # 火花
            pygame.draw.circle(screen, COLORS['yellow'],
                             (x + 5, y - radius - 10), 4)
            pygame.draw.circle(screen, COLORS['red'],
                             (x + 5, y - radius - 10), 2)

        elif self.color_name == 'rainbow':
            # 彩虹球：画彩色光环 🌈
            for i, color_name in enumerate(BALL_COLORS[:4]):
                angle = (self.rainbow_timer / 10 + i * 0.5) * math.pi
                ring_x = x + int(math.cos(angle) * radius * 0.6)
                ring_y = y + int(math.sin(angle) * radius * 0.6)
                pygame.draw.circle(screen, COLORS[color_name], (ring_x, ring_y), 3)

        elif self.color_name == 'slow':
            # 减速球：画雪花图案 ❄️
            for i in range(6):
                angle = i * math.pi / 3
                end_x = x + int(math.cos(angle) * radius * 0.7)
                end_y = y + int(math.sin(angle) * radius * 0.7)
                pygame.draw.line(screen, COLORS['white'], (x, y), (end_x, end_y), 2)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  发射中的球类 ShootingBall 🚀                                  │
# │  玩家发射出去、正在飞行中的球                                   │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class ShootingBall:
    """
    发射中的球类 🚀

    当玩家点击鼠标时，青蛙会发射一个球。
    这个类管理飞行中的球的运动和碰撞检测。
    """

    def __init__(self, x: float, y: float, angle: float, color_name: str):
        """
        初始化发射的球 (ノ>ω<)ノ

        参数：
        - x, y: 发射起始位置
        - angle: 发射角度（弧度）
        - color_name: 球的颜色名称
        """
        self.x = x
        self.y = y
        self.color_name = color_name
        self.is_special = color_name in SPECIAL_BALL_TYPES

        # 获取颜色
        if color_name in COLORS:
            self.color = COLORS[color_name]
        else:
            self.color = COLORS['white']

        # ═══════════════════════════════════════════════════════
        # 速度分量计算：用三角函数分解速度到x和y方向
        # ═══════════════════════════════════════════════════════
        self.speed = 15  # 飞行速度（像素/帧）
        self.vx = math.cos(angle) * self.speed  # x方向速度分量
        self.vy = math.sin(angle) * self.speed  # y方向速度分量

        self.alive = True  # 球是否还在飞行中

        # 彩虹球动画
        self.rainbow_timer = 0
        self.rainbow_index = 0

    def update(self):
        """
        更新飞行中的球 🔄

        每帧调用一次，更新位置并检查是否飞出屏幕
        """
        # 根据速度更新位置
        self.x += self.vx
        self.y += self.vy

        # ═══════════════════════════════════════════════════════
        # 边界检测：如果飞出屏幕就标记为死亡
        # ═══════════════════════════════════════════════════════
        if (self.x < -BALL_RADIUS or self.x > SCREEN_WIDTH + BALL_RADIUS or
            self.y < -BALL_RADIUS or self.y > SCREEN_HEIGHT + BALL_RADIUS):
            self.alive = False

        # 彩虹球颜色变换
        if self.color_name == 'rainbow':
            self.rainbow_timer += 1
            if self.rainbow_timer >= 5:
                self.rainbow_timer = 0
                self.rainbow_index = (self.rainbow_index + 1) % len(BALL_COLORS)
                base_color = COLORS[BALL_COLORS[self.rainbow_index]]
                self.color = tuple((c + 255) // 2 for c in base_color)

    def draw(self, screen):
        """
        绘制飞行中的球 🎨

        与普通球类似，但带有一点运动模糊效果~
        """
        x, y = int(self.x), int(self.y)

        # 阴影
        shadow = get_darker_color(self.color, 0.5)
        pygame.draw.circle(screen, shadow, (x + 2, y + 2), BALL_RADIUS)

        # 主体
        pygame.draw.circle(screen, self.color, (x, y), BALL_RADIUS)

        # 高光
        highlight = get_lighter_color(self.color, 1.4)
        pygame.draw.circle(screen, highlight, (x - 5, y - 5), 5)

        # ═══════════════════════════════════════════════════════
        # 特殊球装饰
        # ═══════════════════════════════════════════════════════
        if self.color_name == 'bomb':
            # 炸弹导火索
            pygame.draw.line(screen, COLORS['gold'],
                           (x, y - BALL_RADIUS), (x + 5, y - BALL_RADIUS - 8), 3)
            pygame.draw.circle(screen, COLORS['yellow'],
                             (x + 5, y - BALL_RADIUS - 10), 4)
        elif self.color_name == 'slow':
            # 雪花图案
            for i in range(6):
                angle = i * math.pi / 3 + self.rainbow_timer * 0.1
                end_x = x + int(math.cos(angle) * BALL_RADIUS * 0.7)
                end_y = y + int(math.sin(angle) * BALL_RADIUS * 0.7)
                pygame.draw.line(screen, COLORS['white'], (x, y), (end_x, end_y), 2)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  青蛙发射器类 Frog 🐸                                          │
# │  玩家控制的角色，负责发射球                                     │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Frog:
    """
    青蛙发射器类 🐸

    这是玩家控制的角色！
    青蛙会跟随鼠标转向，点击时发射嘴里的球。

    特点：
    - 可爱的外观设计
    - 眼睛会眨眼和跟随鼠标
    - 显示当前球和下一个球的预览
    """

    def __init__(self, x: float, y: float):
        """
        初始化青蛙 ヾ(≧▽≦*)o

        参数：
        - x, y: 青蛙的中心位置（通常在屏幕中央）
        """
        self.x = x
        self.y = y
        self.angle = 0  # 青蛙朝向的角度

        # ═══════════════════════════════════════════════════════
        # 球的管理：当前球和下一个球
        # ═══════════════════════════════════════════════════════
        self.current_ball = self._get_random_ball()
        self.next_ball = self._get_random_ball()

        self.shoot_cooldown = 0   # 发射冷却计时器（防止连续发射太快）
        self.eye_blink = 0        # 眨眼动画计时器

    def _get_random_ball(self) -> str:
        """
        随机获取一个球的颜色 🎲

        有小概率获得特殊球哦~

        返回：球的颜色名称
        """
        if random.random() < SPECIAL_BALL_CHANCE:
            return random.choice(SPECIAL_BALL_TYPES)
        return random.choice(BALL_COLORS)

    def update(self, mouse_pos: Tuple[int, int]):
        """
        更新青蛙状态 🔄

        参数：
        - mouse_pos: 鼠标位置，青蛙会朝向这个方向
        """
        # 计算青蛙到鼠标的角度
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.atan2(dy, dx)

        # 更新发射冷却
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # ═══════════════════════════════════════════════════════
        # 眨眼动画：每180帧眨一次眼 (◕‿◕)
        # ═══════════════════════════════════════════════════════
        self.eye_blink += 1
        if self.eye_blink > 180:
            self.eye_blink = 0

    def shoot(self) -> Optional[ShootingBall]:
        """
        发射球 🚀

        返回：
        - ShootingBall对象：如果成功发射
        - None：如果还在冷却中
        """
        # 检查冷却
        if self.shoot_cooldown > 0:
            return None

        # 设置冷却时间（15帧，约0.25秒）
        self.shoot_cooldown = 15

        # 播放发射音效
        SOUNDS['shoot'].play()

        # ═══════════════════════════════════════════════════════
        # 计算发射位置：从青蛙嘴巴发射
        # ═══════════════════════════════════════════════════════
        shoot_x = self.x + math.cos(self.angle) * 40
        shoot_y = self.y + math.sin(self.angle) * 40

        # 创建发射的球
        ball = ShootingBall(shoot_x, shoot_y, self.angle, self.current_ball)

        # ═══════════════════════════════════════════════════════
        # 切换到下一个球
        # ═══════════════════════════════════════════════════════
        self.current_ball = self.next_ball
        self.next_ball = self._get_random_ball()

        return ball

    def swap_balls(self):
        """
        交换当前球和下一个球 🔄

        右键点击时调用，让玩家可以选择想要发射的球~
        """
        self.current_ball, self.next_ball = self.next_ball, self.current_ball

    def draw(self, screen):
        """
        绘制青蛙 🎨

        青蛙由多个部分组成：
        - 身体（圆形主体）
        - 肚皮（椭圆形）
        - 眼睛（会眨眼和转动）
        - 嘴巴（显示当前球）
        - 下一个球预览
        """
        x, y = int(self.x), int(self.y)

        # ═══════════════════════════════════════════════════════
        # 身体底座（阴影效果）
        # ═══════════════════════════════════════════════════════
        pygame.draw.circle(screen, COLORS['frog_dark'], (x, y + 5), 45)
        pygame.draw.circle(screen, COLORS['frog_body'], (x, y), 45)

        # ═══════════════════════════════════════════════════════
        # 肚皮（浅色椭圆）
        # ═══════════════════════════════════════════════════════
        pygame.draw.ellipse(screen, COLORS['frog_belly'],
                          (x - 25, y - 10, 50, 40))

        # ═══════════════════════════════════════════════════════
        # 眼睛位置（根据朝向调整）
        # ═══════════════════════════════════════════════════════
        eye_offset = 25
        left_eye_angle = self.angle + 0.5
        right_eye_angle = self.angle - 0.5

        left_eye_x = x + math.cos(left_eye_angle) * eye_offset
        left_eye_y = y + math.sin(left_eye_angle) * eye_offset - 10
        right_eye_x = x + math.cos(right_eye_angle) * eye_offset
        right_eye_y = y + math.sin(right_eye_angle) * eye_offset - 10

        # ═══════════════════════════════════════════════════════
        # 绘制眼睛（会眨眼哦！）
        # ═══════════════════════════════════════════════════════
        eye_open = self.eye_blink < 170 or self.eye_blink > 175

        for ex, ey in [(left_eye_x, left_eye_y), (right_eye_x, right_eye_y)]:
            # 眼白
            pygame.draw.circle(screen, COLORS['white'], (int(ex), int(ey)), 12)
            if eye_open:
                # 瞳孔朝向鼠标方向
                pupil_x = ex + math.cos(self.angle) * 4
                pupil_y = ey + math.sin(self.angle) * 4
                pygame.draw.circle(screen, (40, 40, 40), (int(pupil_x), int(pupil_y)), 6)
            else:
                # 闭眼时画一条线
                pygame.draw.line(screen, (40, 40, 40),
                               (int(ex) - 8, int(ey)), (int(ex) + 8, int(ey)), 2)

        # ═══════════════════════════════════════════════════════
        # 嘴巴/发射口（显示当前球）
        # ═══════════════════════════════════════════════════════
        mouth_x = x + math.cos(self.angle) * 35
        mouth_y = y + math.sin(self.angle) * 35

        # 当前球预览
        if self.current_ball in COLORS:
            ball_color = COLORS[self.current_ball]
        else:
            ball_color = COLORS['white']

        pygame.draw.circle(screen, get_darker_color(ball_color, 0.7),
                         (int(mouth_x), int(mouth_y)), BALL_RADIUS + 2)
        pygame.draw.circle(screen, ball_color,
                         (int(mouth_x), int(mouth_y)), BALL_RADIUS - 2)

        # 特殊球装饰
        if self.current_ball == 'bomb':
            pygame.draw.circle(screen, COLORS['gold'],
                             (int(mouth_x), int(mouth_y) - BALL_RADIUS), 4)
        elif self.current_ball == 'slow':
            pygame.draw.circle(screen, COLORS['white'],
                             (int(mouth_x), int(mouth_y)), 4)

        # ═══════════════════════════════════════════════════════
        # 下一个球预览（在青蛙旁边显示）
        # ═══════════════════════════════════════════════════════
        next_x = x - 60
        next_y = y + 40
        pygame.draw.circle(screen, COLORS['bg_light'], (next_x, next_y), BALL_RADIUS + 4)
        if self.next_ball in COLORS:
            pygame.draw.circle(screen, COLORS[self.next_ball], (next_x, next_y), BALL_RADIUS - 4)

        # 提示文字
        font = pygame.font.Font(None, 20)
        hint = font.render("Next", True, COLORS['text_dark'])
        screen.blit(hint, (next_x - 15, next_y + 25))

        # 右键交换提示
        swap_hint = font.render("Right-click: Swap", True, COLORS['text_dark'])
        screen.blit(swap_hint, (x - 75, y + 70))


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  粒子效果类 Particle ✨                                        │
# │  用于消除时的视觉效果                                          │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Particle:
    """
    粒子效果类 ✨

    当球被消除时，会产生漂亮的粒子效果！
    粒子会四散飞舞然后逐渐消失~
    """

    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        """
        初始化粒子 (ﾉ◕ヮ◕)ﾉ*:・ﾟ✧

        参数：
        - x, y: 粒子起始位置
        - color: 粒子颜色
        """
        self.x = x
        self.y = y
        self.color = color

        # ═══════════════════════════════════════════════════════
        # 随机速度和方向（四散飞溅效果）
        # ═══════════════════════════════════════════════════════
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

        # 生命周期
        self.life = random.randint(20, 40)
        self.max_life = self.life

    def update(self) -> bool:
        """
        更新粒子状态 🔄

        返回：True表示粒子应该被移除
        """
        # 更新位置
        self.x += self.vx
        self.y += self.vy

        # 模拟重力：y方向速度逐渐增加
        self.vy += 0.1

        # 减少生命值
        self.life -= 1

        return self.life <= 0

    def draw(self, screen):
        """
        绘制粒子 🎨

        粒子会随着生命值减少而变小变淡~
        """
        # 计算透明度（用大小表示）
        alpha = self.life / self.max_life
        radius = int(4 * alpha)

        if radius > 0:
            pygame.draw.circle(screen, self.color,
                             (int(self.x), int(self.y)), radius)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  按钮类 Button 🔘                                             │
# │  用于暂停菜单等UI界面                                          │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Button:
    """
    按钮类 🔘

    可点击的UI按钮，支持悬停效果~
    """

    def __init__(self, x: int, y: int, width: int, height: int, text: str):
        """
        初始化按钮 (◕ᴗ◕✿)

        参数：
        - x, y: 按钮左上角位置
        - width, height: 按钮尺寸
        - text: 按钮文字
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.hovered = False  # 鼠标是否悬停在按钮上

    def update(self, mouse_pos: Tuple[int, int]):
        """
        更新按钮状态 🔄

        检测鼠标是否悬停在按钮上
        """
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos: Tuple[int, int], mouse_clicked: bool) -> bool:
        """
        检测按钮是否被点击 🖱️

        返回：True表示按钮被点击了
        """
        return self.hovered and mouse_clicked

    def draw(self, screen, font):
        """
        绘制按钮 🎨

        悬停时会变亮~
        """
        # 选择颜色（悬停时更亮）
        color = COLORS['menu_button_hover'] if self.hovered else COLORS['menu_button']

        # 绘制按钮背景
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, COLORS['text_dark'], self.rect, 2, border_radius=10)

        # 绘制文字
        text_surface = font.render(self.text, True, COLORS['text'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  主游戏类 Game 🎮                                              │
# │  管理整个游戏的运行                                            │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
class Game:
    """
    主游戏类 🎮

    这是整个游戏的核心！负责：
    - 游戏循环
    - 状态管理（菜单、游戏中、暂停、游戏结束、胜利）
    - 输入处理
    - 渲染画面
    - 音效和音乐播放
    """

    def __init__(self):
        """
        初始化游戏 ヾ(≧▽≦*)o

        创建窗口、加载资源、初始化各种管理器~
        """
        # ═══════════════════════════════════════════════════════
        # 创建游戏窗口
        # ═══════════════════════════════════════════════════════
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Zuma - 祖玛 🐸")
        self.clock = pygame.time.Clock()

        # ═══════════════════════════════════════════════════════
        # 加载字体
        # ═══════════════════════════════════════════════════════
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)

        # ═══════════════════════════════════════════════════════
        # 游戏状态
        # ═══════════════════════════════════════════════════════
        self.state = 'menu'  # 可能的状态：menu, playing, paused, gameover, win
        self.score = 0
        self.combo = 0
        self.level = 1

        # ═══════════════════════════════════════════════════════
        # 游戏设置（可在暂停菜单中调整）
        # ═══════════════════════════════════════════════════════
        self.settings = {
            'bgm_on': True,        # 背景音乐开关
            'sfx_on': True,        # 音效开关
            'path_type': 'spiral'  # 轨道类型
        }

        # ═══════════════════════════════════════════════════════
        # 游戏对象
        # ═══════════════════════════════════════════════════════
        self.path = Path()
        self.frog = None
        self.balls: List[Ball] = []
        self.shooting_balls: List[ShootingBall] = []
        self.particles: List[Particle] = []

        # ═══════════════════════════════════════════════════════
        # 游戏进程控制
        # ═══════════════════════════════════════════════════════
        self.spawn_timer = 0      # 生成新球的计时器
        self.spawn_delay = 60     # 生成间隔（帧数）
        self.balls_to_spawn = 0   # 剩余需要生成的球数
        self.game_speed = 1.0     # 游戏速度倍率
        self.slow_timer = 0       # 减速效果计时器

        # ═══════════════════════════════════════════════════════
        # 暂停菜单按钮
        # ═══════════════════════════════════════════════════════
        button_width = 200
        button_height = 50
        button_x = SCREEN_WIDTH // 2 - button_width // 2

        self.pause_buttons = [
            Button(button_x, 250, button_width, button_height, "Continue"),
            Button(button_x, 320, button_width, button_height, "Toggle BGM"),
            Button(button_x, 390, button_width, button_height, "Toggle SFX"),
            Button(button_x, 460, button_width, button_height, "Change Track"),
            Button(button_x, 530, button_width, button_height, "Main Menu"),
        ]

        # 轨道类型列表（用于切换）
        self.path_types = ['spiral', 'snake', 'figure8']
        self.path_type_index = 0

        # 开始播放背景音乐
        self.bgm_channel = None
        self._start_bgm()

    def _start_bgm(self):
        """
        开始播放背景音乐 ♪♫♪
        """
        if self.settings['bgm_on']:
            # 使用-1表示无限循环
            self.bgm_channel = BGM.play(-1)

    def _stop_bgm(self):
        """
        停止背景音乐 🔇
        """
        if self.bgm_channel:
            self.bgm_channel.stop()

    def _play_sound(self, sound_name: str):
        """
        播放音效 🔊

        参数：
        - sound_name: 音效名称（SOUNDS字典的键）
        """
        if self.settings['sfx_on'] and sound_name in SOUNDS:
            SOUNDS[sound_name].play()

    def init_game(self):
        """
        初始化/重置游戏 🔄

        开始新游戏或新关卡时调用~
        """
        # 使用当前设置的轨道类型
        self.path = Path(self.settings['path_type'])

        # 创建青蛙（在屏幕中央）
        self.frog = Frog(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        # 清空所有列表
        self.balls = []
        self.shooting_balls = []
        self.particles = []

        # 重置分数和连击
        self.score = 0
        self.combo = 0

        # 重置计时器
        self.spawn_timer = 0
        self.slow_timer = 0

        # 根据关卡设置难度
        self.balls_to_spawn = 30 + self.level * 10  # 每关增加10个球
        self.game_speed = 1.0 + (self.level - 1) * 0.2  # 每关速度增加20%

        # ═══════════════════════════════════════════════════════
        # 初始生成一些球，让游戏一开始就有东西可以打
        # ═══════════════════════════════════════════════════════
        for i in range(10):
            color = random.choice(BALL_COLORS)
            ball = Ball(color, -i * (BALL_RADIUS * 2 + 2) / 3)
            ball.target_t = ball.t
            self.balls.append(ball)

    def spawn_ball(self):
        """
        在球链开头生成新球 ⚽

        有小概率生成特殊球哦~
        """
        if self.balls_to_spawn <= 0:
            return

        self.balls_to_spawn -= 1

        # 随机决定是普通球还是特殊球
        if random.random() < SPECIAL_BALL_CHANCE:
            color = random.choice(SPECIAL_BALL_TYPES)
        else:
            color = random.choice(BALL_COLORS)

        # ═══════════════════════════════════════════════════════
        # 计算新球的位置（在链条开头）
        # ═══════════════════════════════════════════════════════
        new_t = -BALL_RADIUS * 2
        if self.balls:
            new_t = self.balls[0].t - BALL_RADIUS * 2.2

        ball = Ball(color, new_t)
        ball.target_t = new_t
        self.balls.insert(0, ball)  # 插入到列表开头

    def update_balls(self):
        """
        更新球链的移动 🔄

        所有球会沿着轨道向终点移动~
        """
        if not self.balls:
            return

        # ═══════════════════════════════════════════════════════
        # 计算当前速度（考虑减速效果）
        # ═══════════════════════════════════════════════════════
        current_speed = BALL_SPEED * self.game_speed
        if self.slow_timer > 0:
            current_speed *= 0.3  # 减速效果：速度降为30%
            self.slow_timer -= 1

        # 移动所有球
        for ball in self.balls:
            ball.target_t += current_speed

        # ═══════════════════════════════════════════════════════
        # 更新每个球的位置和状态
        # ═══════════════════════════════════════════════════════
        balls_to_remove = []
        for ball in self.balls:
            if ball.update(self.path):
                balls_to_remove.append(ball)

        # 移除已完成消除动画的球
        for ball in balls_to_remove:
            self.balls.remove(ball)

        # ═══════════════════════════════════════════════════════
        # 检查是否有球到达终点（游戏结束条件）
        # ═══════════════════════════════════════════════════════
        if self.balls:
            last_ball = self.balls[-1]
            if last_ball.t >= len(self.path.points) - 5:
                self.state = 'gameover'
                self._play_sound('gameover')

    def check_collision(self, shooting_ball: ShootingBall) -> int:
        """
        检查发射球与球链的碰撞 💥

        参数：
        - shooting_ball: 正在飞行的球

        返回：
        - 碰撞位置的索引，-1表示没有碰撞
        """
        for i, ball in enumerate(self.balls):
            dx = shooting_ball.x - ball.x
            dy = shooting_ball.y - ball.y
            dist = math.sqrt(dx * dx + dy * dy)

            # 两球距离小于直径时发生碰撞
            if dist < BALL_RADIUS * 2:
                return i
        return -1

    def insert_ball(self, index: int, color_name: str):
        """
        在指定位置插入球 📍

        参数：
        - index: 插入位置
        - color_name: 球的颜色名称
        """
        if index < 0 or index >= len(self.balls):
            return

        target_ball = self.balls[index]

        # 创建新球并插入
        is_special = color_name in SPECIAL_BALL_TYPES
        new_ball = Ball(color_name, target_ball.t, is_special)
        new_ball.target_t = target_ball.t

        self.balls.insert(index, new_ball)

        # 播放插入音效
        self._play_sound('insert')

        # ═══════════════════════════════════════════════════════
        # 后面的球往后移动，腾出空间
        # ═══════════════════════════════════════════════════════
        for i in range(index + 1, len(self.balls)):
            self.balls[i].target_t += BALL_RADIUS * 2.2

        # ═══════════════════════════════════════════════════════
        # 处理特殊球效果
        # ═══════════════════════════════════════════════════════
        if color_name == 'bomb':
            self._trigger_bomb(index)
        elif color_name == 'slow':
            self._trigger_slow()
        elif color_name == 'rainbow':
            self._trigger_rainbow(index)
        else:
            # 普通球：检查消除
            self.check_matches(index)

    def _trigger_bomb(self, index: int):
        """
        触发炸弹球效果 💣💥

        爆炸会消除周围的5个球！
        """
        self._play_sound('bomb')

        # 确定爆炸范围：前后各2个球
        start = max(0, index - 2)
        end = min(len(self.balls), index + 3)

        # 标记这些球为消除状态
        for i in range(start, end):
            ball = self.balls[i]
            # 创建粒子效果
            for _ in range(12):
                self.particles.append(Particle(ball.x, ball.y, ball.color))
            ball.removing = True

        # 加分
        self.score += (end - start) * 15

    def _trigger_slow(self):
        """
        触发减速球效果 ❄️

        让球链慢下来3秒！
        """
        self._play_sound('slow')
        self.slow_timer = 180  # 3秒 = 180帧

        # 加分
        self.score += 20

    def _trigger_rainbow(self, index: int):
        """
        触发彩虹球效果 🌈

        彩虹球可以匹配相邻的任何颜色！
        """
        self._play_sound('rainbow')

        # 检查两边的球，选择更多的颜色来匹配
        left_color = None
        right_color = None
        left_count = 0
        right_count = 0

        # 检查左边
        if index > 0:
            left_color = self.balls[index - 1].color_name
            if left_color not in SPECIAL_BALL_TYPES:
                i = index - 1
                while i >= 0 and self.balls[i].color_name == left_color:
                    left_count += 1
                    i -= 1

        # 检查右边
        if index < len(self.balls) - 1:
            right_color = self.balls[index + 1].color_name
            if right_color not in SPECIAL_BALL_TYPES:
                i = index + 1
                while i < len(self.balls) and self.balls[i].color_name == right_color:
                    right_count += 1
                    i += 1

        # 选择更多的颜色
        if left_count >= right_count and left_color and left_color not in SPECIAL_BALL_TYPES:
            self.balls[index].color_name = left_color
            self.balls[index].color = COLORS[left_color]
        elif right_color and right_color not in SPECIAL_BALL_TYPES:
            self.balls[index].color_name = right_color
            self.balls[index].color = COLORS[right_color]

        # 检查消除
        self.check_matches(index)

    def check_matches(self, start_index: int):
        """
        检查从某位置开始的消除 ✨

        如果有3个以上同色球相连，就消除它们！
        """
        if start_index < 0 or start_index >= len(self.balls):
            return

        color = self.balls[start_index].color_name

        # 特殊球不参与颜色匹配（除了彩虹球变色后）
        if color in SPECIAL_BALL_TYPES:
            return

        # ═══════════════════════════════════════════════════════
        # 找到所有相连的同色球
        # ═══════════════════════════════════════════════════════
        left = start_index
        right = start_index

        # 向左扩展
        while left > 0 and self.balls[left - 1].color_name == color:
            left -= 1
        # 向右扩展
        while right < len(self.balls) - 1 and self.balls[right + 1].color_name == color:
            right += 1

        match_count = right - left + 1

        # ═══════════════════════════════════════════════════════
        # 3个以上同色球可以消除！
        # ═══════════════════════════════════════════════════════
        if match_count >= 3:
            # 创建粒子效果
            for i in range(left, right + 1):
                ball = self.balls[i]
                for _ in range(8):
                    self.particles.append(Particle(ball.x, ball.y, ball.color))

            # 标记为消除状态
            for i in range(left, right + 1):
                self.balls[i].removing = True

            # ═══════════════════════════════════════════════════
            # 计分（连击加成）
            # ═══════════════════════════════════════════════════
            self.combo += 1
            self.score += match_count * 10 * self.combo

            # 播放音效（根据连击数选择不同音效）
            if self.combo == 1:
                self._play_sound('match')
            elif self.combo == 2:
                self._play_sound('combo1')
            elif self.combo == 3:
                self._play_sound('combo2')
            else:
                self._play_sound('combo3')

            # 设置延迟检查连锁反应的定时器
            pygame.time.set_timer(pygame.USEREVENT + 1, 300)

    def process_removals(self):
        """
        处理球的移除和链条合并 🔄

        当消除动画完成后，处理球链的重新连接~
        """
        # 移除动画完成的球
        self.balls = [b for b in self.balls if not (b.removing and b.scale <= 0)]

        # ═══════════════════════════════════════════════════════
        # 重新排列球的位置（让球链紧凑）
        # ═══════════════════════════════════════════════════════
        if self.balls:
            base_t = None
            for i, ball in enumerate(self.balls):
                if not ball.removing:
                    if base_t is None:
                        base_t = ball.t
                    else:
                        expected_t = base_t + (BALL_RADIUS * 2.2)
                        if ball.target_t > expected_t + 1:
                            ball.target_t = expected_t
                        base_t = ball.target_t

        # ═══════════════════════════════════════════════════════
        # 检查连锁反应
        # ═══════════════════════════════════════════════════════
        if self.combo > 0:
            for i in range(len(self.balls) - 1):
                if (not self.balls[i].removing and not self.balls[i + 1].removing and
                    self.balls[i].color_name == self.balls[i + 1].color_name and
                    self.balls[i].color_name not in SPECIAL_BALL_TYPES):
                    self.check_matches(i)
                    return
            # 没有新的匹配，重置连击
            self.combo = 0

    def update_game(self):
        """
        更新游戏状态（每帧调用）🔄

        这是游戏的心跳！负责更新所有游戏对象~
        """
        mouse_pos = pygame.mouse.get_pos()
        self.frog.update(mouse_pos)

        # ═══════════════════════════════════════════════════════
        # 生成新球
        # ═══════════════════════════════════════════════════════
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_delay and self.balls_to_spawn > 0:
            self.spawn_timer = 0
            self.spawn_ball()

        # 更新球链
        self.update_balls()

        # ═══════════════════════════════════════════════════════
        # 更新发射的球
        # ═══════════════════════════════════════════════════════
        for sb in self.shooting_balls[:]:
            sb.update()
            if not sb.alive:
                self.shooting_balls.remove(sb)
                continue

            # 检查碰撞
            hit_index = self.check_collision(sb)
            if hit_index >= 0:
                self.insert_ball(hit_index, sb.color_name)
                self.shooting_balls.remove(sb)

        # 处理移除
        self.process_removals()

        # 更新粒子
        self.particles = [p for p in self.particles if not p.update()]

        # ═══════════════════════════════════════════════════════
        # 检查胜利条件：没有待生成的球，也没有在场的球
        # ═══════════════════════════════════════════════════════
        if self.balls_to_spawn <= 0 and len(self.balls) == 0:
            self.state = 'win'
            self._play_sound('win')

    def draw_background(self):
        """
        绘制背景 🌌

        深色背景加上装饰性小点~
        """
        self.screen.fill(COLORS['bg'])

        # 装饰性图案：小点阵
        for i in range(0, SCREEN_WIDTH, 60):
            for j in range(0, SCREEN_HEIGHT, 60):
                pygame.draw.circle(self.screen, COLORS['bg_light'],
                                 (i + 30, j + 30), 2)

    def draw_hud(self):
        """
        绘制HUD（抬头显示）📊

        显示分数、连击、剩余球数等信息~
        """
        # ═══════════════════════════════════════════════════════
        # 分数显示
        # ═══════════════════════════════════════════════════════
        score_text = self.font_small.render(f"Score: {self.score}", True, COLORS['text'])
        self.screen.blit(score_text, (20, 20))

        # ═══════════════════════════════════════════════════════
        # 连击显示（只有连击时才显示）
        # ═══════════════════════════════════════════════════════
        if self.combo > 1:
            combo_text = self.font_medium.render(f"Combo x{self.combo}!", True, COLORS['gold'])
            self.screen.blit(combo_text, (SCREEN_WIDTH // 2 - 80, 50))

        # ═══════════════════════════════════════════════════════
        # 剩余球数
        # ═══════════════════════════════════════════════════════
        remaining = self.balls_to_spawn + len(self.balls)
        remain_text = self.font_small.render(f"Balls: {remaining}", True, COLORS['text'])
        self.screen.blit(remain_text, (SCREEN_WIDTH - 120, 20))

        # ═══════════════════════════════════════════════════════
        # 关卡显示
        # ═══════════════════════════════════════════════════════
        level_text = self.font_small.render(f"Level: {self.level}", True, COLORS['text'])
        self.screen.blit(level_text, (SCREEN_WIDTH - 120, 50))

        # ═══════════════════════════════════════════════════════
        # 减速效果提示
        # ═══════════════════════════════════════════════════════
        if self.slow_timer > 0:
            slow_text = self.font_small.render("❄️ SLOW MODE ❄️", True, COLORS['slow'])
            self.screen.blit(slow_text, (SCREEN_WIDTH // 2 - 80, 100))

        # ═══════════════════════════════════════════════════════
        # 暂停提示
        # ═══════════════════════════════════════════════════════
        pause_hint = self.font_small.render("ESC: Pause", True, COLORS['text_dark'])
        self.screen.blit(pause_hint, (20, SCREEN_HEIGHT - 30))

    def draw_menu(self):
        """
        绘制主菜单 📋
        """
        self.draw_background()

        # ═══════════════════════════════════════════════════════
        # 标题
        # ═══════════════════════════════════════════════════════
        title = self.font_large.render("ZUMA", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 80, 150))

        subtitle = self.font_medium.render("祖玛 🐸", True, COLORS['text'])
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - 60, 230))

        # ═══════════════════════════════════════════════════════
        # 开始提示（闪烁效果）
        # ═══════════════════════════════════════════════════════
        if pygame.time.get_ticks() % 1000 < 600:
            start_text = self.font_medium.render("Click to Start", True, COLORS['text_dark'])
            self.screen.blit(start_text, (SCREEN_WIDTH // 2 - 100, 350))

        # ═══════════════════════════════════════════════════════
        # 操作说明
        # ═══════════════════════════════════════════════════════
        instructions = [
            "🖱️ Mouse - Aim",
            "🔘 Left Click - Shoot",
            "🔄 Right Click - Swap balls",
            "⏸️ ESC - Pause",
            "",
            "✨ Special Balls:",
            "💣 Bomb - Explodes nearby balls",
            "🌈 Rainbow - Matches any color",
            "❄️ Slow - Slows down the chain",
        ]
        for i, text in enumerate(instructions):
            inst = self.font_small.render(text, True, COLORS['text_dark'])
            self.screen.blit(inst, (SCREEN_WIDTH // 2 - 150, 420 + i * 28))

    def draw_pause_menu(self):
        """
        绘制暂停菜单 ⏸️
        """
        # 半透明背景覆盖
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(COLORS['menu_bg'])
        overlay.set_alpha(200)
        self.screen.blit(overlay, (0, 0))

        # ═══════════════════════════════════════════════════════
        # 标题
        # ═══════════════════════════════════════════════════════
        title = self.font_large.render("PAUSED", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 100, 150))

        # ═══════════════════════════════════════════════════════
        # 绘制按钮
        # ═══════════════════════════════════════════════════════
        mouse_pos = pygame.mouse.get_pos()
        for button in self.pause_buttons:
            button.update(mouse_pos)
            button.draw(self.screen, self.font_small)

        # ═══════════════════════════════════════════════════════
        # 显示当前设置状态
        # ═══════════════════════════════════════════════════════
        bgm_status = "ON" if self.settings['bgm_on'] else "OFF"
        sfx_status = "ON" if self.settings['sfx_on'] else "OFF"
        track_name = self.settings['path_type'].capitalize()

        status_y = 600
        status_text = f"BGM: {bgm_status}  |  SFX: {sfx_status}  |  Track: {track_name}"
        status_surface = self.font_small.render(status_text, True, COLORS['text_dark'])
        self.screen.blit(status_surface, (SCREEN_WIDTH // 2 - 180, status_y))

    def draw_gameover(self):
        """
        绘制游戏结束画面 💀
        """
        self.draw_background()

        title = self.font_large.render("GAME OVER", True, COLORS['red'])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 150, 250))

        score_text = self.font_medium.render(f"Final Score: {self.score}", True, COLORS['text'])
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - 120, 350))

        if pygame.time.get_ticks() % 1000 < 600:
            restart = self.font_medium.render("Click to Restart", True, COLORS['text_dark'])
            self.screen.blit(restart, (SCREEN_WIDTH // 2 - 120, 450))

    def draw_win(self):
        """
        绘制胜利画面 🎉
        """
        self.draw_background()

        title = self.font_large.render("LEVEL CLEAR!", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 170, 250))

        score_text = self.font_medium.render(f"Score: {self.score}", True, COLORS['text'])
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - 80, 350))

        if pygame.time.get_ticks() % 1000 < 600:
            next_text = self.font_medium.render("Click for Next Level", True, COLORS['text_dark'])
            self.screen.blit(next_text, (SCREEN_WIDTH // 2 - 140, 450))

    def handle_pause_menu_click(self, mouse_pos: Tuple[int, int]):
        """
        处理暂停菜单的点击事件 🖱️
        """
        for i, button in enumerate(self.pause_buttons):
            if button.is_clicked(mouse_pos, True):
                self._play_sound('pause')

                if i == 0:  # Continue
                    self.state = 'playing'
                elif i == 1:  # Toggle BGM
                    self.settings['bgm_on'] = not self.settings['bgm_on']
                    if self.settings['bgm_on']:
                        self._start_bgm()
                    else:
                        self._stop_bgm()
                elif i == 2:  # Toggle SFX
                    self.settings['sfx_on'] = not self.settings['sfx_on']
                elif i == 3:  # Change Track
                    self.path_type_index = (self.path_type_index + 1) % len(self.path_types)
                    self.settings['path_type'] = self.path_types[self.path_type_index]
                elif i == 4:  # Main Menu
                    self.state = 'menu'
                break

    def run(self):
        """
        主游戏循环 🎮

        这是游戏的核心！不断循环：
        1. 处理输入
        2. 更新游戏状态
        3. 绘制画面
        """
        running = True

        while running:
            # ═══════════════════════════════════════════════════
            # 事件处理
            # ═══════════════════════════════════════════════════
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == 'playing':
                            self.state = 'paused'
                            self._play_sound('pause')
                        elif self.state == 'paused':
                            self.state = 'playing'
                        elif self.state == 'menu':
                            running = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # 左键
                        if self.state == 'menu':
                            self.level = 1
                            self.state = 'playing'
                            self.init_game()
                        elif self.state == 'playing':
                            ball = self.frog.shoot()
                            if ball:
                                self.shooting_balls.append(ball)
                        elif self.state == 'paused':
                            self.handle_pause_menu_click(pygame.mouse.get_pos())
                        elif self.state == 'gameover':
                            self.level = 1
                            self.state = 'playing'
                            self.init_game()
                        elif self.state == 'win':
                            self.level += 1
                            self.state = 'playing'
                            self.init_game()

                    elif event.button == 3:  # 右键：交换球
                        if self.state == 'playing':
                            self.frog.swap_balls()

                if event.type == pygame.USEREVENT + 1:
                    # 连锁反应定时器触发
                    pygame.time.set_timer(pygame.USEREVENT + 1, 0)

            # ═══════════════════════════════════════════════════
            # 更新和绘制
            # ═══════════════════════════════════════════════════
            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'playing':
                self.update_game()
                self.draw_background()
                self.path.draw(self.screen)

                # 绘制球链
                for ball in self.balls:
                    ball.draw(self.screen)

                # 绘制发射的球
                for sb in self.shooting_balls:
                    sb.draw(self.screen)

                # 绘制粒子
                for p in self.particles:
                    p.draw(self.screen)

                # 绘制青蛙
                self.frog.draw(self.screen)

                # 绘制HUD
                self.draw_hud()

            elif self.state == 'paused':
                # 暂停时仍然显示游戏画面，只是覆盖暂停菜单
                self.draw_background()
                self.path.draw(self.screen)
                for ball in self.balls:
                    ball.draw(self.screen)
                for sb in self.shooting_balls:
                    sb.draw(self.screen)
                self.frog.draw(self.screen)
                self.draw_hud()
                self.draw_pause_menu()

            elif self.state == 'gameover':
                self.draw_gameover()
            elif self.state == 'win':
                self.draw_win()

            pygame.display.flip()
            self.clock.tick(FPS)

        # ═══════════════════════════════════════════════════════
        # 游戏结束，清理资源
        # ═══════════════════════════════════════════════════════
        self._stop_bgm()
        pygame.quit()
        sys.exit()


# ╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
# │                                                              │
# │  程序入口 🚀                                                   │
# │  让游戏开始吧！(ノ>ω<)ノ                                       │
# │                                                              │
# ╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯
if __name__ == "__main__":
    # 创建游戏实例
    game = Game()
    # 开始游戏！祝你玩得开心~ ヾ(≧▽≦*)o
    game.run()
