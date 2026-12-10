<div align="center">

<img src="../atm_icon.png" width="110" alt="atm">

# atm 使用手册

**Atomic Templates Management —— 给 Gaussian 用的模板管理程序**

Weichi Chen · amonbelmont@163.com

</div>

---

## 目录

1. [概述](#1-概述)
2. [安装](#2-安装)
3. [命令格式](#3-命令格式)
4. [配置文件 atm_setting.ini](#4-配置文件-atm_settingini)
5. [选项说明](#5-选项说明)
6. [推荐流程](#6-推荐流程)
7. [测试文件](#7-测试文件)
8. [已知局限](#8-已知局限)
9. [问题反馈](#9-问题反馈)

---

## 1. 概述

Atomic Templates Management（**atm**）是一套面向 Gaussian 的 Python 程序，基于 Python 3.X （3.6 及以上）。写它的目的是把你从繁琐的 Ctrl+C、Ctrl+V 中解放出来 —— 尤其是当你想从输出 文件里抠出某一帧坐标、再生成一个 Gaussian 任务的时候。如果你刚接触量化计算，atm 生成的正是规范格式的输入文件，可以对照着学会不同任务的输入结构；如果你是老手，它会很顺手。

atm 的设计刻意保持简单：

* 只读**纯文本**的 Gaussian 输出（`*.out`，`ecd` 也支持 `*.log`）；
* 只写**纯文本**的 Gaussian 输入（`*.gjf`）、XYZ 文件与 Excel 汇总表；
* 生成输入文件所需的全部参数都放在当前目录下自动生成的 `atm_setting.ini` 里；
* Windows / Linux / macOS 用法一致，本地和 SSH 远程都一样。

## 2. 安装

只依赖少数几个 Python 包：**numpy**、**pandas**、**XlsxWriter**、**tqdm**。因此搭建环境非常
容易，照着包名复制即可：

```bash
pip install numpy pandas XlsxWriter tqdm
```

或者在仓库根目录：

```bash
pip install -r requirements.txt
```

请把本项目所有 `.py` 文件放在同一个目录里 —— `atm.py` 是以模块名直接 import 同级文件的（`xyz`、`templates`、`out2gjf` 等）。

### 让 `atm` 成为一个命令

**Linux / macOS**

```bash
chmod +x atm.py
alias atm='python3 /path/to/atm/atm.py'      # 写进 ~/.bashrc
```

**Windows** —— 在 `atm.py` 旁边新建 `atm.bat`：

```bat
@echo off
python "%~dp0atm.py" %*
```

并把该目录加入 `PATH`（或者直接 `python atm.py ...`）。

## 3. 命令格式

在终端里输入：

```bash
atm option argv1 argv2
```

* `option` 一律小写，是第一个参数；
* `argv1`、`argv2` 可省略，含义见[第 5 节](#5-选项说明)各选项，省略时使用默认值；
* 后缀很宽容：`atm ge HF` 等价于 `atm ge HF.out`，`atm xyz out` 写出 `out.xyz`，
  `atm out2opt mol` 读取 `mol.out`；
* 不带任何参数运行 `atm`，或执行 `atm help`，会打印功能说明表；选项无法识别时打印简表。

需要特别注意的是：atm 首次运行时会在**当前目录**下创建 `atm_setting.ini`，其中包含生成模板 文件所需的参数。如果当前目录没有这个文件，它会带着默认值自动生成。不同的目录可以配置不同 的参数。

## 4. 配置文件 `atm_setting.ini`

首次运行时生成，内容如下：

```ini
###   Parameters   ###
------

# number of processors
nprocshared = 28

# required memory (GB as default)
required memory = 60

# functional and basis set
functional method = b3lyp
basis = genecp

functional method for single point = m06l
basis for single point = genecp_sp

# SCRF calculation option
SCRF for all jobs = False
SCRF for single point = True
Solvent model = SMD
Solvent = dichloromethane

# only for mixed basis. DO NOT delete any empty line between genecp start and end
# genecp start

-C -H -S -N -F -Cl -O -B -P -Br -Si -K -Li -Na 0
6-31g**
****
-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi -Cs -Ag 0
sdd
****

-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi -Cs -Ag 0
sdd


# genecp end

# genecp for single point start
...
# genecp for single point end
```

| 键                                                               | 含义                                                                    |
|:--------------------------------------------------------------- |:--------------------------------------------------------------------- |
| `nprocshared`                                                   | 写入 `%nprocshared` 的值                                                  |
| `required memory`                                               | 写入 `%mem` 的值（自动补单位 GB）                                                |
| `functional method` / `basis`                                   | `opt`、`freeze`、`ts`、`scan`、`irc` 使用的方法与基组                             |
| `functional method for single point` / `basis for single point` | `sp` 类任务使用的方法与基组                                                      |
| `SCRF for all jobs`                                             | 为 `True` 时所有几何优化任务加上 `scrf=(model,solvent=...)`；只要不是字面量 `False` 就视为开启 |
| `SCRF for single point`                                         | 为 `True` 时单点任务使用 SCRF 关键词，否则写 `nosymm`                                |
| `Solvent model` / `Solvent`                                     | `scrf=(...)` 的两个参数                                                    |
| `genecp` 段                                                      | 当基组为 `genecp` 时，原样附加到任务末尾                                             |
| `genecp for single point` 段                                     | 单点任务的对应基组段（基组写作 `genecp_sp`）                                          |

几点需要知道的：

* 方法为 `b3lyp` 或 `pbe1pbe` 时会自动追加 `em=gd3bj`（Grimme D3(BJ) 色散校正），其它方法 只写 `# method/basis`；
* `basis for single point = genecp_sp` 是一个别名，实际写入的是 `genecp` + “genecp for single point”段；
* **电荷与自旋多重度不读 `.ini`**，生成的输入文件固定为 `0 1`，离子、自由基需要手动改；
* 检查点文件名是固定的：几何任务 `%chk=A.chk`，单点任务 `%chk=sp.chk`；
* IRC 任务的 `%chk` / `%oldchk` 来自源文件名，见 [`irc`](#514-irc) / [`out2irc`](#520-out2irc)。

配置文件随时可以手改，也可以用 [`atm default`](#51-default) 永久修改方法与基组。

## 5. 选项说明

### 5.1 `default`

用于查看当前使用的方法/基组。若要修改，可以编辑 `atm_setting.ini`，也可以直接：

```bash
atm default m06l def2tzvp
```

两个名称都会被转成小写并写回当前目录的 `.ini`，也就是说这个修改**对该目录永久生效**，
请谨慎。`atm default`（不带参数）只显示当前组合，不做任何修改，并返回状态码 0。

### 5.2 `es`

把当前目录下**所有**输出文件的能量信息汇总到一个 Excel 文件。默认文件名为
`Energy_Summary.xlsx`，可用 `argv1` 改名：

```bash
atm es
atm es filename
```

`argv1` 是**要写出**的文件名（缺少 `.xlsx` 会自动补上），不是要读取的文件。

表格按“每个输出文件两列”分块排列：

| A 列                       | B 列          | C 列          |
|:------------------------- |:------------ |:------------ |
| `Name`                    | `HBr.out`    |              |
| `SCF E`                   | −2574.144745 |              |
| `Zero-point correction`   | 0.006117     | −2574.138628 |
| `Thermal correction to E` | 0.008477     | −2574.136268 |
| `Thermal correction to H` | 0.009422     | −2574.135324 |
| `Thermal correction to G` | −0.013106    | −2574.157851 |
| `Freq`                    | 2685.0506    |              |
| `ΔH`                      | *（预留）*       |              |
| `ΔG`                      | *（预留）*       |              |

每块的第二列是 Gaussian 在热校正旁边打印的“Sum of electronic and …”能量。单元格 `A1` 固定写着 `627.5095`，即 Hartree → kcal mol⁻¹ 的换算因子，方便直接在表里换算。

文件按字母序处理（Python 的 `sorted()`，所以 `job10` 排在 `job2` 前面）。**8 个**输出文件
并排放在一屏内；若目录里文件更多，其余的会写在下面新的一组里，每组 8 个并重复表头行。

### 5.3 `ge`

`es` 导出全部文件；如果只想看某一个文件的能量信息，用 `ge`：

```bash
atm ge CO.out
```

能量信息会打印在屏幕上。忘了写 `.out` 后缀也没关系。文件不存在时会给出提示，而不是抛异常。

> `ge` 必须带 `argv1`；不带文件名时会打印用法行并以状态码 1 退出。

### 5.4 `estable`

把当前目录下所有 `*.out` 的热力学数据导出成一张紧凑的表 `energy_table.xlsx`
（也可用 `argv1` 改名），每个结构一行：

| Structures | ZPE      | tcH      | tcG       | E           | Imaginary Frequency |
|:---------- |:-------- |:-------- |:--------- |:----------- |:------------------- |
| HF         | 0.009471 | 0.012776 | −0.006931 | −100.258436 |                     |
| TS         | 0.214375 | 0.229131 | 0.172918  | −685.920149 | 429.8341i           |
| IRC        |          |          |           | −686.002544 |                     |

虚频以“正数 + i”的形式给出。该选项没有列在 `usage()` 里，但做反应能量表时非常顺手。

```bash
atm estable
atm estable mysummary
```

### 5.5 `xyz`

把当前目录下所有输出文件的**末帧**坐标导出到一个文件，默认名为 `coordinates.xyz`：

```bash
atm xyz
atm xyz test.xyz
```

可用 `argv1` 改名，省略 `.xyz` 后缀同样有效。文件里每一帧都是标准 XYZ 块，注释行带着文件名
与最终的 `SCF Done` 能量：

```
2
HF    SCF Done: E= -100.258436
 F              0.000000    0.000000    0.088000
 H              0.000000    0.000000   -0.792000
```

### 5.6 `each_xyz`

把每个输出文件的末帧坐标导出到各自的 `.xyz` 文件：

```bash
atm each_xyz
```

`HF.out` → `HF.xyz`，`OTf-.out` → `OTf-.xyz`，依此类推。同名文件会被覆盖。

### 5.7 `step_xyz`

从某个输出文件中提取指定的一帧：

```bash
atm step_xyz test.out 6
```

结果写成 `test_step_6.xyz`。帧号从 **1** 开始，按输出里的 `Standard orientation` 块
（无对称性时为 `Input orientation` 块）顺序编号；注释行记录帧号、文件名以及对应的 SCF 能量。

若想把这个文件的所有帧导出成一个多帧 `.xyz`：

```bash
atm step_xyz test.out -1
```

写出 `test.xyz`。

### 5.8 `e2n`

把几何文件中的元素符号转换成原子序数。请注意几何文件有格式要求：每行元素符号前需要一个 空格，建议直接从 GaussView 复制坐标。默认文件名是 `geom`。如果你用过sobereva的MECP程序，就必须先把元素转成原子序数再运行 MECP。

```bash
atm e2n geom
```

Gaussian 输入文件同样适用：

```bash
atm e2n test.gjf
```

转换是**就地修改**，想保留原文件请先备份。

### 5.9 `n2e`

`e2n` 的逆操作：把原子序数转换回元素符号，用法与 `e2n` 相同。

```bash
atm n2e test.gjf
```

### 5.10 `opt`

生成 opt 类型任务。opt 关键词写在 `templates.py` 中
（`opt=(maxstep=4,notrust) freq`），方法与基组取自 `atm_setting.ini`：

```bash
atm opt opt_job.gjf
```

输入命令后会提示输入坐标，输入完成后**再敲一次回车**（空行）结束：

```
please input the geometry:
C   0.000000   0.000000   0.000000
H   1.089000   0.000000   0.000000
```

生成的文件包含 `%nprocshared`、`%mem`、`%chk=A.chk`、路由段、标题行
`Charge and Spin multiplicity`、电荷多重度行 `0 1`、你输入的坐标，以及（若基组为 `genecp`） `.ini` 中的基组/ECP 段。

### 5.11 `freeze`

生成 freeze 类型任务：
`opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq geom=modred`。

```bash
atm freeze freeze_job.gjf
```

生成 `freeze_job.gjf` 之后，需要自己指定冻结哪些原子 —— 文件里只有占位行：

```
B ATOM1 ATOM2 F
```

**不要立刻提交任务！**

### 5.12 `ts`

生成过渡态任务：`opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq`。

```bash
atm ts ts_job.gjf
```

注意：对于TS的结构初猜，一般可以用 [`out2ts`](#518-out2ts) 从 scan/freeze/opt 的某一帧获取。

### 5.13 `scan`

生成 scan（柔性扫描）任务：`opt=(maxstep=4,notrust,modred)`。

```bash
atm scan scan_job.gjf
```

生成 `scan_job.gjf` 之后，需要自己指定扫描哪些原子，占位行为：

```
B ATOM1 ATOM2 S 50 0.04
```

（50 步、每步 0.04 Å）。**不要立刻提交任务！**

### 5.14 `irc`

生成一个从 TS 的检查点读取几何与力常数的 IRC 任务：

```bash
atm irc ts_job
```

写出 `irc_ts_job.gjf`，内容包含：

```
%nprocshared=28
%mem=60GB
%oldchk=ts_job.chk
%chk=ts_job_irc.chk
# b3lyp/genecp em=gd3bj irc=(LQA,rcfc,maxpoint=60,stepsize=10) geom=chk guess=read
...
```

`%oldchk` 指向 `<name>.chk`，因此对应任务的检查点文件必须放在当前目录；IRC 任务本身写到 `<name>_irc.chk`。注意 `geom=chk` 与 `guess=read` 都依赖这个检查点文件 —— 请在 TS 任务所在 目录里运行 IRC，或者先把 `.chk` 拷过来。

### 5.15 `sp`

生成单点任务，使用 `.ini` 中的单点方法与基组：

```bash
atm sp sp_job.gjf
```

若 `SCRF for single point = True`，路由段为 `scrf=(SMD,solvent=dichloromethane)`，否则为 `nosymm`。检查点为 `%chk=sp.chk`。坐标与 `opt` 一样现场输入。

### 5.16 `out2opt`

从输出文件中提取一帧，转换成 opt 输入文件。`argv1` 是输出文件名，`argv2` 是帧号；省略
`argv2` 时取最后一帧（−1）；若连 `argv1` 也省略，则转换目录下**所有** `*.out`：

```bash
atm out2opt test-opt.out
atm out2opt opt-job.out 12
atm out2opt                      # 所有 *.out -> *.gjf（末帧）
```

`HF.out` → `HF.gjf`。

### 5.17 `out2freeze`

从输出文件中提取一帧，转换成 freeze 输入文件。`argv1` 是输出文件名，`argv2` 是帧号。
**注意：`argv2` 必须给出。** 与 `freeze` 选项一样，之后需要自己指定冻结的原子。

```bash
atm out2freeze test-job.out 12
```

文件名为 `freeze_test-job.gjf`。

### 5.18 `out2ts`

从输出文件中提取一帧，转换成 TS 输入文件。`argv1` 是输出文件名，`argv2` 是帧号。
**注意：`argv2` 必须给出。**

```bash
atm out2ts test-job.out 18
```

`scan_HF.out` → `ts_HF.gjf`（开头的 `freeze_` / `scan_` 会被替换成 `ts_`），其余情况为
`test-job.gjf`。

### 5.19 `out2scan`

从输出文件中提取一帧，转换成 scan 输入文件。`argv1` 是输出文件名，`argv2` 是帧号。
**注意：`argv2` 必须给出。** 与 `scan` 选项一样，之后需要自己指定扫描的原子。

```bash
atm out2scan test-job.out 10
```

文件名为 `scan_test-job.gjf`。

### 5.20 `out2irc`

把 TS（或任意）输出文件转换成 IRC 输入文件；效果与 `atm irc <name>` 相同，只是名字来自输出文件：

```bash
atm out2irc TS.out
```

写出 `irc_TS.gjf`，其中 `%oldchk=TS.chk`。

### 5.21 `out2sp`

从输出文件中提取一帧，转换成单点输入文件：

```bash
atm out2sp sp_9.out 9
```

写出 `sp_9.gjf`，使用 `.ini` 中的单点方法/基组与 `scrf` 设置。

### 5.22 `out2rp` / `out2pr`

沿**第一个简正模式**（对过渡态即虚频模式）做正负微扰，生成两个 opt 任务：

```bash
atm out2rp TS.out          # 默认位移 0.2
atm out2rp TS.out 0.1
atm out2pr TS.out 0.3      # 别名
```

结果是 `TS_+0.2.gjf` 与 `TS_-0.2.gjf`（自定义位移时为 `_+0.1` / `_-0.1` 等）。这是从 TS快速构造反应物/产物初猜的捷径，也可以用来确认虚频模式连接的是预期的两个极小点。位移量的单位沿用 Gaussian 简正模式特征矢量的单位，一般取 0.1–0.3 比较合适。

### 5.23 `ircsplit`

把 IRC 输出拆成逐点单点任务，每个 IRC 点一个 `.gjf`：

```bash
atm ircsplit IRC.out
```

文件名为 `IRC_SP0001.gjf` … `IRC_SP0152.gjf`，编号以过渡态点为 `SP0001` 向两侧展开。这是在 IRC 上做高精度单点能量曲线的常用做法。如果 IRC 输出中有从检查点读入的点
（出现 `Energy From Chk =`），则 TS 点在文件里没有几何，atm 会给出提示并为该点写出一个几乎空的任务，需要你自行补全。

### 5.24 `irc2xyz`

同样的拆分，但输出 XYZ 文件：

```bash
atm irc2xyz IRC.out
```

写出 `IRC_SP0001.xyz` … `IRC_SP0152.xyz`（从check文件读取计算irc的 任务，在过渡态的这一点，如`IRC_SP00060.xyz`为空，需要手动补上过渡态的坐标）。

### 5.25 `xyz2opt`

把标准 XYZ 文件转换成 opt 输入文件，文件名（去掉 `.xyz`）直接沿用：

```bash
atm xyz2opt molecule.xyz
atm xyz2opt              # 所有 *.xyz -> *.gjf
```

`molecule.xyz` → `molecule.gjf`。

### 5.26 `xyz2freeze` / 5.27 `xyz2ts` / 5.28 `xyz2scan` / 5.29 `xyz2sp`

同样的转换，套用对应的任务模板：

| 命令                      | 结果              |
|:----------------------- |:--------------- |
| `atm xyz2freeze a1.xyz` | `freeze_a1.gjf` |
| `atm xyz2ts a1.xyz`     | `ts_a1.gjf`     |
| `atm xyz2scan a1.xyz`   | `scan_a1.gjf`   |
| `atm xyz2sp a1.xyz`     | `a1.gjf`（单点）    |

`xyz2sp` 不带 `argv1` 时转换目录下所有 `*.xyz`。

### 5.30 `ptab`

在终端里预览元素电子排布：

```bash
atm ptab Co
```

```
 ──────  electron configuration
│ 27   │ 1s2.2s2.2p6.3s2.3p6.4s2.3d7
│   Co │ 
──────  detailed electron configuration
         1s2 ⥮
         2s2 ⥮
         2p6 ⥮ ⥮ ⥮
         3s2 ⥮
         ...
```

轨道按类型分组，用带下划线的方框表示：`⥮` 双占据、`↿` 单占据、空白方框为空位。概览行里s/p/d/f 区用不同颜色区分。支持 H–Og（Z = 1–118）。

字符会按终端编码自动选择：UTF-8 控制台下是 `⥮` 与 `│ ─`，GBK/cp936 的 Windows 控制台下是 `↑↓` 加同样的边框，纯 ASCII 控制台下退化为 `^v` 与 `| -`，因此 `ptab` 不会再抛
`UnicodeEncodeError`。

### 5.31 `ee`

计算对映体过量。`argv1` 是两个对映体之间的 ΔG，单位 **kcal mol⁻¹**，`argv2` 是温度
（K，默认 298.15）：

```bash
atm ee 1.2
atm ee 1.2 298.15
```

```
the enantiomeric ratio  is 7.6: 1
the enantiomeric excess is 76.7%
```

内部使用的气体常数为 1.987 cal mol⁻¹ K⁻¹；负温度会被拒绝。

### 5.32 `ecd`

把所有输出文件的 TD-DFT 结果导出到 Excel（`ECD_summary.xlsx`，每个文件一个工作表），用于 ECD 谱：

```bash
atm ecd
```

对每个激发态收集：态编号、CI 系数及其组态、ΔE (eV)、λ (nm)、振子强度 *f*，以及旋转强度 `R(velocity)` 与 `R(length)`。要求输出中有 `Excited State` 段、`R(velocity)` / `R(length)` 两张表，以及 `9/41=` 路由回显（激发态数目）。该功能仍属 beta，第一次使用时请与原始输出 逐项核对。

### 5.33 `help` 与 `usage`

```bash
atm help     # 每个选项的详细说明
atm usage    # 选项/参数/示例表
```

不带参数的 `atm` 与 `atm help` 效果相同。 `atm usage` 打印精简的选项/参数/示例表。

## 6. 推荐流程

**从一次优化走到能量曲线：**

```bash
atm out2ts opt.out 12        # 第 12 帧 -> ts_opt.gjf（必要时指定 TS 原子）
atm ts ts_try                # 或从零构建 TS 任务
atm out2irc ts_opt           # ts_opt.chk -> irc_ts_opt.gjf
atm ircsplit irc_ts_opt      # 每个 IRC 点一个单点任务
atm es                       # 所有单点能量汇总到一张表
atm ee 1.2                   # 若两侧分支是一对对映体
```

**扫键 + 复用扫描结果：**

```bash
atm scan scan_CC             # 输入坐标，再把 "B ATOM1 ATOM2 S 50 0.04" 改好
atm step_xyz scan_CC.out 20  # 查看第 20 帧
atm out2ts scan_CC.out 20    # 第 20 帧 -> ts_scan_CC.gjf
```

**构象/反应能量汇总：**

```bash
atm each_xyz      # 每个任务的几何单独成文件
atm estable       # 每个任务的 ZPE、tcH、tcG、E、虚频
```

## 7. 测试文件

`test_files/` 里提供了 6 个真实的 Gaussian 16 输出，可以随意尝试：

| 文件         | 任务                                                                    | 适合演示                                                                       |
|:---------- |:--------------------------------------------------------------------- |:-------------------------------------------------------------------------- |
| `HF.out`   | `pbe1pbe/def2svp em=gd3bj opt freq`，2 原子                              | 最小的完整 opt+freq；`ge`、`es`、`each_xyz`、`step_xyz`、`out2opt`、`out2sp`、`out2rp` |
| `HCl.out`  | 同上，2 原子                                                               | 同上，频率略有不同                                                                  |
| `HBr.out`  | 同上，2 原子                                                               | 同上，含重元素（ECP）                                                               |
| `OTf-.out` | `PBE1PBE/def2tzvp freq opt nosymm`，电荷 −1，8 原子                         | 无 `Standard orientation` 的情形、阴离子                                           |
| `TS.out`   | `opt=(calcfc,ts,noeigentest,notrust,maxstep=4) freq 6-31g(d,p)`，27 原子 | 带一个虚频（429.8i cm⁻¹）的 TS：`out2ts`、`out2rp`、`ts`                              |
| `IRC.out`  | `m062x/6-31g** irc=(LQA,calcfc,maxpoint=80,stepsize=10)`，27 原子，152 点  | `ircsplit`、`irc2xyz`、`step_xyz`，以及大文件下的 `es`                               |

具体的试用命令见 [`test_files/README.md`](../test_files/README.md)。

## 8. 已知局限

以下都是为了让 atm 保持轻量、可预期而做的有意取舍，不是缺陷。

| 局限                                                   | 为什么这样 / 该怎么办                                                                                              |
|:---------------------------------------------------- |:--------------------------------------------------------------------------------------------------------- |
| 生成的输入文件里电荷与自旋多重度固定为 `0 1`                            | atm 定位是日常中性单重态体系的轻量工具。离子或自由基请在提交前手动改这一行，例如 `OTf-.out` 这类阴离子写 `-1 1`。从 `atm_setting.ini` 读取这一对数值是很自然的后续扩展。 |
| `e2n` / `n2e` **就地**改写几何文件，且元素列会被重新补齐空格，来回转换不是逐字节一致的 | 这个转换本来是一次性步骤（例如跑 MECP 前），需要保留原文件请先备份，也不要对同一个文件反复来回转换。                                                     |
| `es` 表里的 `ΔH`、`ΔG` 两列固定为空                            | 这两列留给后续自行处理；原始能量已经在相邻列里。                                                                                  |
| `step_xyz` 只导出带 `SCF Done` 能量的帧                      | 这符合 Gaussian 输出的结构：没有 SCF 能量的帧不属于优化记录，atm 不会替它编造数值。                                                       |
| 早期版本里的 `mn`（优化曲线预览）与 `gv` / `gvqt`（结构查看器）命令已不存在      | 它们依赖的绘图/查看模块从未发布，所以连同表格里的条目一起删掉了，而不是留着崩溃的入口。                                                              |

## 9. 问题反馈

如果发现任何 bug，请把报错信息、Gaussian 版本、Python 版本与完整命令行发给我。感谢使用atm Python 程序！

**Weichi Chen** — amon_belmont@163.com
