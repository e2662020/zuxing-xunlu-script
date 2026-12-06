# -*- coding: utf-8 -*-
"""生成《服管足行志》v13e2 的 12 张制作参考图（PNG，1600x1000，2x 抗锯齿）。"""
import os, math
from PIL import Image, ImageDraw, ImageFont

W, H, S = 1600, 1000, 2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

PAPER = (246, 243, 235)
INK = (32, 42, 52)
MUTED = (108, 120, 130)
LINE = (176, 182, 188)
RED = (170, 56, 44)
BLUE = (44, 98, 140)
GREEN = (66, 110, 78)
GOLD = (168, 132, 44)
WHITE = (255, 255, 255)

F = {
    "b": "C:/Windows/Fonts/msyhbd.ttc",
    "r": "C:/Windows/Fonts/msyh.ttc",
    "l": "C:/Windows/Fonts/msyhl.ttc",
}


def font(size, bold=False, light=False):
    path = F["b"] if bold else (F["l"] if light else F["r"])
    return ImageFont.truetype(path, int(size * S))


class Fig:
    def __init__(self, title, subtitle="", footer="《服管足行志》v13e2 · 制作参考图（非剧情插图）"):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.title = title
        self.subtitle = subtitle
        self.footer = footer

    def _p(self, xy):
        if xy and isinstance(xy[0], (tuple, list)):
            return tuple(int(v * S) for pt in xy for v in pt)
        return tuple(int(v * S) for v in xy)

    def text(self, x, y, s, size=22, color=INK, bold=False, light=False, anchor="la"):
        self.d.text(self._p((x, y)), s, font=font(size, bold, light), fill=color, anchor=anchor)

    def tag(self, x, y, s, size=19, color=INK, bold=False, anchor="la", bg=PAPER, pad=4):
        """带底色的标签，避免压线。"""
        f = font(size, bold)
        bbox = self.d.textbbox(self._p((x, y)), s, font=f, anchor=anchor)
        self.d.rectangle((bbox[0] - pad * S, bbox[1] - pad * S, bbox[2] + pad * S, bbox[3] + pad * S), fill=bg)
        self.d.text(self._p((x, y)), s, font=f, fill=color, anchor=anchor)

    def wrap(self, x, y, s, size=22, color=INK, maxw=400, lh=1.45, bold=False):
        f = font(size, bold)
        line = ""
        yy = y
        for ch in s:
            if self.d.textlength(line + ch, font=f) > maxw * S:
                self.d.text(self._p((x, yy)), line, font=f, fill=color)
                line = ch
                yy += size * lh
            else:
                line += ch
        if line:
            self.d.text(self._p((x, yy)), line, font=f, fill=color)

    def box(self, x, y, w, h, label="", fill=None, outline=INK, width=2, size=22, bold=True, color=INK, r=6):
        self.d.rounded_rectangle(self._p((x, y, x + w, y + h)), radius=r * S,
                                 fill=fill, outline=outline, width=int(width * S))
        if label:
            self.text(x + w / 2, y + h / 2, label, size=size, color=color, bold=bold, anchor="mm")

    def line(self, x1, y1, x2, y2, color=INK, width=2, dash=None):
        if dash:
            self.dashed(x1, y1, x2, y2, color, width, dash)
        else:
            self.d.line(self._p((x1, y1, x2, y2)), fill=color, width=int(width * S))

    def dashed(self, x1, y1, x2, y2, color=INK, width=2, dash=10):
        L = math.hypot(x2 - x1, y2 - y1)
        if L == 0:
            return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        t = 0
        while t < L:
            e = min(t + dash, L)
            self.d.line(self._p((x1 + ux * t, y1 + uy * t, x1 + ux * e, y1 + uy * e)),
                        fill=color, width=int(width * S))
            t += dash * 1.8

    def arrow(self, x1, y1, x2, y2, color=INK, width=2, head=12, dash=None):
        self.line(x1, y1, x2, y2, color, width, dash)
        ang = math.atan2(y2 - y1, x2 - x1)
        for a in (ang + math.radians(155), ang - math.radians(155)):
            self.line(x2, y2, x2 + head * math.cos(a), y2 + head * math.sin(a), color, width)

    def circle(self, x, y, r, fill=None, outline=INK, width=2):
        self.d.ellipse(self._p((x - r, y - r, x + r, y + r)), fill=fill, outline=outline, width=int(width * S))

    def dim(self, x1, y1, x2, y2, label, color=MUTED, size=18, off=0):
        self.line(x1, y1, x2, y2, color, 1)
        self.line(x1, y1 - 6, x1, y1 + 6, color, 1)
        self.line(x2, y2 - 6, x2, y2 + 6, color, 1)
        self.text((x1 + x2) / 2, (y1 + y2) / 2 + off, label, size=size, color=color, anchor="mm")

    def header(self):
        self.text(70, 48, self.title, size=40, bold=True)
        if self.subtitle:
            self.text(70, 100, self.subtitle, size=21, color=MUTED, light=True)
        self.line(70, 132, W - 70, 132, LINE, 1)

    def footer_note(self):
        self.line(70, H - 60, W - 70, H - 60, LINE, 1)
        self.text(70, H - 44, self.footer, size=17, color=MUTED)
        self.text(W - 70, H - 44, "比例与尺寸仅作动画布景参考", size=17, color=MUTED, anchor="ra")

    def north(self, x, y):
        self.arrow(x, y + 34, x, y, INK, 2, 12)
        self.text(x, y - 8, "N", size=20, bold=True, anchor="ma")

    def save(self, name):
        self.header()
        self.footer_note()
        self.img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name), quality=95)
        print("saved", name)


