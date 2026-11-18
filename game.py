# -*- coding: utf-8 -*-
"""
UPGRADE CAR (파이썬 버전)
실행 방법:  python upgrade_car.py
필요한 것:  Python 3 (tkinter는 기본 포함)
"""
import os
import random
import tkinter as tk
from tkinter import messagebox

try:                      # Pillow가 있으면 jpg/png 사진을 자동으로 크기 조절해서 사용
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None

# 실제 자동차 사진을 쓰고 싶다면 이 폴더에 01.png ~ 20.png 를 넣으세요.
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

# ---------------- 설정값 ----------------
MAX_LEVEL = 100
SURPRISE_CHANCE = 3        # 깜짝 업그레이드 확률(%)
SURPRISE_BONUS = 5         # 깜짝 업그레이드 시 상승 레벨
TICKET_PRICE = 1000        # 실패 방지권 가격

BG = "#101522"
PANEL = "#202e47"
CYAN = "#72e5ff"
TEXT = "#c7d5e9"
FONT = "Malgun Gothic"


def get_chance(level):
    return max(50, 100 - int((level - 1) * 0.5))


# 5레벨 단위로 바뀌는 실제 자동차 (1~5: 모닝, 6~10: 소나타, 11~15: 그랜저 ...)
CARS = [
    "기아 모닝",              # 1~5
    "현대 소나타",            # 6~10
    "현대 그랜저",            # 11~15
    "BMW 3시리즈",            # 16~20
    "아우디 A4",              # 21~25
    "벤츠 C클래스",           # 26~30P
    "BMW 5시리즈",            # 31~35
    "아우디 A6",              # 36~40
    "벤츠 E클래스",           # 41~45
    "포르쉐 카이엔",          # 46~50
    "벤츠 S클래스",           # 51~55
    "포르쉐 911",             # 56~60
    "아우디 R8",              # 61~65
    "벤츠 AMG GT",            # 66~70
    "마세라티 그란투리스모",  # 71~75
    "애스턴마틴 DB11",        # 76~80
    "맥라렌 720S",            # 81~85
    "람보르기니 우라칸",      # 86~90
    "페라리 296 GTB",         # 91~95
    "부가티 시론",            # 96~100
]


# 차체 유형별 모양 (L: 반길이, bh: 차체 높이, ch: 지붕 높이,
# sb/sf: 뒤/앞 유리 경사, cb/cf: 지붕 시작/끝 위치 비율)
BODY_TYPES = {
    "hatch": dict(L=100, bh=36, ch=32, sb=10, sf=22, cb=-0.62, cf=0.25),
    "sedan": dict(L=125, bh=34, ch=28, sb=28, sf=32, cb=-0.50, cf=0.30),
    "coupe": dict(L=125, bh=32, ch=26, sb=32, sf=38, cb=-0.55, cf=0.28),
    "suv":   dict(L=120, bh=46, ch=32, sb=8,  sf=28, cb=-0.80, cf=0.35),
    "super": dict(L=135, bh=26, ch=22, sb=26, sf=34, cb=-0.45, cf=0.22, wing=True),
}

# CARS 목록과 같은 순서: (차체 유형, 색상)
CAR_LOOKS = [
    ("hatch", "#f2c230"),  # 모닝
    ("sedan", "#c0c7d1"),  # 소나타
    ("sedan", "#2c3e63"),  # 그랜저
    ("sedan", "#2f6fcf"),  # BMW 3시리즈
    ("sedan", "#8d96a3"),  # 아우디 A4
    ("sedan", "#e9edf2"),  # 벤츠 C클래스
    ("sedan", "#23262d"),  # BMW 5시리즈
    ("sedan", "#b32b3a"),  # 아우디 A6
    ("sedan", "#aab4c4"),  # 벤츠 E클래스
    ("suv",   "#2f7d5b"),  # 포르쉐 카이엔
    ("sedan", "#1b2133"),  # 벤츠 S클래스
    ("coupe", "#f08a24"),  # 포르쉐 911
    ("super", "#b6d33b"),  # 아우디 R8
    ("coupe", "#5f6a7a"),  # 벤츠 AMG GT
    ("coupe", "#1f4fa8"),  # 마세라티
    ("coupe", "#1f6b4a"),  # 애스턴마틴
    ("super", "#ff7a1a"),  # 맥라렌
    ("super", "#f5d90a"),  # 람보르기니
    ("super", "#d1202f"),  # 페라리
    ("super", "#1b3f94"),  # 부가티
]


