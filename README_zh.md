<div align="center">

<img src="atm_icon.png" width="150" alt="atm — Atomic Templates Management">

# atm — Atomic Templates Management

**给 Gaussian 配的命令行小工具：格式转换、能量提取、坐标提取，告别 Ctrl+C / Ctrl+V。**

[English](README.md) | [简体中文](README_zh.md)

</div>

---

## atm是什么小工具

`atm` 是给Gaussian计算化学工作者的一套Python小脚本，以 `atm.py` 为统一接口。它直接读取 Gaussian 的文本输出文件（`*.out` / `*.log`），把输出文件变成能用的东西：

* 一次性把当前目录下**所有**输出文件的能量与热力学数据汇总成一张 Excel 表；
* 把整条优化 / IRC 轨迹的每一帧坐标导出成 XYZ；
* 从任意一个旧任务的任意一帧，直接生成下一个任务（opt / TS / freeze / scan / IRC / 单点）的 `.gjf`；
* 在终端里快速看一眼元素的电子排布。

对初学者，`atm` 省掉了写输入文件的繁琐，同时生成的就是规范格式的输入文件；对老手，
它是替代一串复制粘贴的懒人小玩具。

全部功能只靠一个命令加一个纯文本配置文件驱动 —— 没有 GUI、没有数据库、没有工程文件，SSH 远程登录、Slurm 登录节点、Windows 本地文件夹里用法完全一致。

## 功能一览

| 类别          | 命令                                                            | 作用                                                                    |
|:----------- |:------------------------------------------------------------- |:--------------------------------------------------------------------- |
| **能量**      | `es`                                                          | 把当前目录下所有 `*.out` 的 SCF 能、零点能、热校正、最低频率、ΔH/ΔG 汇总到 `Energy_Summary.xlsx` |
|             | `ge`                                                          | 在屏幕上打印**单个**输出文件的同类信息                                                 |
|             | `estable`                                                     | 导出精简热力学表（`Structures, ZPE, tcH, tcG, E, Imaginary Frequency`）到 Excel  |
| **坐标**      | `xyz`                                                         | 把所有 `*.out` 的末帧坐标追加到一个 `coordinates.xyz`                              |
|             | `each_xyz`                                                    | 每个 `*.out` 的末帧坐标各自写成同名 `*.xyz`                                        |
|             | `step_xyz`                                                    | 导出某个输出文件的第 *N* 帧，或整条轨迹                                                |
|             | `irc2xyz`                                                     | 把 IRC 输出按点拆成逐个 XYZ（含过渡态点）                                             |
| **格式 → 输入** | `opt` `freeze` `ts` `scan` `irc` `sp`                         | 现场输入坐标，生成对应任务模板                                                       |
|             | `xyz2opt` `xyz2freeze` `xyz2ts` `xyz2scan` `xyz2sp`           | 由 `*.xyz` 生成 Gaussian 输入文件                                            |
|             | `out2opt` `out2freeze` `out2ts` `out2scan` `out2irc` `out2sp` | 由 `*.out` 的第 *N* 帧生成 Gaussian 输入文件                                    |
|             | `out2rp` / `out2pr`                                           | 沿虚频方向正负微扰，构造反应物 / 产物初猜                                                |
|             | `ircsplit`                                                    | 把 IRC 拆成逐点单点任务（每个 IRC 点一个 `.gjf`）                                     |
| **元素**      | `e2n` / `n2e`                                                 | 几何文件里元素 ⇄ 原子序数就地互转                                                    |
|             | `ptab`                                                        | 打印元素电子排布与轨道图                                                          |
| **其他**      | `default`                                                     | 查看 / 永久修改模板使用的默认方法和基组                                                 |
|             | `ee`                                                          | 由 ΔG 计算对映体比例与 ee 值                                                    |
|             | `ecd`                                                         | 把所有输出文件的 TD-DFT（ECD）结果导出为 `ECD_summary.xlsx`                          |
|             | `help` / `usage`                                              | 每个选项的详细说明 / 精简的选项-参数表                                                 |