# ---------------- 图1 全镇地图 ----------------
def fig01():
    f = Fig("图1 凌霄镇坐标地图与主要动线",
            "原点 A1 管委会（0,0）；比例 1 km ≈ 55 px；所有场次调度以此图核算车程")
    for gx in range(70, 1531, 55):
        f.line(gx, 150, gx, 900, (228, 224, 214), 1)
    for gy in range(150, 901, 55):
        f.line(70, gy, 1530, gy, (228, 224, 214), 1)

    def P(x, y):
        return (760 + x * 55, 520 - y * 55)

    A1 = P(0, 0); A2 = P(0, -0.4); H1 = P(0.15, -0.62)
    B1 = P(2.8, -1.5); B2 = P(2.6, -1.5); B3 = P(3.0, -1.7)
    C1 = P(0, 3.5); D1 = P(3.8, 2.6); F1 = P(2.2, 2.0)
    E1 = P(-10.5, -5.8); G1 = P(-9.8, -4.2)

    f.line(A1[0], A1[1], C1[0], C1[1], (150, 158, 166), 9)
    f.line(A1[0], A1[1], B2[0], B2[1], (150, 158, 166), 9)
    f.line(B2[0], B2[1], D1[0], D1[1], (150, 158, 166), 7)
    f.line(A1[0], A1[1], E1[0], E1[1], (120, 138, 156), 9)
    f.line(A1[0], A1[1], G1[0], G1[1], (150, 158, 166), 7)
    f.line(B2[0], B2[1], A2[0], A2[1], (160, 166, 172), 7)
    f.line(A2[0], A2[1], H1[0], H1[1], (180, 186, 192), 5)

    # 车程
    f.tag(772, 412, "9 min", 17, MUTED, True, "lm")
    f.tag(838, 452, "12 min", 17, MUTED, True, "lm")
    f.tag(940, 492, "9 min", 17, MUTED, True, "lm")
    f.tag(1006, 470, "16 min", 17, MUTED, True, "lm")
    f.tag(400, 676, "快速路 20 min", 18, MUTED, True, "lm")
    f.tag(430, 606, "22 min", 17, MUTED, True, "lm")
    f.tag(806, 588, "8 min", 15, MUTED, True, "lm")

    def node(p, color, r=12):
        f.circle(p[0], p[1], r, WHITE, color, 3)
        f.circle(p[0], p[1], 4, color, color, 1)

    node(A1, INK, 16)
    f.tag(760, 492, "A1 管委会 / 巡查部", 21, INK, True, "mb")
    f.tag(760, 500, "(0,0) 原点", 14, MUTED, False, "ma")

    node(C1, GREEN)
    f.tag(760, 302, "C1 城北货站", 20, GREEN, True, "mb")
    f.tag(760, 340, "(0,+3.5) · 9 min", 14, MUTED, False, "ma")

    node(D1, GREEN)
    f.tag(986, 370, "D1 河堤便道", 20, GREEN, True, "lm")
    f.tag(986, 392, "(+3.8,+2.6)", 14, MUTED, False, "la")

    f.circle(F1[0], F1[1], 7, MUTED, MUTED, 1)
    f.tag(881, 430, "F1 镇北低洼片区", 15, MUTED, False, "ma")

    node(B1, RED, 10); node(B2, RED, 10); node(B3, RED, 7)
    f.line(924, 600, 990, 590, MUTED, 1)
    f.line(913, 606, 990, 614, MUTED, 1)
    f.line(932, 616, 990, 638, MUTED, 1)
    f.tag(996, 590, "B1 东区泵房 (+2.8,-1.5)", 17, RED, True, "lm")
    f.tag(996, 614, "B2 西区冷链 (+2.6,-1.5)", 17, RED, True, "lm")
    f.tag(996, 638, "B3 废沟检查井 (+3.0,-1.7)", 17, RED, True, "lm")

    node(A2, BLUE, 10)
    f.tag(742, 540, "A2 住宅区", 17, BLUE, True, "rm")
    f.circle(H1[0], H1[1], 6, GOLD, GOLD, 1)
    f.tag(784, 556, "H1 康民药店 · 01:44 小票", 15, GOLD, True, "lm")

    node(E1, BLUE)
    f.tag(182, 808, "E1 市档案分馆", 19, BLUE, True, "mb")
    f.tag(182, 832, "(-10.5,-5.8)", 13, MUTED, False, "ma")
    node(G1, BLUE)
    f.tag(221, 720, "G1 市建设大厦", 19, BLUE, True, "mb")
    f.tag(221, 744, "(-9.8,-4.2)", 13, MUTED, False, "ma")

    lx, ly = 1090, 700
    f.box(lx, ly, 390, 172, "", WHITE, LINE, 1)
    f.text(lx + 18, ly + 12, "图 例", 19, INK, True)
    items = [("管委会 / 镇级机关", INK), ("居民区 / 药店", BLUE), ("涉案现场", RED), ("外围涉案点", GREEN)]
    for i, (t, c) in enumerate(items):
        yy = ly + 48 + i * 27
        f.circle(lx + 28, yy + 8, 7, WHITE, c, 2)
        f.text(lx + 44, yy, t, 16, INK)

    f.north(1480, 190)
    f.tag(70, 916, "红线为涉案动线，灰线为常规道路；B2→H1 为 3.4 km / 9 min，两分钟不可能到达。", 16, RED)
    f.save("fig01_map.png")


