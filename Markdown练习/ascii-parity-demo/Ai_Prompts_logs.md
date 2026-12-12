# AI 辅助编程记录

> 项目：ASCII 码与奇偶校验通信演示系统  
> 项目组：无限纸带漫游指南  
> 记录说明：以下记录整理自小组开发过程中的真实 AI 对话。提交前请将“AI 原始输出节选”替换或补充为真实对话截图/原文，截图放入 `docs/`。

## 交互一：生成核心编解码与奇偶校验逻辑

- **参与成员**：【请填写】
- **使用工具**：【请填写，如 DeepSeek / Kimi / Cursor】
- **日期**：【请填写】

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

> 请将真实 AI 回复截图放入 `docs/ai-output-1.png`，并在下方粘贴原始代码节选。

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

- 偶校验、奇校验计算结果正确；
- 单比特翻转可检出；
- 无干扰时接收端可还原原文本。

## 交互二：搭建 Tkinter 响应式界面框架

- **参与成员**：【请填写】
- **使用工具**：【请填写】
- **日期**：【请填写】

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

- **参与成员**：【请填写】
- **使用工具**：【请填写】
- **日期**：【请填写】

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

- **冲突文件**：【请填写】
- **冲突原因**：两名成员同时修改了【请填写】。
- **处理过程**：通过 `git pull` 触发冲突，在 VS Code 中识别 `<<<<<<< HEAD` 冲突标记，小组协商保留正确代码，删除冲突标记，重新运行程序验证。
- **证据截图**：`docs/conflict-resolution.png`
- **解决后 commit**：【请替换为真实 commit hash】