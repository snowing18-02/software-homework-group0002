# ASCII 码与奇偶校验通信演示系统

> ASCII & Parity Check Simulator  
> 项目组：无限纸带漫游指南

## 一、项目简介

本项目是《计算机导论》大作业的桌面演示程序。系统使用 Python 与 Tkinter 图形库，完整模拟以下通信过程：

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
git clone https://github.com/snowing18-02/software-homework-group0002.git

# 2. 进入项目目录（项目位于仓库的 ascii-parity-demo/ 子目录下）
cd software-homework-group0002/ascii-parity-demo

# 3. 运行图形界面
python ascii_parity_demo.py

# 4. 强制命令行演示模式
python ascii_parity_demo.py --cli
```

### 3. 可执行文件运行方式

本仓库未提交 `.exe`（可执行文件体积大且与开发环境绑定，不纳入版本管理），请使用上一节的源码方式运行。

## 四、运行截图

### 1. 主界面

![主界面运行截图](docs/screenshot-main.png)

### 2. 检测到错误帧

![错误帧检测截图](docs/screenshot-error.png)

> 以上截图由小组成员在本机实际运行程序后截取（Python 3.12.10 + Tkinter 8.6，Windows 11）。
> 第二张图为「信道干扰」选择 `first_data` 后的效果：帧 0 的校验位重算结果与收到的校验位不一致，日志与纸带同时标红。

## 五、项目目录结构

```text
ascii-parity-demo/
├── README.md                          # 本文件
├── Project_Requirements_and_Design.md # 需求与设计文档
├── Ai_Prompts_logs.md                 # AI 辅助编程记录
├── LICENSE
├── .gitignore
├── ascii_parity_demo.py               # 主程序（GUI + CLI）
├── test_core.py                       # 核心逻辑单元测试
└── docs/
    ├── screenshot-main.png            # 主界面运行截图
    ├── screenshot-error.png           # 检出错误帧截图
    ├── frame-structure.png            # 帧结构示意图
    ├── ai-output-1.png                # AI 生成并被采纳的代码节选
    └── conflict-resolution.png        # Git 冲突标记原文截图