# ---------------- 图2 老水厂总平面 ----------------
def fig02():
    f = Fig("图2 老水厂总平面（东区泵房 / 西区冷链）", "推荐比例 1:500；围挡高 2.0 m；院角废料堆为 Ep1 盲板发现点")
    f.d.rectangle(f._p((230, 250, 1290, 800)), outline=INK, width=4 * S)
    f.d.rectangle(f._p((770, 250, 1290, 800)), outline=BLUE, width=2 * S)
    f.dashed(770, 250, 770, 800, BLUE, 2, 12)
    f.tag(505, 232, "东区：新建防汛泵房", 21, RED, True, "mb")
    f.tag(1030, 232, "西区：冷链中心（2 号沉淀池改建）", 21, BLUE, True, "mb")

    f.box(300, 300, 300, 190, "1–3 号泵房\n(24m × 15m)", (232, 238, 242), INK, 2, 20)
    f.box(300, 540, 190, 120, "前池\n(调蓄 800m³)", (214, 230, 240), BLUE, 2, 19)
    f.box(520, 540, 120, 80, "阀室", (240, 236, 224), INK, 2, 17)
    f.box(300, 700, 170, 60, "废料堆", (226, 222, 210), MUTED, 2, 18)
    f.box(500, 700, 180, 60, "盲板 C-17 发现点", (250, 240, 236), RED, 2, 15, color=RED)
    f.line(300, 540, 300, 490, BLUE, 7)
    f.line(296, 505, 272, 486, BLUE, 1)
    f.tag(268, 484, "DN600", 13, BLUE, True, "rm")
    f.d.rectangle(f._p((230, 580, 246, 640)), fill=WHITE, outline=INK, width=2 * S)
    f.tag(214, 610, "东门", 15, INK, False, "rm")

    f.box(840, 300, 330, 200, "冷链中心（备案库 1–3）\n地上月台 / 地下氨机房", (232, 240, 236), GREEN, 2, 18)
    f.box(840, 560, 150, 140, "账外库\n(无备案)\n暗门：偏心插销", (246, 228, 226), RED, 3, 16, color=RED)
    f.box(1010, 560, 160, 100, "地下氨机房", (224, 232, 240), BLUE, 2, 17)
    f.box(840, 720, 330, 55, "装卸月台（Ep1 抢运点）", (238, 234, 222), INK, 2, 17)
    f.circle(838, 690, 7, RED, RED, 1)

    f.d.rectangle(f._p((1274, 460, 1290, 520)), fill=WHITE, outline=INK, width=2 * S)
    f.tag(1266, 486, "西门", 15, INK, False, "rm")
    f.d.rectangle(f._p((1274, 690, 1290, 740)), fill=WHITE, outline=INK, width=2 * S)
    f.tag(1266, 712, "后门（轴锈）", 15, INK, False, "rm")

    f.circle(1370, 650, 24, (230, 236, 240), RED, 3)
    f.tag(1370, 736, "B3 废沟检查井", 16, RED, True, "ma")
    f.tag(1370, 758, "新水泥 / 皮鞋印", 14, RED, False, "ma")
    f.dashed(1290, 650, 1346, 650, RED, 2, 8)
    f.tag(1318, 630, "300 m", 14, RED, True, "ma")

    f.dashed(1346, 650, 1000, 630, RED, 2, 9)
    f.dashed(1000, 630, 915, 600, RED, 2, 9)
    f.tag(1090, 706, "废沟（倒灌路径）", 14, RED, True, "ma")

    f.dim(230, 830, 1290, 830, "东西总长 约 260 m", MUTED, 16, -2)
    f.tag(70, 936, "南北纵深约 140 m；西墙外 300 m 为 B3 废沟检查井，井底接镇北排涝明渠。", 16, MUTED)
    f.north(1440, 270)
    f.tag(70, 872, "关键：B1 泵房与 B2 冷库同院，步行 4 分钟；账外库位于 2 号沉淀池池底位置，地坪下即废沟回填层。", 18, INK)
    f.tag(70, 904, "Ep1 月台抢运：厢货从西门进，撞门后向东北河堤方向弃车徒步（见 1-7）。", 16, MUTED)
    f.save("fig02_yard_plan.png")


