# -*- coding: utf-8 -*-
"""
ASCII 码与奇偶校验 —— 发送 / 接收 演示系统

功能：
    1. 发送端：把输入字符编码为 7 位标准 ASCII 二进制；
    2. 按选择的「奇校验 / 偶校验」计算 1 位校验位，组成 8 位帧（7 数据位 + 1 校验位）；
    3. 信道：可模拟干扰，翻转指定比特，制造传输错误；
    4. 接收端：按 8 位切分比特流，分离数据位与校验位，重新计算校验位并逐帧检测；
    5. 输出完整流程日志与检测统计。

运行：
    python ascii_parity_demo.py        # 有 tkinter 时打开图形界面；无 tkinter 时自动进入命令行演示
    python ascii_parity_demo.py --cli  # 强制使用命令行演示（便于快速验证核心逻辑）

代码结构仿照示例 turing_machine.py：分块编号注释 + 类封装 + 清晰的 main 入口。
核心逻辑与界面解耦，便于单独测试或扩展（如改成 CRC、海明码等其它校验方式）。
"""

import sys
import random
from collections import namedtuple

# 图形界面依赖做容错导入：缺失时自动降级到命令行演示，保证程序始终可运行
try:
    import tkinter as tk
    from tkinter import ttk
    TK_AVAILABLE = True
except ImportError:
    TK_AVAILABLE = False


# ==================================================================
# 1. 核心常量与数据结构
# ==================================================================
ASCII_BITS = 7                 # 标准 ASCII 用 7 位表示
PARITY_BITS = 1                # 校验位固定 1 位
FRAME_BITS = ASCII_BITS + PARITY_BITS   # 一个传输帧共 8 位

EVEN = "even"                  # 偶校验：数据位+校验位中 1 的个数为偶数
ODD = "odd"                    # 奇校验：数据位+校验位中 1 的个数为奇数
PARITY_LABEL = {EVEN: "偶校验 (Even)", ODD: "奇校验 (Odd)"}

# 一帧的全部信息（namedtuple 让字段含义一目了然，便于扩展）
Frame = namedtuple("Frame", "index char ascii_dec data parity frame")

# 接收端一帧的检测结果
Result = namedtuple("Result", "index frame data parity expected ok char ones_total")


# ==================================================================
# 2. 核心编解码与校验逻辑（纯函数，不依赖任何界面，可独立测试）
# ==================================================================
def char_to_ascii_bits(ch):
    """单个字符 -> 7 位标准 ASCII 二进制字符串。非 ASCII 字符直接报错。"""
    code = ord(ch)
    if code > 127:
        raise ValueError("字符 %r 超出标准 ASCII (0~127) 范围，请换用英文/数字/标点。" % ch)
    return format(code, "07b")


def ascii_bits_to_char(bits):
    """7 位二进制字符串 -> 对应字符。"""
    return chr(int(bits, 2))


def count_ones(bits):
    """统计二进制字符串中 1 的个数。"""
    return sum(1 for b in bits if b == "1")


def calc_parity_bit(data_bits, mode):
    """
    根据数据位与校验方式计算校验位。

    偶校验：让「数据位 1 的个数 + 校验位」为偶数；
            原本偶数个 1 -> 校验位 0，原本奇数个 1 -> 校验位 1。
    奇校验：让总数为奇数，规则与偶校验相反。
    """
    ones = count_ones(data_bits)
    if mode == EVEN:
        return "0" if ones % 2 == 0 else "1"
    if mode == ODD:
        return "1" if ones % 2 == 0 else "0"
    raise ValueError("校验方式只能是 'even' 或 'odd'")


def build_frame(ch, mode):
    """把单个字符构造成一帧：7 位数据位 + 1 位校验位。"""
    data = char_to_ascii_bits(ch)
    parity = calc_parity_bit(data, mode)
    return data, parity, data + parity