完整说明见 **[使用手册](docs/manual_zh.md)**。

## 依赖

* Python **3.6+**（在 3.10 上测试）
* `numpy`、`pandas`、`XlsxWriter`、`tqdm`，仅此四项
* Gaussian 09 / 16 的输出文件（`*.out` / `*.log`）

```bash
git clone https://github.com/<your-account>/atm.git
cd atm
pip install -r requirements.txt
```

## 让 `atm` 成为一个命令

`atm.py` 用同目录下的模块互相 import，因此所有 `.py` 文件要放在一起。把这个目录加入
`PATH`（或直接在该目录下工作），再起一个短别名即可。

**Linux / macOS**

```bash
chmod +x atm.py
alias atm='python3 /path/to/atm/atm.py'     # 写进 ~/.bashrc
```

**Windows（cmd / PowerShell）** —— 在 `atm.py` 旁边新建 `atm.bat`：

```bat
@echo off
python "%~dp0atm.py" %*
```

然后把该目录加入 `PATH`，或直接 `python atm.py ...`。

## 快速上手

```bash
cd test_files

atm ge HF.out          # 单个任务的能量与热力学
atm xyz                # 所有 *.out -> coordinates.xyz
atm each_xyz           # 每个 *.out -> 各自的 *.xyz
atm step_xyz TS.out 5  # TS.out 第 5 帧 -> TS_step_5.xyz
atm out2ts HF.out 4    # HF.out 第 4 帧 -> 一个 TS 输入文件
atm ptab Co            # 钴的电子排布
```

每次运行都会读取**当前工作目录**下的 `atm_setting.ini`（不存在则自动生成），其中保存了
生成 `.gjf` 时使用的方法、基组、内存、核数与溶剂化模型：

```ini
nprocshared = 28
required memory = 60
functional method = b3lyp
basis = genecp
SCRF for all jobs = False
Solvent model = SMD
Solvent = dichloromethane
```

配置按目录生效，所以不同项目可以各自保留一套默认值。既可以手工编辑，也可以用
`atm default m06l def2tzvp` 永久修改。

## 工作原理

```
*.out / *.log  ──►  关键词解析  ──►  能量 / 几何
                                        │
atm_setting.ini ──► 任务模板 ──► *.gjf  │
                                        ▼
                              *.xyz、*.xlsx、屏幕输出
```

`atm` 不做任何化学层面的重新计算：它只认 Gaussian 的标准锚点（`Standard orientation`、`Input orientation`、`SCF Done`、`Frequencies --`、`Thermal correction`、`Excited State`、`Path Number` …）然后把找到的内容重新排版。
这样实现透明、便于审查，也能兼容不同版本的 Gaussian 输出。

## 测试文件

`test_files/` 里放了几个真实的 Gaussian 16 输出，可以随意折腾 —— 小分子、一个阴离子、一个过渡态，以及一条完整的 IRC。每个文件适合演示什么，见[`test_files/README.md`](test_files/README.md)。

## 已知局限

都是为了保持轻量而做的有意取舍，完整列表见[`docs/manual_zh.md`](docs/manual_zh.md#8-已知局限)：

* 生成的 `.gjf` 里电荷与自旋多重度固定为 `0 1`，离子/自由基请手动改这一行。
* `e2n` / `n2e` 就地改写几何文件并重新补齐元素列，建议只转换一次并留一份原件。
* `es` 表里的 `ΔH` / `ΔG` 两列是预留的，固定为空。
* `step_xyz` 只导出带 `SCF Done` 能量的帧，即真正属于该任务记录的帧。

## 参与贡献

欢迎提 issue 和 PR。请附上 Gaussian 版本、Python 版本、完整命令行与 traceback；需要复现文件时请尽量裁剪到最小可复现规模，`test_files/` 展示了合适的详细程度。