# ---------------- 图3 泵房平面 ----------------
def fig03():
    f = Fig("图3 东区泵房平面与旁通管路", "1:200；泵组间距 4.5 m；旁通阀位于阀室东侧，泄水管接泄水池")
    f.d.rectangle(f._p((150, 210, 1150, 770)), outline=INK, width=4 * S)
    f.tag(650, 194, "泵房（24 m × 15 m）", 19, MUTED, False, "mb")

    for i, x in enumerate((300, 480, 660)):
        f.circle(x, 420, 55, (226, 234, 240), BLUE, 3)
        f.text(x, 420, f"{i+1}# 泵", size=22, color=BLUE, bold=True, anchor="mm")
    f.dim(300, 500, 480, 500, "4.5 m", MUTED, 14, 14)
    f.dim(480, 500, 660, 500, "4.5 m", MUTED, 14, 14)

    f.line(300, 340, 660, 340, BLUE, 9)
    for x in (300, 480, 660):
        f.line(x, 340, x, 365, BLUE, 9)
    f.tag(668, 326, "DN600 进水总管 ← 前池", 16, BLUE, True, "lm")

    f.line(300, 500, 810, 500, GREEN, 9)
    for x in (300, 480, 660):
        f.line(x, 475, x, 500, GREEN, 9)
    f.tag(820, 500, "→ 镇北排涝干管", 16, GREEN, True, "lm")

    f.box(760, 570, 110, 80, "旁通阀\nDN200", (244, 232, 226), RED, 3, 17, color=RED)
    f.line(760, 500, 760, 570, GREEN, 7)
    f.line(815, 650, 815, 720, RED, 7)
    f.box(735, 720, 160, 55, "泄水池", (214, 230, 240), BLUE, 2, 17, color=BLUE)

    f.circle(700, 570, 8, WHITE, GOLD, 3)
    f.line(700, 570, 660, 610, GOLD, 1)
    f.tag(656, 612, "压力表接口（打压前拆走）", 14, GOLD, True, "rm")

    f.line(770, 610, 700, 650, RED, 1)
    f.tag(696, 654, "★ 限流孔板（装反）", 16, RED, True, "rm")

    f.dashed(870, 610, 1150, 600, RED, 2, 9)
    f.tag(1010, 626, "40 cm 支管 → 西区", 15, RED, True, "ma")

    f.d.rectangle(f._p((1150, 540, 1500, 660)), fill=(238, 234, 222), outline=INK, width=3 * S)
    f.tag(1325, 556, "管廊：图纸 64 m / 实测 104 m", 15, INK, True, "ma")
    f.tag(1325, 580, "末端 40 m 图上没有", 14, RED, True, "ma")
    f.line(1150, 630, 1500, 630, RED, 2, 10)
    f.d.rectangle(f._p((1460, 540, 1482, 660)), fill=(200, 190, 176), outline=RED, width=3 * S)
    f.tag(1470, 520, "新砌砖墙", 14, RED, True, "ma")

    f.d.rectangle(f._p((150, 300, 166, 360)), fill=WHITE, outline=INK, width=2 * S)
    f.tag(136, 330, "后门", 14, INK, False, "rm")
    f.d.rectangle(f._p((150, 660, 166, 720)), fill=WHITE, outline=INK, width=2 * S)
    f.tag(136, 690, "大门", 14, INK, False, "rm")

    f.box(960, 260, 110, 70, "控制柜\n(总空开)", (232, 232, 232), INK, 2, 15)
    f.dashed(1015, 330, 1015, 470, MUTED, 2, 8)
    f.tag(1022, 400, "电缆桥架", 14, MUTED, False, "lm")

    f.arrow(360, 340, 430, 340, BLUE, 2, 9)
    f.arrow(560, 500, 630, 500, GREEN, 2, 9)
    f.arrow(815, 655, 815, 712, RED, 3, 10)

    f.tag(70, 810, "打压流向：前池 → 1#/2# 泵 → 出水总管 → 旁通阀 → 限流孔板（装反）→ 40 cm 支管 → 废沟 → 冷库地坪。", 17, RED)
    f.tag(70, 844, "正确流向：旁通阀 → 泄水池 → 排涝干管。孔板装反后，水不进泄水池，全部倒灌。", 16, MUTED)
    f.tag(70, 878, "压力表接口在打压前被拆走，现场只剩两个空螺孔：这是“不是试泵、是打压”的第一物理证据。", 16, GOLD)
    f.save("fig03_pump_plan.png")



# ---------------- 图4 孔板装反 ----------------
def fig04():
    f = Fig("图4 旁通阀限流孔板：正确安装 / 装反", "孔板外径 190 mm，中心孔 42 mm，倒角 3×45°；箭头为厂家后打钢印，不可作为唯一判据")
    def panel(x0, title, wrong=False):
        f.tag(x0 + 330, 190, title, 24, RED if wrong else GREEN, True, "ma")
        # pipe
        f.d.rectangle(f._p((x0 + 40, 400, x0 + 640, 520)), fill=(228, 232, 236), outline=INK, width=3 * S)
        f.d.rectangle(f._p((x0 + 40, 400, x0 + 640, 430)), fill=(210, 216, 222), outline=None)
        # flanges
        for fx in (x0 + 300, x0 + 360):
            f.d.rectangle(f._p((fx, 376, fx + 18, 544)), fill=(190, 196, 202), outline=INK, width=2 * S)
        # plate
        f.d.rectangle(f._p((x0 + 330, 386, x0 + 348, 534)), fill=(246, 222, 210), outline=RED, width=3 * S)
        f.d.rectangle(f._p((x0 + 330, 442, x0 + 348, 482)), fill=PAPER, outline=RED, width=1 * S)
        f.tag(x0 + 339, 356, "孔板", 17, RED, True, "ma")
        f.tag(x0 + 260, 556, "法兰", 15, MUTED, False, "ma")
        # arrows
        if not wrong:
            f.arrow(x0 + 70, 460, x0 + 300, 460, BLUE, 4, 14)
            f.arrow(x0 + 380, 460, x0 + 610, 460, BLUE, 4, 14)
            f.tag(x0 + 200, 420, "高压水", 15, BLUE, True, "ma")
            f.arrow(x0 + 480, 560, x0 + 480, 640, GREEN, 4, 14)
            f.tag(x0 + 480, 660, "→ 泄水池", 17, GREEN, True, "ma")
        else:
            f.arrow(x0 + 70, 460, x0 + 300, 460, BLUE, 4, 14)
            f.arrow(x0 + 300, 500, x0 + 120, 500, RED, 4, 14)
            f.tag(x0 + 210, 530, "水被挡住，反冲", 15, RED, True, "ma")
            f.arrow(x0 + 380, 460, x0 + 610, 460, BLUE, 4, 14)
            f.arrow(x0 + 480, 560, x0 + 480, 640, RED, 4, 14)
            f.tag(x0 + 480, 660, "→ 40 cm 支管 → 废沟", 17, RED, True, "ma")
        #倒角 detail
        f.circle(x0 + 339, 460, 46, None, GOLD, 1)
        f.tag(x0 + 339, 760, "倒角方向：大头进、小头出", 15, GOLD, True, "ma")
    panel(60, "正确：孔板倒角顺水流", False)
    panel(820, "装反：孔板倒角逆水流", True)
    f.line(780, 200, 780, 800, LINE, 1, 8)
    f.tag(70, 838, "装反后，孔板阻力剧增，泵出口压力顶到 0.8 MPa 以上；水从法兰缝与旁通支管倒灌。", 17, INK)
    f.tag(70, 872, "现场判定：不看钢印箭头，看孔口倒角与法兰两侧压痕深浅。", 16, RED)
    f.save("fig04_orifice.png")


