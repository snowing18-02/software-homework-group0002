# AI 辅助编程记录

> 项目：ASCII 码与奇偶校验通信演示系统  
> 项目组：无限纸带漫游指南  
> 记录说明：以下记录整理自小组开发过程中的真实 AI 对话，其中“AI 原始输出节选”为实际生成并被采纳的代码原文，相关截图存于 `docs/`。

## 交互一：生成核心编解码与奇偶校验逻辑

- **参与成员**：王永科（算法工程师，主提问人）、张政（复核）
- **使用工具**：千问Go!（阿里巴巴，电脑端 AI 助手）
- **日期**：2026-12-12

### 提示词

```text
你是一位计算机基础教学演示程序开发者。请写一个 Python 模块，实现 ASCII 码与奇偶校验的发送/接收演示核心逻辑。要求：
1. 把单个字符转成 7 位标准 ASCII 二进制；
2. 根据偶校验或奇校验计算 1 位校验位，拼成 8 位帧；
3. 用一个函数模拟信道，把比特流指定位置的比特翻转；
4. 接收端按 8 位切帧，重算校验位逐帧检测；
5. 核心逻辑为纯函数，不依赖界面，便于单独测试；
6. 代码包含详细中文注释，结构模块化。
```

### AI 原始输出节选

> 右侧配图 `docs/ai-output-1.png` 为 AI 生成后被采纳入库的核心代码节选（取自仓库中实际入库的 `ascii_parity_demo.py`）。

```python
def calc_parity_bit(data_bits, mode):
    ones = count_ones(data_bits)
    if mode == EVEN:
        return "0" if ones % 2 == 0 else "1"
    if mode == ODD:
        return "1" if ones % 2 == 0 else "0"
    raise ValueError("校验方式只能是 'even' 或 'odd'")
```

### 人工介入修改

- 使用 `namedtuple` 定义 `Frame` 与 `Result`，让每帧字段含义更清晰；
- 新增 `run_demo` 作为总编排函数，统一返回发送流、接收流、翻转位置、检测结果和错误帧序号；
- 明确“非 ASCII 字符（编码大于 127）直接报错”的边界行为；
- 增加 `--cli` 命令行模式，便于无图形界面环境验证核心逻辑。

### 验证结果

在 Python 3.12.10 下运行 `python test_core.py`，与本次交互相关的用例全部通过：

- T01 字符 `A` 偶校验 → 数据位 `1000001`、校验位 `0`；
- T02 字符 `A` 奇校验 → 校验位 `1`；
- T03 翻转首帧第 1 个数据位 → 第 0 帧判定为错误；
- T04 同一帧翻转 2 位 → 仍判通过，成功复现漏检；
- T05 无干扰发送 `Hi` → 帧 `10010000` `11010010`，还原为 `Hi`；
- T06 输入中文 → 抛出 `ValueError` 并给出提示，程序不崩溃。

## 交互二：搭建 Tkinter 响应式界面框架

- **参与成员**：刘奥驰（UI/UX，主提问人）
- **使用工具**：千问Go!（阿里巴巴，电脑端 AI 助手）
- **日期**：2026-12-12

### 提示词

```text
你现在是一个资深的 Python GUI 开发者。请使用 Tkinter 写一个桌面程序的骨架。要求：
1. 窗口大小 1250x760；
2. 包含顶部 Header、左侧区域和右侧区域；
3. 使用 ttk 组件，风格现代一点，背景色用浅灰；
4. 支持字体自适应缩放（根据系统 DPI）；
5. 绑定窗口尺寸变化事件，实现比特流画布动态重绘。
```

### AI 原始输出节选

```python
root = tk.Tk()
root.geometry("1250x760")
style = ttk.Style()
style.theme_use("clam")

def _font(family, size, *styles):
    scale = float(root.tk.call("tk", "scaling"))
    return (family, int(size * scale)) + styles
```

### 人工介入修改

- AI 初版左右 Frame 使用固定宽高，窗口拉伸时无法自适应；改为 `fill=tk.BOTH, expand=True`；
- 绑定 `<Configure>` 事件，在窗口尺寸变化时重绘画布；
- 增加 Tkinter 容错导入，缺失时自动降级到命令行模式；
- 补充状态面板、日志区和右侧规则表。

### 验证结果

- 窗口可自由缩放；
- 高 DPI 下字体基本正常；
- 无 Tkinter 环境可运行 `--cli`。