def send(text, mode):
    """发送端：整段文本 -> 帧列表。"""
    frames = []
    for i, ch in enumerate(text):
        data, parity, frame = build_frame(ch, mode)
        frames.append(Frame(i, ch, ord(ch), data, parity, frame))
    return frames


def simulate_channel(bitstream, error_positions):
    """
    模拟信道：把比特流中指定位置（0 起算）的比特翻转，制造传输错误。

    error_positions 为空表示理想信道，不发生错误。
    返回 (传输后的比特流, 实际翻转成功的位置列表)。
    """
    bits = list(bitstream)
    flipped = []
    for pos in sorted(set(error_positions)):
        if 0 <= pos < len(bits):
            bits[pos] = "1" if bits[pos] == "0" else "0"
            flipped.append(pos)
    return "".join(bits), flipped


def receive(bitstream, mode):
    """
    接收端：把收到的比特流按 8 位切帧，逐帧重新计算校验位并检测。

    检测依据：收到的校验位 == 依据数据位重新算出的校验位 -> 该帧通过；
    否则该帧在传输中发生了（奇数个）比特错误。
    """
    results = []
    for i in range(0, len(bitstream), FRAME_BITS):
        frame = bitstream[i:i + FRAME_BITS]
        if len(frame) < FRAME_BITS:      # 尾部不足一帧，视为无效并忽略
            break
        data, parity = frame[:ASCII_BITS], frame[ASCII_BITS]
        expected = calc_parity_bit(data, mode)
        ok = (parity == expected)
        results.append(Result(
            index=i // FRAME_BITS,
            frame=frame,
            data=data,
            parity=parity,
            expected=expected,
            ok=ok,
            char=ascii_bits_to_char(data) if ok else "?",
            ones_total=count_ones(frame),
        ))
    return results


def choose_error_positions(mode, frames, error_kind):
    """根据界面选择的干扰方式，给出要翻转的比特位置。"""
    if error_kind == "none" or not frames:
        return []
    total_bits = len(frames) * FRAME_BITS
    if error_kind == "first_data":       # 翻转第 1 帧的第 1 个数据位，保证可检出
        return [0]
    if error_kind == "random":           # 随机翻转 1 位
        return [random.randrange(total_bits)]
    if error_kind == "two":              # 同一帧内翻转 2 位：偶数个错误不改变 1 的个数奇偶性，
        frame_idx = random.randrange(len(frames))          # 用于演示奇偶校验的漏检局限
        base = frame_idx * FRAME_BITS
        return sorted(random.sample(range(base, base + FRAME_BITS), 2))
    return []


def run_demo(text, parity_mode, error_kind="none"):
    """
    编排完整流程，返回结构化结果。GUI 与命令行共用此函数，避免两套逻辑。
    """
    frames = send(text, parity_mode)
    sent_stream = "".join(f.frame for f in frames)
    error_positions = choose_error_positions(parity_mode, frames, error_kind)
    received_stream, flipped = simulate_channel(sent_stream, error_positions)
    results = receive(received_stream, parity_mode)
    return {
        "frames": frames,
        "sent_stream": sent_stream,
        "received_stream": received_stream,
        "flipped": flipped,
        "results": results,
        "errors": [r.index for r in results if not r.ok],
    }


