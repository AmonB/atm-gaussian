<div align="center">

<img src="../atm_icon.png" width="110" alt="atm">

# atm User Manual

**Atomic Templates Management — a program for Gaussian**

Weichi Chen · amonbelmont@163.com

</div>

---

## Contents

1. [Overview](#1-overview)
2. [Installation](#2-installation)
3. [Command syntax](#3-command-syntax)
4. [The settings file atm_setting.ini](#4-the-settings-file-atm_settingini)
5. [Options](#5-options)
6. [Recommended workflows](#6-recommended-workflows)
7. [Test files](#7-test-files)
8. [Known limitations](#8-known-limitations)
9. [Bug reports and contact](#9-bug-reports-and-contact)

---

## 1. Overview

Atomic Templates Management (**atm**) is a Python program for Gaussian software, written for Python 3.X (3.6 or newer). The purpose of developing this program is to free you from the tedious Ctrl+C and Ctrl+V, especially when you want to extract one frame coordinate from an output file to generate a Gaussian job. If you are a quantum chemistry beginner, you should understand the input file structure for different types of jobs — atm writes those files for you, so you can read a correct one. If you are an advanced player, you will really enjoy it.

atm stays deliberately simple:

* it reads **plain text** Gaussian output (`*.out`, and for `ecd` also `*.log`);
* it writes **plain text** Gaussian input (`*.gjf`), XYZ files and Excel summaries;
* all parameters for the generated input files live in one auto-generated `atm_setting.ini` in the current working directory;
* it works the same on Windows, Linux and macOS, locally or over SSH.

## 2. Installation

Only a few Python packages are required: **numpy**, **pandas**, **XlsxWriter** and
**tqdm**. Therefore it is very easy to set up your Python environment. One can install these packages as follows, just copying the package name:

```bash
pip install numpy pandas XlsxWriter tqdm
```

or, from the repository root:

```bash
pip install -r requirements.txt
```

Keep all `.py` files of this project in the same folder — `atm.py` imports its siblings
(`xyz`, `templates`, `out2gjf`, …) by plain module name.

### Making `atm` a command

**Linux / macOS**

```bash
chmod +x atm.py
alias atm='python3 /path/to/atm/atm.py'      # put this line into ~/.bashrc
```

**Windows** — create `atm.bat` next to `atm.py`:

```bat
@echo off
python "%~dp0atm.py" %*
```

and add the folder to `PATH` (or simply `python atm.py ...`).

## 3. Command syntax

To use atm, type the command line in your terminal:

```bash
atm option argv1 argv2
```

* `option` is always lowercase and is the first argument.
* `argv1` and `argv2` are optional; what they mean is described per option in
  [section 5](#5-options). Defaults are used when they are omitted.
* Suffixes are forgiving: `atm ge HF` is the same as `atm ge HF.out`, `atm xyz out` writes `out.xyz`, `atm out2opt mol` reads `mol.out`.
* Running `atm` with no argument, or `atm help`, prints the description table. An
  unrecognised option prints the short usage table and exits with code 1.

It is worth noticing that when you initialize atm, there is an `atm_setting.ini` file under the current directory which includes the parameters for the generation of template files. If the current directory does not contain an `atm_setting.ini` file, the `.ini` file will be generated automatically. You can set different parameters under different directories.

## 4. The settings file `atm_setting.ini`

The file is created on the first run, in the directory atm is called from:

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

| Key                                                             | Meaning                                                                                                          |
|:--------------------------------------------------------------- |:---------------------------------------------------------------------------------------------------------------- |
| `nprocshared`                                                   | value written to `%nprocshared`                                                                                  |
| `required memory`                                               | value written to `%mem` (unit GB is added)                                                                       |
| `functional method` / `basis`                                   | method and basis used by `opt`, `freeze`, `ts`, `scan`, `irc`                                                    |
| `functional method for single point` / `basis for single point` | method and basis used by `sp`-type jobs                                                                          |
| `SCRF for all jobs`                                             | `True` adds `scrf=(model,solvent=...)` to every geometry job; anything other than the literal `False` enables it |
| `SCRF for single point`                                         | `True` uses the SCRF keywords for single-point jobs, otherwise `nosymm` is written                               |
| `Solvent model` / `Solvent`                                     | the two arguments of `scrf=(...)`                                                                                |
| `genecp` block                                                  | pasted verbatim into the job when the basis is `genecp`                                                          |
| `genecp for single point` block                                 | same for single-point jobs when the SP basis is `genecp_sp`                                                      |

Notes worth knowing:

* If the method is `b3lyp` or `pbe1pbe`, `em=gd3bj` (Grimme D3(BJ) dispersion) is appended automatically; other methods are written as `# method/basis` without extra keywords.
* `basis for single point = genecp_sp` is an alias: the SP job is written with
  `genecp` and the "genecp for single point" block.
* Charge and multiplicity are **not** read from the `.ini` — the generated input always
  contains `0 1`. Edit that line for ions and radicals (see [Known limitations](#8-known-limitations)).
* The checkpoint file name is fixed: `%chk=A.chk` for geometry jobs, `%chk=sp.chk` for single points.
* `%chk`/`%oldchk` of an IRC job come from the source file name, see [`irc`](#514-irc) / [`out2irc`](#520-out2irc).

You can edit the file by hand at any time, or use [`atm default`](#51-default) to change the method/basis permanently.

## 5. Options

### 5.1 `default`

Using the default option, you can get the method/basis currently in use. If you want to
change the current method/basis, you can either edit the `atm_setting.ini` file or use the command line:

```bash
atm default m06l def2tzvp
```

Both names are lowercased and written into the `.ini` of the current directory, so the change is **permanent for that directory** — cautious! `atm default` (without arguments) only prints the current combination, does not modify anything.

### 5.2 `es`

Using the `es` option, you can export the energy summary of all output files under the
current directory. The default file is `Energy_Summary.xlsx`, and you can use `argv1` to
change the file name. The command line is as follows:

```bash
atm es
atm es filename
```

`argv1` is the name of the file **to write** (`.xlsx` is appended if missing), never a file
to read.

The sheet is laid out in blocks of two columns per output file:

| Column A                  | Column B     | Column C     |
|:------------------------- |:------------ |:------------ |
| `Name`                    | `HBr.out`    |              |
| `SCF E`                   | −2574.144745 |              |
| `Zero-point correction`   | 0.006117     | −2574.138628 |
| `Thermal correction to E` | 0.008477     | −2574.136268 |
| `Thermal correction to H` | 0.009422     | −2574.135324 |
| `Thermal correction to G` | −0.013106    | −2574.157851 |
| `Freq`                    | 2685.0506    |              |
| `ΔH`                      | *(reserved)* |              |
| `ΔG`                      | *(reserved)* |              |

The second column of each block holds the "Sum of electronic and …" energy that Gaussian prints next to the correction. Cell `A1` contains `627.5095`, the Hartree → kcal mol⁻¹ conversion factor, so that energies can be converted directly in the spreadsheet.

Files are taken in alphabetical order (Python's `sorted()`, so `job10` comes before `job2`).
Up to **eight** output files are written side by side; if the directory holds more, the
remaining ones are written in further blocks of eight stacked below, each block repeating the header rows.

### 5.3 `ge`

The `es` option exports all output files; however, if you want to fetch the energy summary of a specific file, you can use the `ge` option and type this command line:

```bash
atm ge CO.out
```

Then the energy information will print on the screen. No worries if you forget the suffix
`.out`, it still works. If the file does not exist, atm tells you so instead of raising an
exception.

> `ge` needs `argv1`; without a file name it prints the usage line and exits with status 1.

### 5.4 `estable`

Export a compact thermochemistry table of all `*.out` in the current directory to
`energy_table.xlsx` (or to `argv1`), one row per structure:

| Structures | ZPE      | tcH      | tcG       | E           | Imaginary Frequency |
|:---------- |:-------- |:-------- |:--------- |:----------- |:------------------- |
| HF         | 0.009471 | 0.012776 | −0.006931 | −100.258436 |                     |
| TS         | 0.214375 | 0.229131 | 0.172918  | −685.920149 | 429.8341i           |
| IRC        |          |          |           | −686.002544 |                     |

The imaginary frequency is reported as a positive number followed by `i`. This option is not listed in `usage()` but is a convenient shortcut when only a reaction-energy table is needed.

```bash
atm estable
atm estable mysummary
```

### 5.5 `xyz`

Using the `xyz` option, you can export the last-step coordinate of all the output files to one file, `coordinates.xyz` by default:

```bash
atm xyz
atm xyz test.xyz
```

You can use `argv1` to change the exported filename; omitting the suffix `.xyz` also works.
Each frame in the file is a standard XYZ block whose comment line carries the file name and its final `SCF Done` energy:

```
2
HF    SCF Done: E= -100.258436
 F              0.000000    0.000000    0.088000
 H              0.000000    0.000000   -0.792000
```

### 5.6 `each_xyz`

To export the last-step coordinate of each file to the corresponding `.xyz` file:

```bash
atm each_xyz
```

`HF.out` becomes `HF.xyz`, `OTf-.out` becomes `OTf-.xyz`, and so on. Existing files with the same name are overwritten.

### 5.7 `step_xyz`

You can extract a specific frame from one output file to a `.xyz` file:

```bash
atm step_xyz test.out 6
```

The result is `test_step_6.xyz`; the numbering of frames is **1-based** and follows the
`Standard orientation` (or, for jobs without symmetry, the `Input orientation`) blocks in the output. The comment line stores the frame number, file name and the corresponding SCF energy.

If you want to export all the frames of this output file to a single `.xyz` file with many
frames, use:

```bash
atm step_xyz test.out -1
```

which writes `test.xyz` (multi-frame).

### 5.8 `e2n`

The `e2n` option is designed for converting the elements in a geometry file to their atomic numbers. Please notice that there is a format requirement for the geometry file: a space is needed at the beginning of each line before the element. It is recommended to copy the coordinate from GaussView. The default filename is `geom`. If you have used the MECP program developed by sobereva, you have to convert the elements to their atomic numbers before running MECP.

```bash
atm e2n geom
```

A Gaussian input file is also applicable:

```bash
atm e2n test.gjf
```

The file is modified **in place**, so keep a copy if you want to keep the elements.

### 5.9 `n2e`

The reverse conversion of `e2n`: converting atomic numbers to elements. The usage is the same as `e2n`.

```bash
atm n2e test.gjf
```

### 5.10 `opt`

Generate an opt-type job. The opt keywords are written in `templates.py`
(`opt=(maxstep=4,notrust) freq`), and the method/basis are taken from `atm_setting.ini`:

```bash
atm opt opt_job.gjf
```

After entering this command line you are asked to input the coordinate; press Enter once (a blank line) to finish the input:

```
please input the geometry:
C   0.000000   0.000000   0.000000
H   1.089000   0.000000   0.000000
```

The generated file contains `%nprocshared`, `%mem`, `%chk=A.chk`, the route section, the title line `Charge and Spin multiplicity`, the charge/multiplicity line `0 1`, your geometry, and — if the basis is `genecp` — the basis-set/ECP block from the `.ini`.

### 5.11 `freeze`

Generate a freeze-type job:
`opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq geom=modred`.

```bash
atm freeze freeze_job.gjf
```

After `freeze_job.gjf` is generated, you must define which atoms are frozen — the file only contains the placeholder line

```
B ATOM1 ATOM2 F
```

**DO NOT submit the job immediately!**

### 5.12 `ts`

Generate a transition-state job:
`opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq`.

```bash
atm ts ts_job.gjf
```

For the initial guess of TS, normally you would come from [`out2ts`](#518-out2ts) (re-using the geometry of a scan/freeze/optimization step).

### 5.13 `scan`

Generate a scan-type (relaxed surface scan) job:
`opt=(maxstep=4,notrust,modred)`.

```bash
atm scan scan_job.gjf
```

After `scan_job.gjf` is generated, you must define which atoms are scanned: the placeholder line is

```
B ATOM1 ATOM2 S 50 0.04
```

(50 steps of 0.04 Å). **DO NOT submit the job immediately.**

### 5.14 `irc`

Generate an IRC job that reads the geometry and force constants from the checkpoint of the TS job:

```bash
atm irc ts_job
```

writes `irc_ts_job.gjf` containing

```
%nprocshared=28
%mem=60GB
%oldchk=ts_job.chk
%chk=ts_job_irc.chk
# b3lyp/genecp em=gd3bj irc=(LQA,rcfc,maxpoint=60,stepsize=10) geom=chk guess=read
...
```

`%oldchk` points to `<name>.chk`, so the corresponding checkpoint file must be present in the working directory; the IRC job itself writes to `<name>_irc.chk`. Note that `geom=chk` and `guess=read` both rely on that checkpoint — run the IRC in the same directory as the TS job, or copy the `.chk` file first.

### 5.15 `sp`

Generate a single-point job with the single-point method/basis from the `.ini`:

```bash
atm sp sp_job.gjf
```

If `SCRF for single point = True` the route is `scrf=(SMD,solvent=dichloromethane)`, otherwise `nosymm`. The checkpoint is `%chk=sp.chk`. The geometry is typed/pasted, as with `opt`.

### 5.16 `out2opt`

Extract a frame and convert an output file into an opt input file. `argv1` is the output file name and `argv2` is the number of the specified frame. If `argv2` is absent, the last frame (−1) is used; if `argv1` is also absent, **all** `*.out` files in the directory are converted.

```bash
atm out2opt test-opt.out
atm out2opt opt-job.out 12
atm out2opt                      # every *.out -> *.gjf (last frame)
```

`HF.out` becomes `HF.gjf`.

### 5.17 `out2freeze`

Extract a frame and convert an output file into a freeze input file. `argv1` is the output
file name and `argv2` is the frame number. **NOTICE: `argv2` must be given.** Just like the`freeze` option, you then have to define which atoms are frozen.

```bash
atm out2freeze test-job.out 12
```

The file is named `freeze_test-job.gjf`.

### 5.18 `out2ts`

Extract a frame and convert an output file into a TS input file. `argv1` is the output file
name and `argv2` is the frame number. **NOTICE: `argv2` must be given.**

```bash
atm out2ts test-job.out 18
```

`scan_HF.out` becomes `ts_HF.gjf` (a leading `freeze_`/`scan_` is replaced by `ts_`),
otherwise `test-job.gjf`.

### 5.19 `out2scan`

Extract a frame and convert an output file into a scan input file. `argv1` is the output file name and `argv2` is the frame number. **NOTICE: `argv2` must be given.** Just like the `scan` option, you then have to define which atoms are scanned.

```bash
atm out2scan test-job.out 10
```

The file is named `scan_test-job.gjf`.

### 5.20 `out2irc`

Convert a TS (or any) output file into an IRC input file; identical to `atm irc <name>` except that the name comes from the output file:

```bash
atm out2irc TS.out
```

writes `irc_TS.gjf` with `%oldchk=TS.chk`.

### 5.21 `out2sp`

Extract a frame and convert an output file into a single-point input file.

```bash
atm out2sp sp_9.out 9
```

writes `sp_9.gjf` using the single-point method/basis and `scrf` settings from the `.ini`.

### 5.22 `out2rp` / `out2pr`

Displace the last geometry along the **first normal mode** (i.e. the imaginary mode for a
transition state) and generate two opt jobs, one displaced by `+displacement` and one by `−displacement`:

```bash
atm out2rp TS.out          # default displacement 0.2
atm out2rp TS.out 0.1
atm out2pr TS.out 0.3      # alias
```

The result is `TS_+0.2.gjf` and `TS_-0.2.gjf` (or `_+0.1` / `_−0.1` for a custom value). This is the quick way to build reactant and product guesses from a TS, or to check that the imaginary mode connects the expected minima. The displacement is applied in the units of the Gaussian normal-mode eigenvector, so values around 0.1–0.3 are usually sensible.

### 5.23 `ircsplit`

Split an IRC output into single-point jobs, one `.gjf` per IRC point:

```bash
atm ircsplit IRC.out
```

Files are named `IRC_SP0001.gjf` … `IRC_SP0152.gjf`, numbered so that the transition-state point is `SP0001` and the two branches continue outwards. This is the usual way to build a higher-level single-point energy profile along an IRC. If the IRC job is from the checkpoint, the TS point has no geometry in the file, which you have to fill in yourself.

### 5.24 `irc2xyz`

Same split, but producing XYZ files instead of input files:

```bash
atm irc2xyz IRC.out
```

writes `IRC_SP0001.xyz` … `IRC_SP0152.xyz` (plus `IRC_SP0001.xyz` for the TS point, which may be empty in the checkpoint case). Handy for plotting a trajectory in GaussView or for comparing geometries with a script.

### 5.25 `xyz2opt`

Convert a standard XYZ file into an opt input file. The file name (without `.xyz`) is reused:

```bash
atm xyz2opt molecule.xyz
atm xyz2opt              # every *.xyz -> *.gjf
```

`molecule.xyz` → `molecule.gjf`.

### 5.26 `xyz2freeze` / 5.27 `xyz2ts` / 5.28 `xyz2scan` / 5.29 `xyz2sp`

The same conversion with the corresponding job template:

| Command                 | Result                  |
|:----------------------- |:----------------------- |
| `atm xyz2freeze a1.xyz` | `freeze_a1.gjf`         |
| `atm xyz2ts a1.xyz`     | `ts_a1.gjf`             |
| `atm xyz2scan a1.xyz`   | `scan_a1.gjf`           |
| `atm xyz2sp a1.xyz`     | `a1.gjf` (single point) |

`xyz2sp` without `argv1` converts every `*.xyz` in the directory.

### 5.30 `ptab`

Preview the electron configuration of an element in the terminal:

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

Orbitals are grouped by type and drawn as underlined boxes: `⥮` is a doubly occupied
orbital, `↿` a singly occupied one, an underlined blank an empty one. s/p/d/f blocks are
coloured differently in the `electron configuration` overview. Supported elements: H–Og (Z = 1–118).

The glyphs are chosen for the encoding of your terminal: on a UTF-8 console you get `⥮` and `│ ─`, on a GBK/cp936 Windows console `↑↓` and the same frame, and on a plain ASCII console `^v` with `|` and `-`, so `ptab` never dies with a `UnicodeEncodeError`.

### 5.31 `ee`

Calculate the enantiomeric excess. `argv1` is the ΔG between the enantiomers **in
kcal mol⁻¹**, `argv2` is the temperature in kelvin (298.15 as default):

```bash
atm ee 1.2
atm ee 1.2 298.15
```

```
the enantiomeric ratio  is 7.6: 1
the enantiomeric excess is 76.7%
```

The internal gas constant is 1.987 cal mol⁻¹ K⁻¹; a negative temperature is rejected.

### 5.32 `ecd`

Export the TD-DFT results of every output file to Excel (`ECD_summary.xlsx`, one sheet per file), for ECD spectra:

```bash
atm ecd
```

For every excited state it collects the state number, the CI coefficients and their
configurations, ΔE (eV), λ (nm), the oscillator strength *f*, and the rotational strengths
`R(velocity)` and `R(length)`. Requirements: an `Excited State` section, the `R(velocity)` / `R(length)` tables and the `9/41=` route echo (number of states) must be present. This feature is a beta version — check the numbers against the raw output the first time you use it.

### 5.33 `help` and `usage`

```bash
atm help     # description of every option
atm usage    # option/argument/example table
```

`atm` with no argument prints the same description table as `atm help`. `atm usage` prints the compact option/argument/example table.

## 6. Recommended workflows

**A transition state, from an optimization to an energy profile**

```bash
atm out2ts opt.out 12        # frame 12 -> ts_opt.gjf     (define the TS atoms if needed)
atm ts ts_try                # or build the TS job from scratch
atm out2irc ts_opt           # ts_opt.chk -> irc_ts_opt.gjf
atm ircsplit irc_ts_opt      # one single-point job per IRC point
atm es                       # energies of all your single points in one sheet
atm ee 1.2                   # if the two branches are two enantiomers
```

**Scanning a bond, then using the result**

```bash
atm scan scan_CC             # paste geometry, then edit "B ATOM1 ATOM2 S 50 0.04"
atm step_xyz scan_CC.out 20  # look at frame 20
atm out2ts scan_CC.out 20    # frame 20 -> ts_scan_CC.gjf
```

**Conformer / reaction energies**

```bash
atm each_xyz      # geometry of every job next to the output
atm estable       # ZPE, tcH, tcG, E, imaginary frequency of every job
```

## 7. Test files

`test_files/` contains six real Gaussian 16 outputs that are safe to play with:

| File       | Job                                                                            | What it is good for                                                                                   |
|:---------- |:------------------------------------------------------------------------------ |:----------------------------------------------------------------------------------------------------- |
| `HF.out`   | `pbe1pbe/def2svp em=gd3bj opt freq`, 2 atoms                                   | the smallest complete opt+freq job; `ge`, `es`, `each_xyz`, `step_xyz`, `out2opt`, `out2sp`, `out2rp` |
| `HCl.out`  | same, 2 atoms                                                                  | same as above, slightly different frequencies                                                         |
| `HBr.out`  | same, 2 atoms                                                                  | same as above, heavier element (ECP)                                                                  |
| `OTf-.out` | `PBE1PBE/def2tzvp freq opt nosymm`, charge −1, 8 atoms                         | jobs without `Standard orientation`, an anion                                                         |
| `TS.out`   | `opt=(calcfc,ts,noeigentest,notrust,maxstep=4) freq 6-31g(d,p)`, 27 atoms      | a TS with one imaginary frequency (429.8i cm⁻¹): `out2ts`, `out2rp`, `ts`                             |
| `IRC.out`  | `m062x/6-31g** irc=(LQA,calcfc,maxpoint=80,stepsize=10)`, 27 atoms, 152 points | `ircsplit`, `irc2xyz`, `step_xyz`, `es` on a large file                                               |

See [`test_files/README.md`](../test_files/README.md) for the exact commands to try.

## 8. Known limitations

These are deliberate choices that keep atm small and predictable, not defects. 

| Limitation                                                                                                                       | Why it is like that / what to do                                                                                                                                                                                                                          |
|:-------------------------------------------------------------------------------------------------------------------------------- |:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The generated job always contains `0 1` for charge and multiplicity                                                              | atm is meant to stay a lightweight helper for the everyday neutral-singlet case. For ions or radicals, edit that line before submitting — e.g. `-1 1` for the `OTf-.out` test file. Reading the pair from `atm_setting.ini` would be a natural extension. |
| `e2n` / `n2e` rewrite the geometry file **in place**, and the element column is re-padded, so a round trip is not byte-identical | the conversion is meant as a one-shot step (e.g. before running MECP). Keep a copy if you need the original, and do not convert the same file back and forth repeatedly.                                                                                  |
| The `ΔH` and `ΔG` columns of the `es` sheet are written empty                                                                    | they are reserved for your own post-processing; the raw energies are already in the neighbouring columns.                                                                                                                                                 |
| `step_xyz` exports only frames that carry an `SCF Done` energy                                                                   | this follows the structure of a Gaussian output: a frame without an SCF energy is not part of the optimization record, and atm does not invent numbers for it.                                                                                            |
| The `mn` (optimization-curve preview) and `gv` / `gvqt` (structure viewer) commands of older drafts no longer exist              | the plotting/viewer modules they relied on never shipped, so the commands and their table rows were removed instead of being left broken.                                                                                                                 |

## 9. Bug reports and contact

If you find any bugs, please tell me what error is raised, together with the Gaussian
version, the Python version and the full command line. Thank you for using the atm Python program!

**Weichi Chen** — amonbelmont@163.com