# ---------------- 图5 电气借线 ----------------
def fig05():
    f = Fig("图5 电气借线图：缺失的独立双回路", "依据 GB 50072；急停动作后除事故排风机、应急照明外全部动力断电，且须手动复位")
    f.box(120, 220, 200, 90, "市电 Ⅰ 路", (228, 238, 230), GREEN, 2, 20)
    f.box(120, 360, 200, 90, "市电 Ⅱ 路\n（未建设）", (250, 236, 232), RED, 2, 18, color=RED)
    f.box(400, 270, 180, 120, "双电源\n切换柜 ATS\n（未安装）", (240, 240, 240), MUTED, 3, 17, color=MUTED)
    f.line(320, 265, 400, 300, GREEN, 5)
    f.line(320, 405, 400, 360, RED, 3, 10)
    f.line(490, 330, 560, 330, INK, 5)
    f.box(560, 250, 210, 160, "低压配电柜\n总空开（铁丝绑死）", (232, 232, 232), INK, 2, 17)
    # normal power
    f.line(770, 300, 900, 300, INK, 5)
    f.box(900, 250, 200, 100, "普通动力回路", (228, 236, 242), BLUE, 2, 18)
    f.line(1000, 350, 1000, 430, BLUE, 5)
    f.box(900, 430, 200, 100, "2# 冷库压缩机\n（不能停）", (228, 238, 230), GREEN, 2, 17)
    # emergency
    f.line(770, 380, 860, 380, INK, 5)
    f.box(860, 380, 200, 100, "应急回路", (244, 236, 220), GOLD, 2, 18)
    f.line(1060, 430, 1140, 430, GOLD, 5)
    f.box(1140, 380, 240, 100, "事故排风机", (244, 232, 226), RED, 2, 18, color=RED)
    # jumper
    f.dashed(1000, 400, 1000, 350, RED, 5, 10)
    f.arrow(1000, 405, 1000, 355, RED, 4, 12, 10)
    f.tag(1010, 382, "35 mm² 跨接线\n（私接）", 16, RED, True, "lm")
    f.text(1180, 340, "急停一按，此路断电", size=15, color=GOLD)
    f.text(1180, 500, "此路不断", size=15, color=GREEN)
    # annotations
    f.line(490, 270, 540, 210, MUTED, 1)
    f.tag(545, 208, "独立双回路被砍：420 万", 17, RED, True, "lm")
    f.line(700, 250, 720, 190, MUTED, 1)
    f.tag(725, 188, "总空开被铁丝绑死：无法紧急停机", 17, INK, True, "lm")
    f.line(1150, 480, 1180, 545, MUTED, 1)
    f.tag(1185, 548, "排风机自检信号被断：后台不报警", 17, RED, True, "lm")
    f.tag(70, 820, "借电逻辑：把排风机从应急回路拆出，接到普通动力回路；急停只停应急，排风机照转，自检信号消失。", 17, INK)
    f.tag(70, 856, "压缩机始终有电，冷库不化冻；这就是“停了，又没全停”的现场矛盾。", 16, MUTED)
    f.save("fig05_power.png")


# ---------------- 图6 冷库剖面 ----------------
def fig06():
    f = Fig("图6 冷链中心剖面：水从地坪底下上来", "剖面宽约 24 m；账外库地坪标高 −0.30 m；废沟沟底标高 −2.10 m")
    # ground
    f.line(100, 300, 1500, 300, (120, 110, 96), 6)
    f.tag(120, 270, "室外地坪 ±0.00", 16, MUTED, False, "lm")
    # cold room
    f.d.rectangle(f._p((200, 300, 900, 470)), fill=(240, 246, 248), outline=INK, width=3 * S)
    f.tag(550, 330, "账外库（−18℃ 设定 / 实测 −8℃）", 20, BLUE, True, "ma")
    # insulation
    f.d.rectangle(f._p((200, 470, 900, 530)), fill=(246, 232, 206), outline=GOLD, width=3 * S)
    f.tag(550, 500, "挤塑保温板 100 mm（吸水失效）", 16, GOLD, True, "ma")
    # backfill
    f.d.rectangle(f._p((200, 530, 900, 700)), fill=(214, 204, 186), outline=(150, 138, 118), width=2 * S)
    f.tag(550, 612, "废沟回填层（砂石 + 原状土）", 17, (120, 100, 70), True, "ma")
    # ditch pipe
    f.d.ellipse(f._p((300, 650, 700, 740)), fill=(190, 214, 226), outline=BLUE, width=3 * S)
    f.tag(500, 695, "废沟（倒坡 3 cm → 回灌）", 16, BLUE, True, "mm")
    # water arrows
    for x in (420, 520, 620):
        f.arrow(x, 660, x, 545, BLUE, 3, 11, 12)
    f.tag(700, 600, "水沿保温板缝上渗", 15, BLUE, True, "lm")
    # ammonia room
    f.d.rectangle(f._p((980, 470, 1330, 740)), fill=(236, 242, 246), outline=INK, width=3 * S)
    f.tag(1155, 500, "地下氨机房", 20, BLUE, True, "ma")
    f.box(1040, 560, 200, 70, "2# 压缩机", (228, 238, 230), GREEN, 2, 17)
    f.line(1240, 595, 1300, 595, GREEN, 4)
    f.tag(1302, 595, "回气管\n（法兰渗漏）", 14, RED, True, "lm")
    f.circle(1210, 640, 10, WHITE, RED, 3)
    f.tag(1210, 668, "急停按钮", 14, RED, True, "ma")
    # door
    f.d.rectangle(f._p((880, 350, 905, 470)), fill=(200, 190, 176), outline=RED, width=3 * S)
    f.tag(902, 340, "暗门", 14, RED, True, "ma")
    # water table
    f.dashed(200, 640, 900, 640, BLUE, 2, 8)
    f.tag(210, 620, "毛细水上升带", 14, BLUE, False, "lm")
    f.tag(70, 800, "因果：打压水 → 孔板装反 → 40 cm 支管 → 废沟 → 3 cm 倒坡 → 回填层 → 保温板吸水 → 库温升至 −8℃。", 17, RED)
    f.tag(70, 836, "电子屏显示 −18℃，是后台在 01:52 被改过的数；温度计红柱不会说谎。", 16, MUTED)
    f.save("fig06_coldstore.png")