def format_process_log(demo, parity_mode):
    """把演示结果格式化成人类可读的流程日志（供命令行使用）。"""
    lines = []
    lines.append("=" * 62)
    lines.append("发送端：ASCII 编码 + %s" % PARITY_LABEL[parity_mode])
    lines.append("=" * 62)
    for f in demo["frames"]:
        lines.append("  字符 %-4s -> ASCII %3d -> 数据位 %s -> 校验位 %s -> 帧 %s"
                     % (repr(f.char), f.ascii_dec, f.data, f.parity, f.frame))
    lines.append("  发送比特流: " + demo["sent_stream"])

    lines.append("")
    lines.append("=" * 62)
    lines.append("信道：模拟传输")
    lines.append("=" * 62)
    if demo["flipped"]:
        lines.append("  发生干扰！翻转比特位置(从0起): %s" % demo["flipped"])
        lines.append("  接收比特流: " + demo["received_stream"])
    else:
        lines.append("  理想信道，无比特翻转。")

    lines.append("")
    lines.append("=" * 62)
    lines.append("接收端：分离数据位/校验位，重新计算并检测")
    lines.append("=" * 62)
    for r in demo["results"]:
        flag = "通过" if r.ok else "错误"
        lines.append("  帧%d 收到 %s | 数据 %s + 校验位 %s | 重算校验位 %s | 1的总数 %d -> %s -> 字符 %s"
                     % (r.index, r.frame, r.data, r.parity, r.expected, r.ones_total, flag, repr(r.char)))
    lines.append("")
    total = len(demo["results"])
    bad = len(demo["errors"])
    lines.append("检测结论: 共 %d 帧，检出错误 %d 帧。" % (total, bad))
    if bad:
        lines.append("  错误帧序号: %s" % demo["errors"])
        lines.append("  提示：奇偶校验只能检出奇数个比特错误；若一帧内翻转偶数位会漏检。")
    else:
        lines.append("  全部帧校验通过，接收字符: %s" % "".join(r.char for r in demo["results"]))
        if demo["flipped"]:
            lines.append("  漏检说明：一帧内偶数个比特翻转不会改变 1 的个数奇偶性，校验位仍然匹配，")
            lines.append("            因此奇偶校验无法发现该错误——这正是它的检错局限（对应测试用例 T04）。")
    return "\n".join(lines)


# ==================================================================
# 3. 命令行降级入口（无 tkinter 或 --cli 时使用，也用于自测）
# ==================================================================
def run_cli():
    print("ASCII 与奇偶校验 发送/接收 演示（命令行模式）")
    text = input("请输入要发送的文本（默认 Hi）: ").strip() or "Hi"
    while True:
        m = input("校验方式，输入 even=偶校验 / odd=奇校验（默认 even）: ").strip().lower() or EVEN
        if m in (EVEN, ODD):
            break
        print("输入无效，请重新输入。")
    print("干扰方式: none=无干扰 / first_data=翻转首帧数据位 / random=随机翻转1位 / two=同帧翻转2位(演示漏检)")
    e = input("请选择（默认 none）: ").strip() or "none"
    if e not in ("none", "first_data", "random", "two"):
        e = "none"
    try:
        demo = run_demo(text, m, e)
    except ValueError as exc:
        print("错误:", exc)
        return
    print(format_process_log(demo, m))


