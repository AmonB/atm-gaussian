# test_files — a guided tour

Six real Gaussian 16 output files, kept small on purpose. They are here so that anybody can try atm (and check that their installation works) without needing a Gaussian licence first.

> **Work in a copy.** Most atm commands read `*.out` from the current directory and write new files next to them. To keep this folder clean:
> 
> ```bash
> cp -r test_files /tmp/atm_play && cd /tmp/atm_play     # Linux / macOS
> xcopy test_files %TEMP%\atm_play /s /i                  # Windows
> ```
> 
> The first atm command in a directory also creates `atm_setting.ini` (method, basis, %mem, %nprocshared, solvation model).

## What is in the box

| File       | Route section (as written in the output)                          | Atoms | Charge | Notes                                                                                    |
|:---------- |:----------------------------------------------------------------- | -----:| ------:|:---------------------------------------------------------------------------------------- |
| `HF.out`   | `# pbe1pbe/def2svp em=gd3bj opt=(maxstep=4,notrust) freq`         | 2     | 0      | complete opt+freq, 5 geometries, 4 SCF steps                                             |
| `HCl.out`  | same as `HF.out`                                                  | 2     | 0      | same job for HCl                                                                         |
| `HBr.out`  | same as `HF.out`                                                  | 2     | 0      | same job for HBr (ECP on Br)                                                             |
| `OTf-.out` | `# PBE1PBE/def2tzvp empiricaldispersion=gd3bj freq opt nosymm`    | 8     | −1     | **no** `Standard orientation` blocks (nosymm), an anion: good for stress-testing parsers |
| `TS.out`   | `# opt=(calcfc,ts,noeigentest,notrust,maxstep=4) freq 6-31g(d,p)` | 27    | 0      | converged TS, one imaginary frequency at **429.8i cm⁻¹**                                 |
| `IRC.out`  | `# m062x/6-31g** irc=(LQA,calcfc,maxpoint=80,stepsize=10)`        | 27    | 0      | 152 IRC points (81 forward, 71 reverse), the parent job of `TS.out`                      |

Reference numbers (they are what `atm es` reports):

|            | SCF energy / Hartree | ZPE      | lowest frequency / cm⁻¹ |
|:---------- | --------------------:| --------:| -----------------------:|
| `HF.out`   | −100.258436          | 0.009471 | 4157.4693               |
| `HCl.out`  | −460.502327          | 0.006882 | 3020.8325               |
| `HBr.out`  | −2574.144745         | 0.006117 | 2685.0506               |
| `OTf-.out` | −961.165873          | 0.028105 | 64.4746                 |
| `TS.out`   | −685.920149          | 0.214375 | −429.8341 (imaginary)   |
| `IRC.out`  | −686.002544          | —        | —                       |

## Ten things to try

```bash
# 1. Energies and thermochemistry of one job, printed on screen
atm ge HF.out

# 2. Thermochemistry of everything, as an Excel table
atm es                 # -> Energy_Summary.xlsx
atm estable            # -> energy_table.xlsx (compact: ZPE, tcH, tcG, E, imaginary freq)

# 3. Coordinates: all final geometries in one XYZ
atm xyz                # -> coordinates.xyz

# 4. ... or one XYZ per output file
atm each_xyz           # -> HF.xyz, TS.xyz, OTf-.xyz, ...

# 5. Any frame of an optimization, 1-based
atm step_xyz HF.out 3  # -> HF_step_3.xyz
atm step_xyz HF.out -1 # -> HF.xyz (whole trajectory)

# 6. Turn a frame into the next job
atm out2opt TS.out 2       # -> TS.gjf        (opt template, frame 2)
atm out2ts HF.out 4        # -> HF.gjf        (ts template,  frame 4)
atm out2scan TS.out 5      # -> scan_TS.gjf
atm out2sp OTf-.out 8      # -> OTf-.gjf      (single point, anion!)

# 7. Reactant / product guesses from the imaginary mode of the TS
atm out2rp TS.out          # -> TS_+0.2.gjf, TS_-0.2.gjf

# 8. IRC: split into single-point jobs or XYZ files
atm irc2xyz IRC.out        # -> IRC_SP0001.xyz ... IRC_SP0152.xyz
atm ircsplit IRC.out       # -> IRC_SP0001.gjf ... IRC_SP0152.gjf  (152 input files)

# 9. XYZ -> Gaussian input
atm xyz2opt HF.xyz         # -> HF.gjf
atm xyz2sp HF.xyz          # -> HF.gjf (single point)

# 10. Element utilities
atm ptab Co                # electron configuration of cobalt
atm ee 1.2                 # 76.7 % ee from ΔG = 1.2 kcal/mol
```

## What each file teaches

**`HF.out`, `HCl.out`, `HBr.out` — the smallest complete jobs.**
A short optimization followed by a frequency calculation. Because the files are tiny, they are the best place to read what atm parses: search for `Input orientation:` and
`Standard orientation:` (the geometry blocks), `SCF Done:` (one line per electronic step), `Frequencies --` and `Thermal correction to Gibbs Free Energy`. The frequency job repeats the geometry, so `each_xyz` still picks the last one.

**`OTf-.out` — an anion without symmetry.** Two traps live here: the geometry appears only in `Input orientation:` blocks (because of `nosymm`), and the charge is −1, which the generated `.gjf` templates write as `0 1`. If you convert this file with `out2sp`, remember to edit the charge line before submitting. The first frequency of the OTf⁻ freqs block is 64.5 cm⁻¹, a torsion — it is a minimum, not a saddle.

**`TS.out` — a real transition state.** One imaginary frequency at −429.8 cm⁻¹.
`atm out2rp TS.out` displaces the geometry along exactly that mode, which is the cheapest way to obtain plausible reactant/product structures. `atm ge TS.out` shows it in the energy table as `429.8341i`.

**`IRC.out` — 152 points of a reaction path.** Large enough (2 MB) to show that atm streams the file rather than loading it into memory repeatedly. `ircsplit` numbers the points so that `SP0001` is the TS and the two branches fan out from it: 81 points on path 1, 71 on path 2.

## Troubleshooting

* **Nothing happens / "No such file"** — atm works on the current directory. `cd` into the folder that holds the `*.out` files first.
* **`Energy_Summary.xlsx` is empty** — atm only reads files whose name ends in `.out` (except `ecd`, which also accepts `.log`). Rename `.log` files, or see `ES.py` line 22.
* **The `ptab` diagram looks like `^v` and `| -`** — your console encoding has no Unicode orbital glyphs, so atm degraded to ASCII on purpose. Nothing is broken.
* **The generated job has the wrong charge** — templates always write `0 1`; edit that line (see [Known limitations](../docs/manual.md#8-known-limitations)).
* **`atm ge` complains about a missing argument** — `ge` needs a file name, e.g.
  `atm ge HF.out`.