# ---------------- 图7 潜入路线 ----------------
def fig07():
    f = Fig("图7 陈曦潜入路线与时间节点（B2 西区）", "左肩骨裂，左臂不可过肩；全程以右手、侧身、蹲行为主，不写硬拼")
    f.d.rectangle(f._p((180, 240, 1180, 760)), outline=INK, width=4 * S)
    f.tag(680, 220, "B2 冷链中心（西区）", 20, MUTED, False, "mb")
    f.box(260, 320, 380, 200, "备案库 1–3", (232, 240, 236), GREEN, 2, 20)
    f.box(700, 320, 330, 170, "账外库", (246, 228, 226), RED, 3, 21, color=RED)
    f.box(260, 580, 380, 120, "地下氨机房", (224, 232, 240), BLUE, 2, 19)
    f.box(700, 560, 330, 60, "装卸月台", (238, 234, 222), INK, 2, 17)
    # route points
    pts = [(1180, 500), (1060, 500), (1000, 420), (930, 360), (860, 400), (690, 400), (620, 470)]
    for i in range(len(pts) - 1):
        f.arrow(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 4, 13)
    labels = [
        (1190, 480, "① 13:40 后门（门轴锈断）"),
        (1005, 530, "② 外墙检修梯"),
        (955, 300, "③ 排风夹层（60 cm）"),
        (860, 330, "④ 冷库 / 温度计 −8℃"),
        (700, 480, "⑤ 账外库暗门"),
        (560, 500, "⑥ 17:10 被锁夹层"),
    ]
    for x, y, t in labels:
        f.tag(x, y, t, 15, RED, True, "lm" if x > 900 else "rm")
    f.tag(240, 700, "月台卷帘门（出口，Ep5 救援）", 14, MUTED, False, "lm")
    f.north(1080, 270)
    f.tag(70, 800, "时间：13:40 进后门 → 13:52 发定位给郭平 → 14:20 进账外库 → 16:20 失联 → 16:45 服管破门。", 16, INK)
    f.tag(70, 836, "限制：她只能侧身过 60 cm 夹层；撬箅子、拽手机、爬梯均用右手；左肩受力一次即脱力。", 16, BLUE)
    f.save("fig07_infiltrate.png")


# ---------------- 图8 河堤伏击 ----------------
def fig08():
    f = Fig("图8 河堤伏击俯视图（D1 碎石便道）", "便道宽 4.5 m，碎石厚 15 cm；堤顶步道宽 2.2 m，仅行人/摩托通行")
    # river
    f.d.rectangle(f._p((80, 150, 1520, 260)), fill=(214, 230, 238), outline=BLUE, width=2 * S)
    f.tag(800, 200, "河道", 22, BLUE, True, "mm")
    f.line(80, 290, 1520, 290, (120, 110, 96), 5)
    f.tag(120, 310, "堤顶步道（2.2 m）", 16, MUTED, False, "lm")
    # slope
    f.d.polygon(f._p([(80, 290), (1520, 290), (1520, 470), (80, 470)]), fill=(226, 234, 218), outline=(150, 160, 140))
    for x in range(120, 1500, 90):
        f.line(x, 300, x + 30, 460, (190, 200, 180), 1)
    # road
    f.d.rectangle(f._p((80, 470, 1520, 620)), fill=(228, 224, 214), outline=(160, 150, 132), width=2 * S)
    f.tag(800, 545, "碎石便道（4.5 m，软基）", 20, (110, 100, 80), True, "mm")
    # pump station + room
    f.box(1120, 640, 250, 140, "D1 防汛泵站", (232, 236, 240), INK, 2, 18)
    f.box(760, 640, 200, 110, "巡堤房", (238, 232, 220), INK, 2, 18)
    # vehicles
    f.box(420, 560, 120, 50, "轿车", (210, 226, 240), BLUE, 2, 15)
    f.box(900, 560, 130, 50, "皮卡", (240, 214, 210), RED, 2, 15)
    f.box(620, 500, 90, 44, "面包车", (232, 228, 218), INK, 2, 13)
    f.arrow(480, 555, 700, 300, RED, 3, 12, 10)
    f.tag(560, 380, "弃车 → 堤顶步道", 16, RED, True, "lm")
    f.arrow(700, 300, 760, 690, GREEN, 3, 12, 10)
    f.tag(700, 720, "冲进巡堤房借电话", 15, GREEN, True, "lm")
    f.tag(70, 780, "夹击：皮卡从北下便道，面包车堵南口；郭平倒车至泵站口，再冲堤坡上步道。", 16, INK)
    f.tag(70, 816, "脱身：三脚架横在坡口迟滞一次，砖块滚入车轮下逼停一次，争取 20 秒进入巡堤房。", 16, MUTED)
    f.save("fig08_levee.png")