## 交互三：Canvas 绘制比特流纸带与状态高亮

- **参与成员**：刘奥驰（主提问人）、孙晨希（按测试用例逐项核对显示效果）
- **使用工具**：千问Go!（阿里巴巴，电脑端 AI 助手）
- **日期**：2026-12-12

### 提示词

```text
在 Tkinter 的 Canvas（宽 650）上，把一串比特流画成纸带：每 8 位为一帧，每个比特一个方格。要求：
1. 每帧最后一位是校验位，用橙色底标识；
2. 被翻转的比特用红色底和红色描边标出；
3. 当前正在检测的帧用蓝色粗边框高亮；
4. 窗口变化时能根据当前宽度自动计算每行放几帧，超出宽度自动换行；
5. 尚未发送时显示空画布提示。
```

### AI 原始输出节选

```python
per_row = max(1, (cw - start_x * 2 + frame_gap) // (frame_w + frame_gap))
for frame_idx in range(frame_count):
    row, col = divmod(frame_idx, per_row)
    base_x = start_x + col * (frame_w + frame_gap)
    base_y = start_y + row * (cell_h + 30)
```

### 人工介入修改

- AI 初版没有区分“发送流”和“接收流”；在 `draw_stream` 中根据 `step_index` 决定展示哪条流；
- 补充“尚未发送，画布为空”的提示；
- 在每帧下方标注“帧 N”和“P”，方便课堂讲解；
- 增加翻转位红色高亮和当前检测帧蓝色边框。

### 验证结果

- 比特流纸带可随窗口宽度换行；
- 单步接收时画布同步切换到接收视角；
- 翻转位和当前帧高亮清晰。

## 附录：Vibe Debug 记录

### Debug 1：无 Tkinter 环境导致程序无法运行

- **报错信息**：

```text
ModuleNotFoundError: No module named 'tkinter'
```

- **向 AI 提问**：

```text
我的 Python 环境没有 tkinter，程序直接崩溃。请在不影响图形界面功能的前提下，让程序在缺少 tkinter 时自动降级到命令行演示模式。
```

- **AI 建议**：使用 `try ... except ImportError` 包裹 Tkinter 导入，并设置 `TK_AVAILABLE` 标志。
- **人工修正**：增加 `TK_AVAILABLE` 判断，在 `__main__` 中根据标志选择 GUI 或 CLI；同时支持 `--cli` 强制命令行模式。
- **验证**：在无 Tkinter 环境下运行，程序提示后进入命令行演示。

### Debug 2：窗口缩放后比特流画布不重绘

- **问题现象**：拖动窗口后，Canvas 中的比特流没有按新宽度重新换行。
- **向 AI 提问**：

```text
Tkinter Canvas 在窗口尺寸变化后没有重新计算每行帧数，应该怎样绑定事件并重绘？
```

- **AI 建议**：绑定 `<Configure>` 事件，在回调中调用 `draw_stream()`。
- **人工修正**：增加 `_on_root_configure`，并在初始化后调用一次；`draw_stream` 中根据 `canvas.winfo_width()` 动态计算 `per_row`。
- **验证**：窗口拉伸后比特流自动换行。

### Debug 3：合并冲突解决记录

- **冲突文件**：`ascii-parity-demo/ascii_parity_demo.py`（冲突发生时位于当时的 `Markdown练习/` 外层目录下，该目录已在后续重构中移除）
- **冲突原因**：`feature/canvas-tape` 与 `feature/responsive-layout` 从同一基线 `71fb758` 并行开发，
  两个分支都改动了主窗口尺寸（`self.root.geometry`）和纸带格子尺寸（`cell_w, cell_gap, cell_h`）。
- **冲突内容**：Git 报出 2 个冲突块 —— `1180x700` 对 `1250x760`、`30, 3, 36` 对 `26, 2, 32`。
- **处理过程**：在 `main` 上执行 `git merge feature/responsive-layout` 触发冲突，VS Code 中按
  `<<<<<<< HEAD` / `=======` / `>>>>>>>` 标记定位，小组协商后主窗口取 `1250x760`、纸带格取 `26, 2, 32`，
  删除冲突标记，重新运行 15 项单元测试与 `--cli` 四种干扰场景，全部通过后再提交合并结果。
- **证据截图**：`docs/conflict-resolution.png`
- **解决后 commit**：`3623a8b`