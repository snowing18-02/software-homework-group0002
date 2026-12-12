# ASCII 码与奇偶校验通信演示系统

> ASCII & Parity Check Simulator  
> 项目组：无限纸带漫游指南

## 一、项目简介

本项目是《计算机与专业基础研讨》综合实验的桌面演示程序。系统使用 Python 与 Tkinter 图形库，完整模拟以下通信过程：

1. **发送端**：把输入字符编码为 7 位标准 ASCII 二进制；
2. **校验位生成**：按奇校验或偶校验计算 1 位校验位，组成 8 位传输帧；
3. **信道传输**：可模拟无干扰、单比特翻转、双比特翻转等信道干扰；
4. **接收端**：按 8 位切分比特流，分离数据位与校验位，重新计算校验位并逐帧检测；
5. **结果展示**：通过比特流纸带、运行日志、规则速查表和 ASCII 对照表展示完整过程。

本程序重点帮助初学者直观理解 **字符编码、帧结构、奇偶校验和差错检测** 的基本原理。

## 二、主要功能

- **自定义文本发送**：输入标准 ASCII 字符（0~127），逐字符生成 8 位帧。
- **奇校验 / 偶校验切换**：下拉选择校验方式，系统自动计算校验位。
- **信道干扰模拟**：
  - 无干扰；
  - 翻转首帧第 1 个数据位；
  - 随机翻转 1 位；
  - 翻转同一帧 2 位，用于演示奇偶校验的漏检局限。
- **单步接收**：逐帧展示收到的数据位、校验位、重算校验位和检测结论。
- **自动播放**：按固定间隔自动执行接收检测过程。
- **可视化比特流纸带**：校验位橙色标识，翻转位红色标识，当前检测帧蓝色高亮。
- **规则速查表**：右侧常驻显示帧结构、奇偶校验规则、检错能力和当前字符 ASCII 对照表。
- **命令行降级模式**：无 Tkinter 环境时可运行 `--cli` 模式，保证核心逻辑可验证。

## 三、安装与运行

### 1. 环境依赖

- 操作系统：Windows 10/11、macOS 或 Linux；
- Python 版本：Python 3.8 及以上；
- 图形界面依赖：Tkinter，通常随 Python 自带；
- Linux 如提示缺少 Tkinter，可安装：

```bash
sudo apt install python3-tk
```

### 2. 源码运行方式

```bash
# 1. 克隆项目到本地
git clone 【请替换为真实仓库地址】

# 2. 进入项目目录
cd ascii-parity-demo

# 3. 运行图形界面
python ascii_parity_demo.py

# 4. 强制命令行演示模式
python ascii_parity_demo.py --cli
```

### 3. 可执行文件运行方式

如仓库中已提交 `ascii_parity_demo.exe`，可直接双击运行。  
如未提交 exe，请删除本节，避免误导使用者。

## 四、运行截图

### 1. 主界面

![主界面运行截图](docs/screenshot-main.png)

### 2. 检测到错误帧

![错误帧检测截图](docs/screenshot-error.png)

> 说明：截图需由小组成员实际运行程序后截取，放入 `docs/` 目录。不要保留占位路径而不放图片。

## 五、项目目录结构

```text
ascii-parity-demo/
├── README.md
├── Project_Requirements_and_Design.md
├── AI_Prompts_Log.md
├── LICENSE
├── .gitignore
├── ascii_parity_demo.py
├── test_core.py
└── docs/
    ├── screenshot-main.png
    ├── screenshot-error.png
    ├── frame-structure.png
    └── ai-output-1.png
```

## 六、Gitee / GitHub 仓库与 Git 协作记录

- 仓库地址：【请替换为真实仓库链接】
- 访问权限：公开；如为私有，请提前给教师添加访问权限。

### 1. 分支记录

| 分支名 | 用途 | 负责人 |
|---|---|---|
| `main` | 主分支，存放最终稳定版本 | 【请填写】 |
| `docs/feature-proposal` | 需求文档与选题方案 | 【请填写】 |
| `feature/core-logic` | ASCII 编解码、奇偶校验、信道干扰核心逻辑 | 【请填写】 |
| `feature/ui-layout` | Tkinter 界面布局与响应式开发 | 【请填写】 |
| `feature/canvas-tape` | Canvas 比特流纸带绘制与动画 | 【请填写】 |

### 2. 核心提交记录

> 请不要编造 commit hash。提交前运行以下命令，把真实输出粘贴到此处或截图放入 `docs/`：

```bash
git log --oneline --graph --all
```

真实提交记录节选：

```text
【请替换为真实 git log 输出】
```

### 3. Pull Request 与代码审查

| PR 编号 | 来源分支 | 目标分支 | 审查人 | 结果 |
|---|---|---|---|---|
| #【请填写】 | `feature/core-logic` | `main` | 【请填写】 | 已合并 |
| #【请填写】 | `feature/ui-layout` | `main` | 【请填写】 | 已合并 |
| #【请填写】 | `feature/canvas-tape` | `main` | 【请填写】 | 已合并 |

### 4. 合并冲突与解决记录

- 冲突文件：【请填写，例如 `ascii_parity_demo.py`】
- 冲突原因：两名成员同时修改了【请填写，例如主窗口初始化参数 / 字体缩放函数】。
- 冲突标记截图：`docs/conflict-resolution.png`
- 解决方式：通过 `git pull` 触发冲突，在 VS Code 中识别 `<<<<<<< HEAD`、`=======`、`>>>>>>>` 标记，经小组协商保留【请填写】方案，重新运行程序验证后提交。
- 解决冲突的 commit：【请替换为真实 commit hash】

## 七、核心代码结构

| 模块 | 主要函数 / 类 | 说明 |
|---|---|---|
| 核心逻辑 | `char_to_ascii_bits` | 字符转 7 位 ASCII |
| 核心逻辑 | `calc_parity_bit` | 计算奇偶校验位 |
| 核心逻辑 | `build_frame` | 生成 8 位帧 |
| 核心逻辑 | `simulate_channel` | 模拟信道比特翻转 |
| 核心逻辑 | `receive` | 接收端切帧与校验 |
| 流程编排 | `run_demo` | GUI 与 CLI 共用总流程 |
| 图形界面 | `AsciiParityApp` | Tkinter 主界面 |
| 命令行 | `run_cli` | 无 Tkinter 时降级演示 |

## 八、测试

运行核心逻辑测试：

```bash
python test_core.py
```

测试覆盖：

- 偶校验校验位计算；
- 奇校验校验位计算；
- 单比特错误可检出；
- 同一帧两位翻转漏检；
- 无干扰时字符可正确还原。

## 九、贡献者名单

| 姓名 | 学号 | 组内角色 | 主要贡献 |
|---|---|---|---|
| 张政 | 2610251264 | 项目经理 | 项目统筹、Git 规范、代码合并、README 撰写 |
| 刘奥驰 |2610251324| UI/UX 交互设计师 | 界面原型、布局与样式设计 |
| 吕君浩 | 2610251404 | 课堂展示负责人 | 课堂 PPT、现场演示与答辩 |
| 王永科 | 2610250868 | 算法工程师 | ASCII 编解码、奇偶校验、信道干扰模型 |
| 陈奥运 | 2610251393 | 技术文档工程师 | 需求文档、测试用例 |
| 孙晨希 | 2610251202 | QA 测试与媒体制作 | 功能测试、Bug 追踪、演示视频 |

## 十、开源协议

本项目采用 **MIT License** 开源协议，详见根目录 `LICENSE` 文件。欢迎用于计算机科学教学与展示。