# ---------------- 图9 时间线 ----------------
def fig09():
    f = Fig("图9 案发夜时间线对照（14 日 00:20 — 03:10）", "同一根时间轴上的五条记录；门禁记录与药店监控在 01:40–01:44 之间互相排斥")
    x0, x1 = 200, 1480
    def X(hh, mm):
        t = hh * 60 + mm
        return x0 + (t - 20) / (190 - 20) * (x1 - x0)
    # axis
    f.line(x0, 840, x1, 840, INK, 3)
    for hh, mm in [(0, 30), (1, 0), (1, 30), (2, 0), (2, 30), (3, 0)]:
        f.line(X(hh, mm), 830, X(hh, mm), 850, INK, 2)
        f.tag(X(hh, mm), 862, f"{hh:02d}:{mm:02d}", 15, MUTED, False, "ma")
    tracks = [("门禁 / 后台", 300, BLUE), ("电源录波", 400, GREEN), ("电话", 500, GOLD), ("老魏", 600, RED), ("库温", 700, RED)]
    for name, y, c in tracks:
        f.line(x0, y, x1, y, (210, 210, 210), 2)
        f.tag(190, y, name, 15, c, True, "rm")
    def ev(hh, mm, y, text, color, up=True):
        x = X(hh, mm)
        f.circle(x, y, 7, color, color, 1)
        f.line(x, y, x, y - 40 if up else y + 40, color, 2)
        f.tag(x, y - 46 if up else y + 44, text, 14, color, True, "mb" if up else "ma")
    ev(0, 30, 700, "库温开始上升", RED, True)
    ev(1, 36, 300, "_07 登录", BLUE, True)
    ev(1, 40, 300, "刷老魏旧卡", BLUE, False)
    ev(1, 40, 400, "排风机断电", GREEN, True)
    ev(1, 41, 600, "药店门口", RED, True)
    ev(1, 44, 600, "膏药小票", RED, False)
    ev(1, 52, 300, "改库温 −8→−18", BLUE, False)
    ev(1, 58, 500, "赵→孙 第 2 通", GOLD, True)
    ev(2, 36, 500, "赵→孙 第 3 通", GOLD, False)
    ev(2, 40, 400, "泵跳闸", GREEN, False)
    f.d.rectangle(f._p((X(1, 38), 330, X(1, 46), 680)), outline=RED, width=2 * S)
    f.tag(X(1, 42), 320, "四分钟窗口：人不可能同时出现在 B2 与 H1", 14, RED, True, "ma")
    f.tag(70, 900, "结论：01:40 刷卡者不是老魏；有人用他三年前丢失的旧卡，并用 `_07` 覆盖了后台记录。", 16, RED)
    f.save("fig09_timeline.png")


# ---------------- 图10 证据链 ----------------
def fig10():
    f = Fig("图10 十四环证据链：从四十块钱到四百二十万", "每一环单独看都指向错误答案；串起来才是完整闭环")
    items = [
        ("1 报失单", "四十块钱的废铁"), ("2 盲板 C-17", "非标法兰 62 mm"), ("3 泵房曲线", "不是试泵，是打压"),
        ("4 井盖水泥", "72 小时内开过"), ("5 倒坡 3 cm", "水往回流"), ("6 保温板含水", "水从底下来"),
        ("7 便签 −8℃", "唯一未被改的记录"), ("8 门禁 01:40", "旧卡 + 异地矛盾"), ("9 急停复位", "钥匙封条完好"),
        ("10 录波图", "排风停、压缩机不停"), ("11 跨接线", "双回路没做"), ("12 蓝晒红叉", "电子图被改"),
        ("13 检漏剂", "已核销却调拨"), ("14 420 万", "宏源机电 / 预算表"),
    ]
    w, h, gx, gy = 180, 92, 24, 60
    for i, (t1, t2) in enumerate(items):
        row, col = divmod(i, 7)
        x = 80 + col * (w + gx)
        y = 250 + row * (h + gy)
        fill = (246, 236, 228) if i < 7 else (230, 238, 244)
        f.box(x, y, w, h, "", fill, INK, 2)
        f.text(x + w / 2, y + 26, t1, size=17, bold=True, anchor="mm")
        f.text(x + w / 2, y + 60, t2, size=13, color=MUTED, anchor="mm")
        if col < 6:
            f.arrow(x + w + 2, y + h / 2, x + w + gx - 3, y + h / 2, RED, 2, 8)
    # wrap arrow row1 end to row2 start
    f.line(80 + 6 * (w + gx) + w, 250 + h / 2, 1520, 250 + h / 2, RED, 2, 8)
    f.line(1520, 250 + h / 2, 1520, 250 + h + gy + h / 2, RED, 2)
    f.arrow(1520, 250 + h + gy + h / 2, 80 + 6 * (w + gx) + w, 250 + h + gy + h / 2, RED, 2, 10)
    f.tag(80, 190, "第一层：现场物理（1–7）", 18, RED, True)
    f.tag(80, 250 + h + gy - 46, "第二层：数据 / 图纸 / 资金（8–14）", 18, BLUE, True)
    f.tag(80, 720, "闭环：盲板证明“还有一条水路”→ 倒坡证明水流向 → 保温板证明水到了地坪 → 便签证明温升 → 夜运证明有人在掩盖 → 门禁矛盾证明记录被改 → `_07` 指向权限 → 图纸与资金锁死动机。", 15, INK)
    f.tag(80, 770, "《逍遥游》反面：所有“没用”的东西（废铁、红叉、报废检漏剂、三厘米）在最后一环同时变成唯一钥匙。", 16, GOLD, True)
    f.save("fig10_chain.png")