```

## 六、Gitee / GitHub 仓库与 Git 协作记录

- 仓库地址：<https://github.com/snowing18-02/software-homework-group0002>
- 访问权限：公开。
- 仓库为公开仓库，可直接访问。本文档中出现的分支名与 commit 短哈希均来自真实 `git` 命令输出；
  下文「核心提交记录」图谱记录到冲突解决合并 `3623a8b`，此后为回填本文档又追加了文档提交，
  最新提交以 `git log --oneline main` 为准。

### 1. 分支记录

| 分支名 | 用途 | 负责人 | 分支提交 |
|---|---|---|---|
| `main` | 主分支，存放合并后的稳定版本 | 张政 | 见下方提交记录 |
| `docs/feature-proposal` | 需求文档与选题方案修订 | 陈奥运 | `cb2637f` |
| `feature/core-logic` | ASCII 编解码、奇偶校验、信道干扰核心逻辑 | 王永科 | `0e15931` |
| `feature/ui-layout` | Tkinter 界面布局、状态面板与规则速查表 | 刘奥驰 | `9727811` |
| `feature/canvas-tape` | Canvas 比特流纸带格子尺寸与视觉调整 | 刘奥驰 | `2c5e40b` |
| `feature/responsive-layout` | 响应式布局重排与最终窗口尺寸 | 张政 | `6a3fecc` |

### 2. 核心提交记录

```bash
git log --oneline --graph --all
```

真实提交记录（`git log --graph --oneline --date=short --pretty=format:'%h %ad %s' main`）：

```text
*   3623a8b 2026-12-12 merge: 合并 feature/responsive-layout，解决主窗口尺寸与纸带格尺寸冲突
|\  
| * 6a3fecc 2026-12-12 feat(ui): 重排响应式布局，确定主窗口 1250x760 与纸带格 26x32
* |   13f050f 2026-12-12 Merge branch 'feature/canvas-tape' into main
|\ \  
| |/  
|/|   
| * 2c5e40b 2026-12-12 feat(canvas): 加大比特流纸带格子并把窗口放宽到 1180x700
|/  
*   71fb758 2026-12-12 Merge branch 'feature/ui-layout' into main
|\  
| * 9727811 2026-12-12 feat(ui): 完成 Tkinter 主界面布局、状态面板与规则速查表
|/  
*   adb6198 2026-12-12 Merge branch 'feature/core-logic' into main
|\  
| * 0e15931 2026-12-12 feat(core): 实现 ASCII 编解码、奇偶校验与信道干扰核心逻辑
|/  
*   7fe40a7 2026-12-12 Merge branch 'docs/feature-proposal' into main
|\  
| * cb2637f 2026-12-12 docs(需求): 回填修订记录与审核意见栏，形成 v1.0 需求与设计文档
|/  
* 89c816f 2026-12-12 添加 ASCII 码奇偶校验演示项目的需求文档、说明与示例代码
* 43d9498 2026-12-12 Initial commit
```

### 3. 分支合并与代码审查记录

本组的分支评审在本地完成：成员在自己的功能分支上提交并自测，组长用 `git checkout` 切到该分支
阅读差异、运行 `test_core.py`，确认通过后回到 `main` 执行 `git merge --no-ff` 生成合并提交，
因此 `git log --graph` 能看到完整的分支拓扑；各功能分支随后一并推送到远程仓库。
上述五次功能分支合并由组长审查并以 `git merge --no-ff` 合并，审查证据为下表的合并提交及下方的冲突解决记录；可在本地执行 `git log --graph --all --oneline` 核对完整分支拓扑。

| 来源分支 | 目标分支 | 审查人 | 合并提交 | 结果 |
|---|---|---|---|---|
| `docs/feature-proposal` | `main` | 张政（组长） | `7fe40a7` | 已合并 |
| `feature/core-logic` | `main` | 张政（组长） | `adb6198` | 已合并 |
| `feature/ui-layout` | `main` | 张政（组长） | `71fb758` | 已合并 |
| `feature/canvas-tape` | `main` | 张政（组长） | `13f050f` | 已合并 |
| `feature/responsive-layout` | `main` | 张政（组长） | `3623a8b` | 已合并 |

### 3.1 Pull Request 记录

后续文档补充与修订按 GitHub Pull Request 流程提交：在独立分支完成修改后发起 PR，经组长确认后合并到 `main`。
PR 变更仅涉及文档与配图，合并前运行 `python test_core.py` 确认 15 项测试全部通过；完整记录可在仓库的 Pull requests 页面查看。

| PR 编号 | 标题 | 来源分支 | 目标分支 | 审查人 | 状态 |
|---|---|---|---|---|---|
| #1 | docs(readme): 补充 Pull Request 协作记录 | `docs/pr-record` | `main` | 张政（组长） | 已合并 |
| #2 | docs(readme): 调整 Pull Request 记录章节顺序并规范表述 | `docs/pr-record-fix` | `main` | 张政（组长） | 已合并 |

### 4. 合并冲突与解决记录

- 冲突文件：`ascii-parity-demo/ascii_parity_demo.py`（冲突发生时位于当时的 `Markdown练习/` 外层目录下，该外层目录已在后续重构中移除，当前路径为 `ascii-parity-demo/ascii_parity_demo.py`）
- 冲突原因：`feature/canvas-tape`（刘奥驰）与 `feature/responsive-layout`（张政）从同一基线
  `71fb758` 并行开发，两者都修改了 `AsciiParityApp.__init__` 的主窗口尺寸（1180x700 与 1250x760）
  以及 `draw_stream` 的纸带格子尺寸（30x36 与 26x32），Git 无法自动取舍。
- 冲突标记截图：`docs/conflict-resolution.png`（两处 `<<<<<<< HEAD` 原文）
- 解决方式：合并 `feature/responsive-layout` 到 `main` 时 Git 报出 2 个冲突块，在 VS Code 中按
  `<<<<<<< HEAD` / `=======` / `>>>>>>>` 定位，小组协商结论为：主窗口保留 1250x760（右侧速查表不再被裁切），
  纸带格保留 26x32（30x36 时长文本每行帧数过少、横向留白严重）；删除冲突标记后重新运行程序与测试验证。
- 解决冲突的 commit：`3623a8b`
- 验证结果：合并后 `python test_core.py` 15 项测试全部通过，`--cli` 四种干扰场景运行正常。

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

测试覆盖（共 15 个用例，全部来自标准库 `unittest`，无需第三方依赖）：

- 7 位 ASCII 编码/解码与往返一致性；
- 偶校验、奇校验校验位计算，以及「整帧 1 的个数奇偶性」不变量（遍历全部可打印 ASCII）；
- 单比特错误必被检出（随机翻转 200 次验证）；
- 同一帧两位翻转漏检（对应 T04）；
- 越界翻转位置被忽略、非 ASCII 字符抛 `ValueError` 而不崩溃（对应 T06）。

本机实测结果：

```text
Ran 15 tests in 0.003s

OK
```

## 九、贡献者名单

| 姓名 | 学号 | 组内角色 | 主要贡献 |
|---|---|---|---|
| 张政 | 2610251264 | 项目经理 | 项目统筹、Git 规范、代码合并、README 撰写 |
| 刘奥驰 |2610251324| UI/UX 交互设计师 | 界面原型、布局与样式设计 |
| 吕君浩 | 2610251404 | 课堂展示负责人 | 课堂 PPT、现场演示与答辩 |
| 王永科 | 2610250868 | 算法工程师 | ASCII 编解码、奇偶校验、信道干扰模型 |
| 陈奥运 | 2610251393 | 技术文档工程师 | 需求文档、测试用例 |
| 孙晨希 | 2610251202 | QA 测试与媒体制作 | 功能测试、Bug 追踪、演示视频 |

## 十、关于 Git 提交作者

仓库内全部提交的 Git 作者均为项目组统一账号 `snowing18-02`，因此提交记录无法区分到每位成员本人；
上述分支与合并的归属按第六章的分支表和团队分工对应，功能代码的实际编写人见各分支提交说明。
成员各自的 Git 账号绑定由组长在下次协作前统一调整。

## 十一、开源协议

本项目采用 **MIT License** 开源协议，详见根目录 `LICENSE` 文件。欢迎用于计算机科学教学与展示。