# ==================================================================
# 4. 图形界面（仿 turing_machine.py 的风格与布局）
# ==================================================================
class AsciiParityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII 与奇偶校验通信演示系统")
        self.root.geometry("1180x700")
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:              # 个别系统无 clam 主题时保持默认主题，不影响功能
            pass
        self.root.configure(bg="#F5F7FA")

        # 自适应字体（仿示例）
        try:
            self._base_scale = float(self.root.tk.call("tk", "scaling"))
        except Exception:
            self._base_scale = 1.0

        def _font(family, size, *styles):
            try:
                effective = max(0.5, min(3.0, self._base_scale))
                sz = max(1, int(round(size * effective)))
            except Exception:
                sz = size
            return (family, sz) + styles if styles else (family, sz)

        self._font = _font

        # ------------------ 4.1 运行状态 ------------------
        self.demo = None             # run_demo 生成的完整结果
        self.step_index = 0          # 接收端当前展示到第几帧
        self.is_auto_playing = False
        self.var_text = tk.StringVar(value="Hi")
        self.var_parity = tk.StringVar(value=PARITY_LABEL[EVEN])
        self.var_error = tk.StringVar(value="none")
        self.lbl_stage = None
        self.lbl_mode = None
        self.lbl_frames = None
        self.lbl_result = None
        self.canvas = None
        self.txt_history = None
        self.txt_table = None

        # ------------------ 4.2 界面布局 ------------------
        header = tk.Frame(root, bg="#2c3e50", height=80)
        header.pack(fill="x")
        tk.Label(header, text="ASCII 与奇偶校验通信演示系统：发送 · 传输 · 接收 · 检错",
                 font=self._font("微软雅黑", 20, "bold"), fg="white", bg="#2c3e50").pack(pady=(10, 0))
        tk.Label(header, text="7 位标准 ASCII + 1 位校验位 = 8 位传输帧  |  支持奇校验 / 偶校验 / 模拟信道干扰",
                 font=self._font("Arial", 10), fg="#bdc3c7", bg="#2c3e50").pack(pady=(0, 10))

        main_frame = tk.Frame(root, bg="#F5F7FA")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        left_frame = tk.Frame(main_frame, bg="#F5F7FA")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        right_frame = tk.Frame(main_frame, bg="#FFFFFF", bd=1, relief=tk.SOLID)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # ------------------ 4.3 左侧：控制中心 ------------------
        ctrl = tk.LabelFrame(left_frame, text="  控制中心  ", font=self._font("微软雅黑", 11, "bold"), bg="white")
        ctrl.pack(fill=tk.X, pady=5)

        tk.Label(ctrl, text="发送文本:", bg="white", font=self._font("微软雅黑", 10)).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        tk.Entry(ctrl, textvariable=self.var_text, font=self._font("Consolas", 11), width=14).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(ctrl, text="校验方式:", bg="white", font=self._font("微软雅黑", 10)).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        ttk.Combobox(ctrl, textvariable=self.var_parity, state="readonly", width=12,
                     values=[PARITY_LABEL[EVEN], PARITY_LABEL[ODD]]).grid(row=0, column=3, padx=5, pady=5)

        tk.Label(ctrl, text="信道干扰:", bg="white", font=self._font("微软雅黑", 10)).grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        ttk.Combobox(ctrl, textvariable=self.var_error, state="readonly", width=18, values=[
            "none", "first_data", "random", "two"]).grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(ctrl, text="载入并发送", command=self.load_and_send).grid(row=1, column=0, columnspan=2, padx=5, pady=5)
        ttk.Button(ctrl, text="单步接收 ➡", command=self.step_receive).grid(row=1, column=2, padx=5, pady=5)
        self.btn_auto = ttk.Button(ctrl, text="自动播放 ↻", command=self.toggle_auto_play)
        self.btn_auto.grid(row=1, column=3, padx=5, pady=5)
        ttk.Button(ctrl, text="重置", command=self.reset_machine).grid(row=1, column=4, padx=5, pady=5)
        ttk.Label(ctrl, text="干扰: none=无 / first_data=首帧数据位 / random=随机1位 / two=同帧2位(漏检演示)",
                  font=self._font("微软雅黑", 8), background="white", foreground="#6C757D").grid(
            row=1, column=5, padx=5, sticky=tk.W)

        # ------------------ 4.4 左侧：状态面板 ------------------
        dash = tk.Frame(left_frame, bg="#F5F7FA")
        dash.pack(fill=tk.X, pady=8)
        self.lbl_stage = tk.Label(dash, text="阶段: 就绪", font=self._font("微软雅黑", 12, "bold"),
                                  fg="#0056B3", bg="#E6F2FF", padx=10, pady=5, bd=1, relief=tk.GROOVE)
        self.lbl_stage.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        self.lbl_mode = tk.Label(dash, text="校验方式: 偶校验", font=self._font("微软雅黑", 12, "bold"),
                                 fg="#495057", bg="#E9ECEF", padx=10, pady=5, bd=1, relief=tk.GROOVE)
        self.lbl_mode.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        self.lbl_frames = tk.Label(dash, text="总帧数: 0", font=self._font("微软雅黑", 12, "bold"),
                                   fg="#495057", bg="#E9ECEF", padx=10, pady=5, bd=1, relief=tk.GROOVE)
        self.lbl_frames.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        self.lbl_result = tk.Label(dash, text="检测结果: 待检测", font=self._font("微软雅黑", 12, "bold"),
                                   fg="#D9480F", bg="#FFF3BF", padx=10, pady=5, bd=1, relief=tk.GROOVE)
        self.lbl_result.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        # ------------------ 4.5 左侧：比特流画布（仿纸带） ------------------
        tape_frame = tk.LabelFrame(left_frame, text=" 比特流传输示意（每 8 位为一帧，橙色格为校验位） ",
                                   font=self._font("微软雅黑", 11, "bold"), bg="white")
        tape_frame.pack(fill=tk.X, pady=5)
        self.canvas = tk.Canvas(tape_frame, width=650, height=150, bg="#FFFFFF", highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=5, pady=5)

        # ------------------ 4.6 左侧：步骤日志 ------------------
        history_frame = tk.LabelFrame(left_frame, text=" 运行步骤追踪日志 ",
                                      font=self._font("微软雅黑", 11, "bold"), bg="#F5F7FA")
        history_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.txt_history = tk.Text(history_frame, height=14, font=self._font("Consolas", 10),
                                   bg="#F8F9FA", fg="#212529", wrap=tk.WORD, bd=1, relief=tk.SOLID)
        self.txt_history.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        h_scrollbar = ttk.Scrollbar(history_frame, command=self.txt_history.yview)
        h_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_history.config(yscrollcommand=h_scrollbar.set)
        self.txt_history.tag_config("init", foreground="#6C757D")
        self.txt_history.tag_config("send", foreground="#1E7E34")
        self.txt_history.tag_config("channel", foreground="#B8860B")
        self.txt_history.tag_config("ok", foreground="#2B8A3E", font=self._font("Consolas", 10, "bold"))
        self.txt_history.tag_config("error", foreground="#C92A2A", font=self._font("Consolas", 10, "bold"))

        # ------------------ 4.7 右侧：校验规则与 ASCII 对照表 ------------------
        tk.Label(right_frame, text=" 校验规则速查表 / ASCII 对照表 ",
                 font=self._font("微软雅黑", 11, "bold"), bg="#FFFFFF", fg="#212529").pack(pady=5)
        self.txt_table = tk.Text(right_frame, width=72, font=self._font("Consolas", 10),
                                 bg="#F8F9FA", wrap=tk.NONE, bd=0)
        self.txt_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        r_scrollbar = ttk.Scrollbar(right_frame, command=self.txt_table.yview)
        r_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_table.config(yscrollcommand=r_scrollbar.set)
        self.txt_table.tag_config("head", foreground="#0056B3", font=self._font("Consolas", 10, "bold"))

        self.populate_table()
        self.reset_history_log()
        self.draw_stream()

        self.root.bind("<Configure>", self._on_root_configure)
        try:
            self.root.after(150, lambda: self._on_root_configure(None))
        except Exception:
            self._on_root_configure(None)

    # ------------------ 4.8 表格渲染 ------------------
    def populate_table(self):
        """右侧规则表：静态规则 + 当前发送内容的 ASCII 对照（随发送更新）。"""
        self.txt_table.config(state=tk.NORMAL)
        self.txt_table.delete("1.0", tk.END)
        self.txt_table.insert(tk.END, "【帧结构】7位数据位 + 1位校验位 = 8位\n", "head")
        self.txt_table.insert(tk.END, "  bit6 bit5 bit4 bit3 bit2 bit1 bit0 | P(校验位)\n")
        self.txt_table.insert(tk.END, "  " + "-" * 46 + "\n\n")

        self.txt_table.insert(tk.END, "【奇偶校验规则】\n", "head")
        self.txt_table.insert(tk.END, "  方式    数据位中1的个数   校验位P   帧中1的总数\n")
        self.txt_table.insert(tk.END, "  偶校验       偶数           0          偶数\n")
        self.txt_table.insert(tk.END, "  偶校验       奇数           1          偶数\n")
        self.txt_table.insert(tk.END, "  奇校验       偶数           1          奇数\n")
        self.txt_table.insert(tk.END, "  奇校验       奇数           0          奇数\n\n")

        self.txt_table.insert(tk.END, "【检错能力】\n", "head")
        self.txt_table.insert(tk.END, "  可检出奇数个比特错误；偶数个比特同时翻转会漏检。\n")
        self.txt_table.insert(tk.END, "  本演示采用标准 ASCII，仅支持 0~127 的字符。\n\n")

        self.txt_table.insert(tk.END, "【当前字符 ASCII 对照表】\n", "head")
        if self.demo and self.demo["frames"]:
            self.txt_table.insert(tk.END, "  字符  十进制   7位数据位   校验位   8位帧\n")
            for f in self.demo["frames"]:
                self.txt_table.insert(tk.END, "   %-4s  %3d    %s    %s     %s\n"
                                      % (repr(f.char), f.ascii_dec, f.data, f.parity, f.frame))
        else:
            self.txt_table.insert(tk.END, "  （点击「载入并发送」后在此显示）\n")
        self.txt_table.config(state=tk.DISABLED)

    def reset_history_log(self):
        self.txt_history.config(state=tk.NORMAL)
        self.txt_history.delete("1.0", tk.END)
        self.txt_history.insert(tk.END, "====== 系统就绪，等待发送 ======\n", "init")
        self.txt_history.insert(tk.END, "  操作顺序：载入并发送 -> (可选)单步接收/自动播放 -> 查看检测结果\n\n", "init")
        self.txt_history.config(state=tk.DISABLED)

    # ------------------ 4.9 比特流绘制 ------------------
    def draw_stream(self):
        """
        把当前比特流画成「纸带」：每个比特一个方格；校验位用橙底；
        正在检测的帧加粗边框；被信道翻转的位用红底标出。
        """
        self.canvas.delete("all")
        cell_w, cell_gap, cell_h = 30, 3, 36
        frame_w = FRAME_BITS * cell_w + (FRAME_BITS - 1) * cell_gap   # 一帧的宽度
        frame_gap, start_x, start_y = 24, 16, 14
        cw = self.canvas.winfo_width() or 650
        per_row = max(1, (cw - start_x * 2 + frame_gap) // (frame_w + frame_gap))  # 每行可放帧数

        # 判断当前展示的是发送流还是接收流
        show_received = bool(self.demo and self.step_index > 0)
        stream = self.demo["received_stream"] if show_received else (self.demo["sent_stream"] if self.demo else "")
        flipped = set(self.demo["flipped"]) if self.demo else set()

        frame_count = len(stream) // FRAME_BITS
        for frame_idx in range(frame_count):
            row, col = divmod(frame_idx, per_row)
            base_x = start_x + col * (frame_w + frame_gap)
            base_y = start_y + row * (cell_h + 30)
            for k in range(FRAME_BITS):
                bit_index = frame_idx * FRAME_BITS + k
                bit = stream[bit_index]
                x1 = base_x + k * (cell_w + cell_gap)
                y1 = base_y
                x2, y2 = x1 + cell_w, y1 + cell_h

                is_parity = (k == ASCII_BITS)
                is_flipped = bit_index in flipped
                is_current = show_received and frame_idx == self.step_index - 1

                fill = "#FFE0B2" if is_parity else "#FFFFFF"
                outline, width = "#CCCCCC", 1
                if is_flipped:
                    fill, outline, width = "#FFCDD2", "#E53935", 3
                if is_current:
                    outline, width = "#1976D2", 3

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=width)
                text_color = "#C92A2A" if is_flipped else ("#B8860B" if is_parity else "#343A40")
                self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=bit,
                                        font=self._font("Consolas", 13, "bold"), fill=text_color)
                if k == 0:
                    self.canvas.create_text((x1 + x2) / 2, y2 + 11, text="帧%d" % frame_idx,
                                            font=self._font("微软雅黑", 8), fill="#868E96")
                if k == ASCII_BITS:
                    self.canvas.create_text((x1 + x2) / 2, y2 + 11, text="P",
                                            font=self._font("Consolas", 9, "bold"), fill="#B8860B")

        if not stream:
            self.canvas.create_text(325, 70, text="（尚未发送，画布为空）",
                                    font=self._font("微软雅黑", 11), fill="#ADB5BD")

    # ------------------ 4.10 交互控制逻辑 ------------------
    def load_and_send(self):
        """发送端：读取输入 -> 编码 -> 计算校验位 -> 生成帧 -> 展示。"""
        self.is_auto_playing = False
        self.btn_auto.config(text="自动播放 ↻")
        text = self.var_text.get().strip()
        if not text:
            self.log("输入为空，请先在上方输入要发送的文本。", "error")
            return

        parity_label_to_mode = {PARITY_LABEL[EVEN]: EVEN, PARITY_LABEL[ODD]: ODD}
        mode = parity_label_to_mode.get(self.var_parity.get(), EVEN)
        try:
            self.demo = run_demo(text, mode, self.var_error.get())
        except ValueError as exc:
            self.log("错误: %s" % exc, "error")
            return

        self.step_index = 0
        self.lbl_mode.config(text="校验方式: %s" % PARITY_LABEL[mode])
        self.lbl_frames.config(text="总帧数: %d" % len(self.demo["frames"]))
        self.lbl_stage.config(text="阶段: 已发送，待接收", fg="#0056B3", bg="#E6F2FF")
        self.lbl_result.config(text="检测结果: 待检测", fg="#D9480F", bg="#FFF3BF")

        self.txt_history.config(state=tk.NORMAL)
        self.txt_history.delete("1.0", tk.END)
        self.txt_history.insert(tk.END, "====== 发送端：ASCII 编码 + %s ======\n" % PARITY_LABEL[mode], "init")
        for f in self.demo["frames"]:
            self.txt_history.insert(tk.END,
                "  字符 %s -> ASCII %3d -> 数据位 %s -> 校验位 %s -> 帧 %s\n"
                % (repr(f.char), f.ascii_dec, f.data, f.parity, f.frame), "send")
        self.txt_history.insert(tk.END, "  发送比特流: %s\n\n" % self.demo["sent_stream"], "send")
        if self.demo["flipped"]:
            self.txt_history.insert(tk.END,
                "====== 信道：干扰！翻转位置(从0起) %s ======\n" % self.demo["flipped"], "channel")
            self.txt_history.insert(tk.END, "  接收比特流: %s\n\n" % self.demo["received_stream"], "channel")
        else:
            self.txt_history.insert(tk.END, "====== 信道：理想传输，无干扰 ======\n\n", "channel")
        self.txt_history.insert(tk.END, "====== 接收端：点击「单步接收」或「自动播放」开始检测 ======\n", "init")
        self.txt_history.see(tk.END)
        self.txt_history.config(state=tk.DISABLED)

        self.populate_table()
        self.draw_stream()

    def step_receive(self):
        """接收端：逐帧展示校验位重算与检测结果。"""
        if not self.demo:
            self.log("请先点击「载入并发送」。", "error")
            return
        results = self.demo["results"]
        if self.step_index >= len(results):
            self.lbl_stage.config(text="阶段: 检测完成")
            return

        r = results[self.step_index]
        self.step_index += 1
        self.txt_history.config(state=tk.NORMAL)
        if r.ok:
            line = ("  帧%d 收到 %s | 数据 %s + 校验位 %s | 重算校验位 %s | 1的总数 %d "
                    "-> 通过 -> 字符 %s\n"
                    % (r.index, r.frame, r.data, r.parity, r.expected, r.ones_total, repr(r.char)))
            self.txt_history.insert(tk.END, line, "ok")
        else:
            line = ("  帧%d 收到 %s | 数据 %s + 校验位 %s | 重算校验位 %s | 1的总数 %d "
                    "-> 错误！校验位不一致 -> 字符 %s\n"
                    % (r.index, r.frame, r.data, r.parity, r.expected, r.ones_total, repr(r.char)))
            self.txt_history.insert(tk.END, line, "error")
        self.txt_history.see(tk.END)

        if self.step_index == len(results):
            bad = len(self.demo["errors"])
            self.lbl_stage.config(text="阶段: 检测完成", fg="#2B8A3E" if bad == 0 else "#C92A2A",
                                  bg="#D4EDDA" if bad == 0 else "#F8D7DA")
            self.lbl_result.config(
                text="检测结果: %d帧 / 错误%d帧" % (len(results), bad),
                fg="#2B8A3E" if bad == 0 else "#C92A2A", bg="#D4EDDA" if bad == 0 else "#F8D7DA")
            if bad == 0:
                self.txt_history.insert(tk.END, "\n全部帧校验通过，还原文本: %s\n"
                                        % "".join(x.char for x in results), "ok")
                if self.demo["flipped"]:
                    self.txt_history.insert(tk.END,
                        "漏检说明：%d 个比特已被翻转，但同一帧内偶数个错误不改变 1 的个数奇偶性，"
                        "校验位仍然匹配，奇偶校验无法发现该错误。\n" % len(self.demo["flipped"]), "channel")
            else:
                self.txt_history.insert(tk.END, "\n检出 %d 帧错误，错误帧序号: %s\n"
                                        % (bad, self.demo["errors"]), "error")
                self.txt_history.insert(tk.END,
                    "提示：奇偶校验只能检出奇数个比特错误；若一帧内翻转偶数位会漏检。\n", "channel")
            self.txt_history.see(tk.END)
            self.is_auto_playing = False
            self.btn_auto.config(text="自动播放 ↻")
        self.txt_history.config(state=tk.DISABLED)
        self.draw_stream()

    def toggle_auto_play(self):
        """自动播放接收检测过程（用 after 定时，不阻塞界面）。"""
        if not self.demo:
            self.log("请先点击「载入并发送」。", "error")
            return
        if self.is_auto_playing:
            self.is_auto_playing = False
            self.btn_auto.config(text="自动播放 ↻")
            return
        if self.step_index >= len(self.demo["results"]):
            self.log("已检测完毕，请重新载入后再播放。", "init")
            return
        self.is_auto_playing = True
        self.btn_auto.config(text="暂停播放 ‖")
        self.auto_loop()

    def auto_loop(self):
        if self.is_auto_playing and self.step_index < len(self.demo["results"]):
            self.step_receive()
            self.root.after(900, self.auto_loop)

    def reset_machine(self):
        self.is_auto_playing = False
        self.btn_auto.config(text="自动播放 ↻")
        self.demo = None
        self.step_index = 0
        self.lbl_stage.config(text="阶段: 就绪", fg="#0056B3", bg="#E6F2FF")
        self.lbl_mode.config(text="校验方式: 偶校验")
        self.lbl_frames.config(text="总帧数: 0")
        self.lbl_result.config(text="检测结果: 待检测", fg="#D9480F", bg="#FFF3BF")
        self.reset_history_log()
        self.populate_table()
        self.draw_stream()

    def log(self, text, tag="init"):
        self.txt_history.config(state=tk.NORMAL)
        self.txt_history.insert(tk.END, text + "\n", tag)
        self.txt_history.see(tk.END)
        self.txt_history.config(state=tk.DISABLED)

    def _on_root_configure(self, event):
        try:
            self.draw_stream()
        except Exception:
            pass


# ==================================================================
# 5. 启动入口
# ==================================================================
if __name__ == "__main__":
    if "--cli" in sys.argv or not TK_AVAILABLE:
        if not TK_AVAILABLE:
            print("提示：当前 Python 未安装 tkinter，已自动切换到命令行演示模式。\n")
        run_cli()
    else:
        root = tk.Tk()
        app = AsciiParityApp(root)
        root.mainloop()