def get_tier(level):
    return min((level - 1) // 5, len(CARS) - 1)


def get_car_name(level):
    return CARS[min((level - 1) // 5, len(CARS) - 1)]


def get_car_emoji(level):
    if level >= 90: return "🚀"
    if level >= 30: return "🏎️"
    if level >= 10: return "🚙"
    return "🚗"


def get_ticket_need(level):
    """실패했을 때 막으려면 필요한 방지권 수 (레벨 10단계마다 1장씩 증가)
    레벨 1~10: 1장 / 11~20: 2장 / ... / 91~100: 10장"""
    return 1 + (level - 1) // 10


def get_sell_price(level):
    """레벨이 높을수록 훨씬 비싸게 팔립니다."""
    return level * level * 10 + level * 50


class UpgradeCar:
    def __init__(self, root):
        self.root = root
        root.title("Upgrade car")
        root.geometry("1000x600")
        root.configure(bg=BG)
        root.resizable(False, False)

        # 게임 상태
        self.level = 1
        self.wins = 0
        self.playing = False
        # 돈과 방지권은 게임이 끝나도 유지됩니다(프로그램을 닫기 전까지)
        self.money = 0
        self.tickets = 0
        self.shop_win = None

        self.build_header()
        self.container = tk.Frame(root, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.build_start()
        self.build_play()
        self.build_end()
        self.show("start")

    # ---------------- 화면 구성 ----------------
    def build_header(self):
        top = tk.Frame(self.root, bg=PANEL, height=58)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="🏁 UPGRADE CAR", bg=PANEL, fg=CYAN,
                 font=(FONT, 18, "bold")).pack(side="left", padx=20)
        tk.Button(top, text="✕ 닫기", bg="#e65362", fg="white", bd=0,
                  font=(FONT, 11, "bold"), padx=12, pady=4,
                  command=self.root.destroy).pack(side="right", padx=20)

    def build_start(self):
        f = tk.Frame(self.container, bg="#172238")
        tk.Label(f, text="🏎️", bg="#172238", font=(FONT, 60)).pack(pady=(40, 0))
        tk.Label(f, text="UPGRADE CAR", bg="#172238", fg="#75e7ff",
                 font=(FONT, 40, "bold")).pack()
        tk.Label(
            f, bg="#172238", fg="#d5e2f5", font=(FONT, 14), justify="center",
            text="업그레이드 버튼을 눌러 확률에 도전하세요!\n"
                 "자동차를 팔아 돈을 벌고, 상점에서 실패 방지권을 사세요.\n"
                 "목표는 자동차 레벨 100 달성!").pack(pady=14)
        tk.Button(f, text="게임 시작", bg="#58d6a0", fg="#10251e", bd=0,
                  font=(FONT, 16, "bold"), padx=30, pady=10,
                  command=self.start_game).pack(pady=8)
        self.start_frame = f

    def build_play(self):
        f = tk.Frame(self.container, bg=BG)

        left = tk.Frame(f, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(20, 10), pady=16)
        right = tk.Frame(f, bg=PANEL, width=300)
        right.pack(side="right", fill="y", padx=(10, 20), pady=16)
        right.pack_propagate(False)

        # 상단 스탯
        stats = tk.Frame(left, bg=BG)
        stats.pack(fill="x")
        self.lbl_level = self.make_stat(stats, "자동차 레벨")
        self.lbl_chance = self.make_stat(stats, "성공 확률")
        self.lbl_money = self.make_stat(stats, "💰 돈")
        self.lbl_tickets = self.make_stat(stats, "🎫 방지권")

        # 자동차 영역
        area = tk.Frame(left, bg="#64768d", height=210)
        area.pack(fill="x", pady=12)
        area.pack_propagate(False)
        self.car_canvas = tk.Canvas(area, bg="#8297ae", highlightthickness=0)
        self.car_canvas.pack(fill="both", expand=True)
        self.car_offset = 0
        self.img_cache = {}
        self.lbl_tag = tk.Label(area, bg="#172238", fg="white",
                                font=(FONT, 11, "bold"), padx=8, pady=4)
        self.lbl_tag.place(x=10, y=10)
        self.lbl_carname = tk.Label(area, bg="#172238", fg="#ffe08a",
                                    font=(FONT, 11, "bold"), padx=8, pady=4)
        self.lbl_carname.place(relx=1.0, x=-10, y=10, anchor="ne")

        # 버튼
        btns = tk.Frame(left, bg=BG)
        btns.pack(fill="x")
        self.btn_upgrade = tk.Button(
            btns, text="⬆ 자동차 업그레이드", bg="#ffd166", fg="#30230a", bd=0,
            font=(FONT, 14, "bold"), pady=10, command=self.try_upgrade)
        self.btn_upgrade.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_sell = tk.Button(
            btns, text="💸 자동차 판매", bg="#ff9f6b", fg="#2b1405", bd=0,
            font=(FONT, 14, "bold"), pady=10, command=self.sell_car)
        self.btn_sell.pack(side="left", fill="x", expand=True, padx=3)
        tk.Button(
            btns, text="🛒 상점", bg="#72d8f0", fg="#10202a", bd=0,
            font=(FONT, 14, "bold"), pady=10,
            command=self.open_shop).pack(side="left", fill="x", expand=True, padx=(6, 0))

        self.lbl_sell_hint = tk.Label(left, bg=BG, fg=TEXT, font=(FONT, 10))
        self.lbl_sell_hint.pack(pady=(8, 0))
        self.lbl_need = tk.Label(left, bg=BG, fg="#ffd166", font=(FONT, 10, "bold"))
        self.lbl_need.pack()
        self.lbl_msg = tk.Label(left, text="업그레이드에 도전해 보세요!", bg=BG,
                                fg="#8ef0bd", font=(FONT, 12, "bold"),
                                wraplength=620)
        self.lbl_msg.pack(pady=6)

        # 오른쪽 정보 패널
        tk.Label(right, text="🚘 내 자동차", bg=PANEL, fg=CYAN,
                 font=(FONT, 15, "bold")).pack(anchor="w", padx=16, pady=(14, 6))
        self.lbl_rank = tk.Label(right, bg=PANEL, fg=TEXT, font=(FONT, 11, "bold"))
        self.lbl_rank.pack(anchor="w", padx=16)
        self.bar = tk.Canvas(right, width=260, height=12, bg=BG, highlightthickness=0)
        self.bar.pack(padx=16, pady=10)
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, 12, fill="#56d6a0", width=0)
        tk.Label(
            right, bg=PANEL, fg=TEXT, font=(FONT, 10), justify="left",
            wraplength=265, anchor="w",
            text=("🎯 목표\n자동차 레벨 100 달성\n\n"
                  "🍀 게임 규칙\n성공 시 레벨 +1, 3% 확률로 깜짝 업그레이드(+5)!\n\n"
                  "💸 판매\n자동차를 팔면 돈을 얻고 레벨 1 새 차로 시작합니다.\n\n"
                  "🎫 실패 방지권\n실패했을 때 필요한 방지권이 있으면 "
                  "소모되고 게임이 계속됩니다. 필요한 수량은 "
                  "레벨 10단계마다 1장씩 늘어납니다.\n\n"
                  "⚠️ 방지권이 부족한 상태에서 실패하면 게임이 종료됩니다.")
        ).pack(anchor="w", padx=16, pady=4)
        self.play_frame = f

    def make_stat(self, parent, title):
        box = tk.Frame(parent, bg=PANEL)
        box.pack(side="left", fill="x", expand=True, padx=3)
        tk.Label(box, text=title, bg=PANEL, fg="#aebed5", font=(FONT, 9)).pack(pady=(6, 0))
        lbl = tk.Label(box, bg=PANEL, fg=CYAN, font=(FONT, 16, "bold"))
        lbl.pack(pady=(0, 6))
        return lbl

    def build_end(self):
        f = tk.Frame(self.container, bg="#172238")
        self.end_icon = tk.Label(f, bg="#172238", font=(FONT, 60))
        self.end_icon.pack(pady=(50, 0))
        self.end_title = tk.Label(f, bg="#172238", fg="#ffe08a", font=(FONT, 32, "bold"))
        self.end_title.pack(pady=8)
        self.end_text = tk.Label(f, bg="#172238", fg="#d5e2f5", font=(FONT, 14),
                                 wraplength=700)
        self.end_text.pack(pady=8)
        row = tk.Frame(f, bg="#172238")
        row.pack(pady=14)
        for text, cmd in (("다시 도전", self.start_game),
                          ("🛒 상점", self.open_shop),
                          ("시작 화면", lambda: self.show("start"))):
            tk.Button(row, text=text, bg="#72d8f0", fg="#10202a", bd=0,
                      font=(FONT, 13, "bold"), padx=18, pady=8,
                      command=cmd).pack(side="left", padx=6)
        self.end_frame = f

    def show(self, name):
        for fr in (self.start_frame, self.play_frame, self.end_frame):
            fr.pack_forget()
        {"start": self.start_frame, "play": self.play_frame,
         "end": self.end_frame}[name].pack(fill="both", expand=True)

    # ---------------- 게임 로직 ----------------
    def start_game(self):
        self.level = 1
        self.wins = 0
        self.playing = True
        self.set_msg("업그레이드에 도전해 보세요!")
        self.show("play")
        self.update_ui()

    def set_msg(self, text, color="#8ef0bd"):
        self.lbl_msg.config(text=text, fg=color)

    def try_upgrade(self):
        if not self.playing:
            return
        roll = random.random() * 100
        old_name = get_car_name(self.level)

        # 깜짝 업그레이드
        if roll < SURPRISE_CHANCE:
            self.level = min(MAX_LEVEL, self.level + SURPRISE_BONUS)
            self.wins += SURPRISE_BONUS
            self.set_msg("🎁 깜짝 업그레이드 성공! 레벨이 +5 상승했습니다!"
                         + self.tier_note(old_name))
            self.bounce()
            self.update_ui()
            if self.level >= MAX_LEVEL:
                self.finish(True)
            return

        # 일반 업그레이드
        if random.random() * 100 < get_chance(self.level):
            self.level += 1
            self.wins += 1
            self.set_msg("🎉 일반 업그레이드 성공! 레벨이 1 상승했습니다!"
                         + self.tier_note(old_name))
            self.bounce()
            self.update_ui()
            if self.level >= MAX_LEVEL:
                self.finish(True)
        else:
            need = get_ticket_need(self.level)
            if self.tickets >= need:
                self.tickets -= need
                self.set_msg(f"🎫 실패! 방지권 {need}장이 사용되어 레벨이 유지됩니다. "
                             f"(남은 방지권 {self.tickets}장)", "#ffd166")
                self.update_ui()
            else:
                self.finish(False)

    def tier_note(self, old_name):
        new_name = get_car_name(self.level)
        if new_name != old_name:
            return f"\n🚘 {old_name} → {new_name}(으)로 업그레이드!"
        return ""

    def sell_car(self):
        if not self.playing:
            return
        if self.level < 2:
            self.set_msg("레벨 1 자동차는 판매할 수 없습니다. 먼저 업그레이드하세요!", "#ff8a8a")
            return
        price = get_sell_price(self.level)
        ok = messagebox.askyesno(
            "자동차 판매",
            f"레벨 {self.level} {get_car_name(self.level)}을(를) {price:,}원에 판매할까요?\n"
            f"판매하면 레벨 1 새 차로 다시 시작합니다.")
        if not ok:
            return
        self.money += price
        self.set_msg(f"💸 {get_car_name(self.level)}을(를) {price:,}원에 판매했습니다! "
                     f"새 차(기아 모닝, 레벨 1)로 시작합니다.")
        self.level = 1
        self.update_ui()

    def finish(self, win):
        self.playing = False
        if win:
            self.end_icon.config(text="🏆")
            self.end_title.config(text="축하합니다! 승리!")
            self.end_text.config(text="자동차 레벨 100 달성! 당신은 최고의 튜닝 마스터입니다.")
        else:
            self.end_icon.config(text="💥")
            self.end_title.config(text="업그레이드 실패!")
            self.end_text.config(
                text=f"레벨 {self.level} ({get_car_name(self.level)})에서 실패했습니다. 다시 도전해 보세요!\n"
                     f"(필요 방지권 {get_ticket_need(self.level)}장 / 보유 {self.tickets}장)\n"
                     f"보유 금액 {self.money:,}원과 방지권은 유지됩니다.")
        self.show("end")

    def bounce(self):
        """자동차가 살짝 움직이는 효과"""
        self.car_offset = 40
        self.draw_scene()
        self.root.after(250, self.reset_offset)

    def reset_offset(self):
        self.car_offset = 0
        self.draw_scene()

    # ---------------- 자동차 그리기 ----------------
    def load_car_image(self, tier):
        """images/01.png ~ 20.png 가 있으면 사진을 불러옵니다."""
        if tier in self.img_cache:
            return self.img_cache[tier]
        img = None
        num = f"{tier + 1:02d}"
        try:
            if Image is not None:
                for ext in ("png", "jpg", "jpeg", "webp"):
                    path = os.path.join(IMG_DIR, f"{num}.{ext}")
                    if os.path.exists(path):
                        pic = Image.open(path).convert("RGBA")
                        ratio = 160 / pic.height
                        pic = pic.resize((int(pic.width * ratio), 160))
                        img = ImageTk.PhotoImage(pic)
                        break
            else:
                for ext in ("png", "gif"):
                    path = os.path.join(IMG_DIR, f"{num}.{ext}")
                    if os.path.exists(path):
                        img = tk.PhotoImage(file=path)
                        k = -(-img.height() // 170)      # 올림 나눗셈
                        if k > 1:
                            img = img.subsample(k, k)
                        break
        except Exception:
            img = None
        self.img_cache[tier] = img
        return img

    def draw_scene(self):
        c = self.car_canvas
        c.update_idletasks()
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 50:
            w, h = 640, 210
        c.delete("all")
        # 하늘 / 도로
        c.create_rectangle(0, 0, w, h, fill="#8297ae", width=0)
        c.create_rectangle(0, h * 0.62, w, h, fill="#303b4d", width=0)
        c.create_line(0, h * 0.9, w, h * 0.9, fill="#d8dee8", width=3, dash=(14, 10))

        tier = get_tier(self.level)
        cx = w / 2 + self.car_offset
        base_y = h * 0.80
        img = self.load_car_image(tier)
        if img is not None:
            c.create_image(cx, base_y + 10, image=img, anchor="s")
        else:
            kind, color = CAR_LOOKS[tier]
            self.draw_vector_car(c, cx, base_y, kind, color, 1.25)

    @staticmethod
    def draw_vector_car(c, cx, by, kind, color, sc):
        t = BODY_TYPES[kind]
        L, bh, ch = t["L"], t["bh"], t["ch"]
        sb, sf = t["sb"], t["sf"]
        xb, xf = L * t["cb"], L * t["cf"]
        gy = -14                        # 차체 바닥
        belt = gy - bh                  # 차체 윗선
        roof = belt - ch                # 지붕 높이

        def pts(points):
            out = []
            for x, y in points:
                out += [cx + x * sc, by + y * sc]
            return out

        edge = "#0d1117"
        # 그림자
        c.create_oval(*pts([(-L * 1.05, -6), (L * 1.05, 4)]), fill="#1f2735", width=0)
        # 뒷날개(슈퍼카)
        if t.get("wing"):
            c.create_line(*pts([(-L + 14, belt), (-L + 14, belt - 17)]), fill=edge, width=3)
            c.create_line(*pts([(-L + 38, belt), (-L + 38, belt - 17)]), fill=edge, width=3)
            c.create_polygon(*pts([(-L - 6, belt - 17), (-L + 52, belt - 17),
                                   (-L + 48, belt - 23), (-L - 2, belt - 23)]),
                             fill=color, outline=edge, width=2)
        # 지붕(캐빈)
        c.create_polygon(*pts([(xb, belt), (xb + sb, roof), (xf - sf, roof), (xf, belt)]),
                         fill=color, outline=edge, width=2)
        # 유리창
        glass = "#a9d6ee"
        c.create_polygon(*pts([(xb + 9, belt - 3), (xb + sb + 5, roof + 6),
                               (xf - sf - 4, roof + 6), (xf - 11, belt - 3)]),
                         fill=glass, outline=edge, width=1)
        mid = (xb + xf) / 2
        c.create_line(*pts([(mid, belt - 3), (mid, roof + 6)]), fill=color, width=4)
        # 차체
        c.create_polygon(*pts([(-L, gy), (-L, belt + bh * 0.35), (-L * 0.86, belt),
                               (L * 0.78, belt), (L, belt + bh * 0.45), (L, gy)]),
                         fill=color, outline=edge, width=2)
        # 문 라인 / 라이트
        c.create_line(*pts([(mid, belt), (mid, gy - 2)]), fill=edge, width=1)
        c.create_oval(*pts([(L - 22, belt + bh * 0.32), (L - 4, belt + bh * 0.62)]),
                      fill="#ffe27a", outline=edge)
        c.create_rectangle(*pts([(-L + 2, belt + bh * 0.3), (-L + 14, belt + bh * 0.55)]),
                           fill="#d62828", outline=edge)
        # 바퀴
        r = 19
        for wx in (-L * 0.58, L * 0.58):
            c.create_oval(*pts([(wx - r, -2 * r), (wx + r, 0)]),
                          fill="#14171c", outline="#000", width=2)
            c.create_oval(*pts([(wx - 9, -r - 9), (wx + 9, -r + 9)]),
                          fill="#c8ccd4", outline="#7b8190")

    # ---------------- 상점 ----------------
    def open_shop(self):
        if self.shop_win is not None and self.shop_win.winfo_exists():
            self.shop_win.lift()
            self.update_ui()
            return
        w = tk.Toplevel(self.root)
        w.title("🛒 상점")
        w.geometry("380x330")
        w.configure(bg=BG)
        w.resizable(False, False)
        w.transient(self.root)
        self.shop_win = w

        tk.Label(w, text="🛒 상점", bg=BG, fg=CYAN,
                 font=(FONT, 20, "bold")).pack(pady=(16, 4))
        self.shop_money = tk.Label(w, bg=BG, fg="#ffe08a", font=(FONT, 13, "bold"))
        self.shop_money.pack()
        self.shop_tickets = tk.Label(w, bg=BG, fg=TEXT, font=(FONT, 11))
        self.shop_tickets.pack(pady=(2, 10))

        item = tk.Frame(w, bg=PANEL)
        item.pack(fill="x", padx=20, pady=6)
        tk.Label(item, text="🎫 실패 방지권", bg=PANEL, fg="white",
                 font=(FONT, 14, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
        tk.Label(item, bg=PANEL, fg=TEXT, font=(FONT, 10), justify="left",
                 text="업그레이드 실패 시 레벨에 따라 필요한 수량만큼\n소모되어 게임 종료를 막아줍니다.\n(레벨 10단계마다 필요 수량 +1장)").pack(
            anchor="w", padx=14, pady=4)
        tk.Label(item, text=f"가격: {TICKET_PRICE:,}원", bg=PANEL, fg="#ffd166",
                 font=(FONT, 11, "bold")).pack(anchor="w", padx=14)
        tk.Button(item, text="구매하기", bg="#58d6a0", fg="#10251e", bd=0,
                  font=(FONT, 12, "bold"), pady=6,
                  command=self.buy_ticket).pack(fill="x", padx=14, pady=10)

        self.shop_msg = tk.Label(w, bg=BG, fg="#8ef0bd", font=(FONT, 10, "bold"))
        self.shop_msg.pack(pady=4)
        tk.Button(w, text="닫기", bg="#72d8f0", fg="#10202a", bd=0,
                  font=(FONT, 11, "bold"), padx=20, pady=4,
                  command=w.destroy).pack(pady=4)
        self.update_ui()

    def buy_ticket(self):
        if self.money < TICKET_PRICE:
            self.shop_msg.config(text="돈이 부족합니다! 자동차를 판매해 보세요.", fg="#ff8a8a")
            return
        self.money -= TICKET_PRICE
        self.tickets += 1
        self.shop_msg.config(text="🎫 실패 방지권을 구매했습니다!", fg="#8ef0bd")
        self.update_ui()

    # ---------------- 화면 갱신 ----------------
    def update_ui(self):
        self.lbl_level.config(text=f"{self.level} / {MAX_LEVEL}")
        self.lbl_chance.config(text=f"{get_chance(self.level)}%")
        self.lbl_money.config(text=f"{self.money:,}")
        self.lbl_tickets.config(text=f"{self.tickets}장")
        self.lbl_tag.config(text=f"LEVEL {self.level}")
        self.lbl_carname.config(text=get_car_name(self.level))
        self.lbl_rank.config(text=f"현재 자동차  {get_car_name(self.level)}")
        self.draw_scene()
        self.bar.coords(self.bar_fill, 0, 0, 260 * self.level / MAX_LEVEL, 12)
        if self.level >= 2:
            self.lbl_sell_hint.config(
                text=f"{get_car_name(self.level)} 판매 가격: {get_sell_price(self.level):,}원")
        else:
            self.lbl_sell_hint.config(text="레벨 2 이상부터 판매할 수 있습니다.")

        need = get_ticket_need(self.level)
        color = "#8ef0bd" if self.tickets >= need else "#ff8a8a"
        self.lbl_need.config(
            text=f"🎫 지금 실패하면 방지권 {need}장 필요 (보유 {self.tickets}장)", fg=color)

        if self.shop_win is not None and self.shop_win.winfo_exists():
            self.shop_money.config(text=f"💰 보유 금액: {self.money:,}원")
            self.shop_tickets.config(text=f"🎫 보유 방지권: {self.tickets}장")


if __name__ == "__main__":
    root = tk.Tk()
    UpgradeCar(root)
    root.mainloop()