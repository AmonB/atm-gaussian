<div align="center">

<img src="atm_icon.png" width="150" alt="atm — Atomic Templates Management">

# atm — Atomic Templates Management

**A lightweight command-line companion for Gaussian: convert, extract, and inspect — without the Ctrl+C / Ctrl+V.**

[English](README.md) | [简体中文](README_zh.md)

</div>

---

## What is atm?

`atm` is a small, dependency-light Python toolkit for the daily computational chemistry work with **Gaussian**. It reads the plain text of a Gaussian output file (`.out` / `.log`) and turns the information that is buried in it into something you can actually use:

* pull out energies and thermochemistry of **all** jobs in a directory into one spreadsheet;
* dump coordinates of a whole optimization / IRC trajectory into XYZ files;
* rebuild a ready-to-submit `.gjf` from *any* frame of a previous job, in whatever job type you need next (opt, TS, freeze, scan, IRC, single point, …);
* take a quick look at a molecule's electron configuration in the terminal.

If you are new to quantum chemistry, `atm` lets you skip the tedious part of writing input files and still see what a proper input file looks like. If you are an experienced user, `atm` is the two-second shortcut that replaces a chain of copy-paste and manual editing.

Everything is driven by one command and one plain-text settings file — no GUI, no database, no project files. It works the same over SSH, in a Slurm login node, or in a Windows folder.

## Features at a glance

| Group              | Command                                                       | What it does                                                                                                      |
|:------------------ |:------------------------------------------------------------- |:----------------------------------------------------------------------------------------------------------------- |
| **Energy**         | `es`                                                          | Collect SCF energy, ZPE, thermal corrections and lowest frequency of every `*.out` into one `Energy_Summary.xlsx` |
|                    | `ge`                                                          | Print the same summary of **one** output file on screen                                                           |
|                    | `estable`                                                     | Export a compact thermochemistry table (`Structures, ZPE, tcH, tcG, E, Imaginary Frequency`) to Excel             |
| **Coordinates**    | `xyz`                                                         | Append the final geometry of every `*.out` into one `coordinates.xyz`                                             |
|                    | `each_xyz`                                                    | Write the final geometry of every `*.out` into its own `*.xyz`                                                    |
|                    | `step_xyz`                                                    | Extract frame *N* — or the whole trajectory — of one output file to XYZ                                           |
|                    | `irc2xyz`                                                     | Split an IRC output into one XYZ file per point                                                                   |
| **Format → input** | `opt` `freeze` `ts` `scan` `irc` `sp`                         | Generate a job template from a geometry you type or paste                                                         |
|                    | `xyz2opt` `xyz2freeze` `xyz2ts` `xyz2scan` `xyz2sp`           | Convert `*.xyz` into a Gaussian input file                                                                        |
|                    | `out2opt` `out2freeze` `out2ts` `out2scan` `out2irc` `out2sp` | Convert frame *N* of a `*.out` into a Gaussian input file                                                         |
|                    | `out2rp` / `out2pr`                                           | Displace the geometry along the imaginary mode to make reactant / product guesses                                 |
|                    | `ircsplit`                                                    | Split an IRC into single-point jobs (one `.gjf` per IRC point)                                                    |
| **Elements**       | `e2n` / `n2e`                                                 | Convert elements ⇄ atomic numbers in a geometry file (in place)                                                   |
|                    | `ptab`                                                        | Print the electron configuration of an element with orbital diagrams                                              |
| **Utilities**      | `default`                                                     | Show / permanently change the default method and basis used by the templates                                      |
|                    | `ee`                                                          | Enantiomeric ratio and enantiomeric excess from ΔG                                                                |
|                    | `ecd`                                                         | Export TD-DFT (ECD) results of every output file to `ECD_summary.xlsx`                                            |
|                    | `help` / `usage`                                              | Description of every option / compact option-argument table                                                       |

A complete reference lives in the **[user manual](docs/manual.md)**.

## Requirements

* Python **3.6+** (tested on 3.10)
* `numpy`, `pandas`, `XlsxWriter`, `tqdm` — nothing else
* Gaussian 09 or 16 output files (`*.out` / `*.log`)

```bash
git clone https://github.com/<your-account>/atm.git
cd atm
pip install -r requirements.txt
```

## Making the `atm` command available

`atm.py` imports its sibling modules from the same folder, so keep all `.py` files
together. Add that folder to your `PYTHONPATH`/`PATH` (or just work from inside it) and call it with a short alias.

**Linux / macOS**

```bash
chmod +x atm.py
alias atm='python3 /path/to/atm/atm.py'     # add this line to ~/.bashrc
```

**Windows (cmd / PowerShell)** — create `atm.bat` next to `atm.py`:

```bat
@echo off
python "%~dp0atm.py" %*
```

then put the folder on `PATH`, or call `python atm.py ...` directly.

## Quick start

```bash
cd test_files

atm ge HF.out          # energies & thermochemistry of one job
atm xyz                # every *.out  ->  coordinates.xyz
atm each_xyz           # every *.out  ->  its own *.xyz
atm step_xyz TS.out 5  # frame 5 of TS.out -> TS_step_5.xyz
atm out2ts HF.out 4    # frame 4 of HF.out -> a TS input file
atm ptab Co            # electron configuration of cobalt
```

Each run reads (and, on the first run, creates) `atm_setting.ini` in the **current
working directory**, which holds the method, basis set, memory, number of cores and solvation model used when generating `.gjf` files:

```ini
nprocshared = 28
required memory = 60
functional method = b3lyp
basis = genecp
SCRF for all jobs = False
Solvent model = SMD
Solvent = dichloromethane
```

Because the file is per-directory, different projects can keep different defaults. Editing it by hand is always allowed; `atm default m06l def2tzvp` does the same thing permanently.

## How it works

```
*.out / *.log  ──►  keyword parser  ──►  energies / geometries
                                              │
atm_setting.ini ──► job templates ──►  *.gjf  │
                                              ▼
                                    *.xyz, *.xlsx, screen output
```

`atm` never re-parses chemistry: it looks for the standard Gaussian anchors
(`Standard orientation`, `Input orientation`, `SCF Done`, `Frequencies --`,
`Thermal correction`, `Excited State`, `Path Number`, …) and reformats what it finds.
That keeps it transparent, easy to audit, and tolerant of Gaussian version differences.

## Test files

`test_files/` contains a few real Gaussian 16 outputs that are safe to experiment with — small molecules, an anion, a transition state and a full IRC scan. See [`test_files/README.md`](test_files/README.md) for a guided tour of what each file can be used for.

## Known limitations

Deliberate choices that keep atm small — see [`docs/manual.md`](docs/manual.md#8-known-limitations) for the full list.

* Charge and multiplicity in the generated `.gjf` are always `0 1`; edit that line for ions and radicals.
* `e2n` / `n2e` rewrite the geometry file in place and re-pad the element column, so convert once and keep a copy of the original.
* The `ΔH` / `ΔG` columns of the `es` sheet are reserved and written empty.
* `step_xyz` exports only frames that carry an `SCF Done` energy, i.e. frames that are part of the recorded job.

## Contributing

Bug reports and pull requests are welcome. Please include the Gaussian version, the
Python version, the full command line and the traceback. If a file is needed to reproduce the problem, cut it down to the smallest possible example — `test_files/` shows the expected level of detail.