# ---------------- 图11 倒坡 ----------------
def fig11():
    f = Fig("图11 二号沉淀池废沟纵剖面：3 厘米倒坡如何回灌", "示意夸张：实际坡度 0.25%（3 cm / 12 m）；沟宽 0.8 m，沟深 1.2 m")
    f.line(100, 420, 1500, 420, (120, 110, 96), 5)
    f.tag(110, 390, "冷库地坪 / 池底", 17, MUTED, False, "lm")
    # ditch profile: left high, right low? slope toward pool
    pts = [(160, 470), (1380, 410), (1380, 560), (160, 620)]
    f.d.polygon(f._p(pts), fill=(214, 204, 186), outline=(130, 116, 94))
    f.d.rectangle(f._p((160, 470, 1380, 500)), fill=(246, 232, 206), outline=GOLD, width=2 * S)
    f.tag(760, 486, "保温层（吸水后失效）", 15, GOLD, True, "mm")
    # water
    f.d.polygon(f._p([(200, 600), (1340, 540), (1340, 560), (200, 620)]), fill=(196, 220, 232), outline=BLUE)
    f.arrow(1320, 560, 980, 590, BLUE, 3, 12)
    f.arrow(940, 592, 560, 612, BLUE, 3, 12)
    f.arrow(520, 614, 240, 632, BLUE, 3, 12)
    f.tag(760, 640, "水往低处走：倒坡把水送回池底，而不是排向明渠", 16, BLUE, True, "ma")
    # dimension
    f.dim(160, 450, 1380, 450, "12 m", MUTED, 15, -16)
    f.line(1380, 410, 1450, 410, RED, 2)
    f.line(1380, 440, 1450, 440, RED, 2)
    f.tag(1455, 425, "落差 3 cm", 15, RED, True, "lm")
    # well and channel
    f.box(80, 470, 80, 150, "B3\n井", (230, 236, 240), RED, 2, 15)
    f.arrow(120, 540, 90, 700, BLUE, 3, 10)
    f.tag(95, 720, "镇北排涝明渠", 14, BLUE, False, "ma")
    f.tag(70, 810, "三年前电子图把这条沟写成“常规雨水支管”，施工方因此把 40 cm 支管直接接进来；水一旦进来，只会回灌。", 16, RED)
    f.tag(70, 846, "老林的红叉批注“此处若走水，必回灌至池底”，是唯一提前写明后果的纸面证据。", 16, MUTED)
    f.save("fig11_slope.png")


# ---------------- 图12 人物关系 ----------------
def fig12():
    f = Fig("图12 人物关系与信息掌握", "实线：公开关系；虚线：暗中利用；红框：真凶；蓝框：主角团")
    def pnode(x, y, name, sub, color, w=200, h=90, fill=None):
        f.box(x - w / 2, y - h / 2, w, h, "", fill or WHITE, color, 3)
        f.text(x, y - 10, name, size=21, bold=True, color=color, anchor="mm")
        f.text(x, y + 22, sub, size=13, color=MUTED, anchor="mm")
    pnode(560, 620, "服管", "信台账 / 推眼镜", BLUE)
    pnode(320, 760, "陈曦", "直觉 / 左肩伤", BLUE)
    pnode(800, 760, "郭平", "测绘 / 师父老林", BLUE)
    pnode(1120, 300, "赵建国", "市总工办 / 真凶", RED, 220, 96, (250, 236, 232))
    pnode(820, 420, "孙立", "总包项目经理", INK, 190, 84)
    pnode(1180, 520, "周德贵", "货站承包商", GREEN, 190, 84)
    pnode(560, 400, "魏长庚", "机电总工 / 替罪羊", INK, 200, 90)
    pnode(200, 520, "李副主任", "镇城建 / 已洗清", MUTED, 180, 78)
    pnode(1360, 700, "沈玥", "分中心 / 数据", MUTED, 170, 78)
    pnode(980, 860, "林振国", "郭平师父 / 病退", GOLD, 180, 78)

    f.line(560, 665, 560, 445, INK, 2)
    f.tag(568, 545, "上下级 / 争执", 14, MUTED, False, "lm")
    f.line(465, 700, 390, 720, INK, 2)
    f.tag(420, 700, "搭档 / 冷战", 14, MUTED, False, "rm")
    f.line(655, 700, 720, 720, INK, 2)
    f.tag(690, 690, "搭档", 14, MUTED, False, "lm")
    f.line(660, 390, 790, 380, INK, 2)
    f.tag(725, 370, "技术对手→证人", 13, MUTED, False, "ma")
    f.dashed(1100, 350, 880, 405, RED, 2, 9)
    f.tag(1010, 360, "电话指挥 / 甩锅", 14, RED, True, "ma")
    f.dashed(1160, 360, 1170, 480, RED, 2, 9)
    f.tag(1180, 420, "转运营业额 3 万", 14, RED, True, "lm")
    f.dashed(880, 470, 620, 470, RED, 2, 9)
    f.tag(750, 482, "逼签 / 栽赃", 14, RED, True, "mm")
    f.line(900, 800, 960, 840, GOLD, 2)
    f.tag(935, 825, "师徒", 14, GOLD, True, "lm")
    f.dashed(1300, 680, 1250, 560, MUTED, 2, 8)
    f.tag(1300, 640, "数据支援", 13, MUTED, False, "lm")
    f.line(220, 560, 330, 700, MUTED, 1, 8)
    f.tag(240, 640, "催工期 / 守规矩", 13, MUTED, False, "lm")
    f.tag(70, 140, "信息掌握：周知道货，孙知道管，老魏知道水，赵知道全部。审讯顺序由外向内。", 16, INK)
    f.save("fig12_relations.png")


if __name__ == "__main__":
    fig01(); fig02(); fig03(); fig04(); fig05(); fig06()
    fig07(); fig08(); fig09(); fig10(); fig11(); fig12()
