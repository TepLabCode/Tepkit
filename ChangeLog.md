# Change Log

## 0.2.5 (Unreleased)

### CLI Changes

- **Update:** The CLI now loads subcommands on demand, reducing startup time.
- **Add:** `--eps` and `--max-iter` to `tepkit shengbte control` to set the convergence tolerance and maximum number of iterations.
- **Add:** `tepkit fourthorder vasp_reap` to generate `FORCE_CONSTANTS_4TH`.
- **Update:** `tepkit thirdorder vasp_sow` and `tepkit thirdorder vasp_reap` are deprecated following the release of [thirdorder 2.0](https://www.shengbte.org/announcements/thirdorder-py-v2-0-0-released).

### Core Changes

- **Update:** The Python function `tepkit.functions.thirdorder.vasp_reap` is now named `vasp_reap_3rd`.
- **Add:** `tepkit.functions.thirdorder.vasp_reap_4th` for fourth-order jobs.

### Bug Fixes

- **Fixed:** an error triggered by newer versions of [Typer](https://github.com/fastapi/typer) when parameter default values are incompatible with their declared types.

### Miscellaneous

- **Add:** The package now includes `tepkit.custom.config.toml`, an editable copy of the default settings.
- **Update:** Tepkit now requires [Typer](https://github.com/fastapi/typer) [0.12.4](https://typer.tiangolo.com/release-notes/#0124-2024-08-17) or later to support `T | None` annotations in CLI parameters on Python 3.11+.

---

## 0.2.4 (2026-12-01)

### CLI Changes

- **Add:** `--unique` (`-u`) and `--grid` (`-g`) to `tepkit vasp get-bz-kpoints`.

### Core Changes

- **Add:** `WP3.plot()` to plot the ShengBTE three-phonon weighted phase space against frequency.
- **Add:** `Control.eps` to read and set the ShengBTE `eps` parameter.
- **Add:** an optional `label` for the main curve in `KappaTensorVsT.plot()`, `CumulativeKappaTensor.plot()`, and `CumulativeKappaVsOmegaTensor.plot()`.
- **Add:** `Figure.close()` to close the underlying Matplotlib figure.

### Bug Fixes

- **Fixed:** layer-group detection with spglib 2.7.0 by using `spglib.get_layergroup()`, which also works with spglib 2.6.0.

### Miscellaneous

- **Update:** The VASP KPOINTS API documentation now describes coordinate modes and how to work with explicit k-points.
- **Remove:** The duplicate `RegularKpoints` class definition.
- **Add:** a weighted phase-space plot to the ShengBTE plotting example.

---

## 0.2.3 (2026-08-29)

### CLI Changes

- None

### Core Changes

- **Add:** The `+` operator for combining two `Eigenval` objects.
- **Add:** The `PiezoelectricTensor` class.
- **Add:** The `Control.maxiter` property for reading and setting the ShengBTE iteration limit.

### Bug Fixes

- **Fixed:** Whole-number weights in explicit KPOINTS files are now written as integers.

### Miscellaneous

- **Remove:** The standalone plotting demo and its imports from `lattice_plotter.py`.

---

## 0.2.2 (2026-04-17)

### CLI Changes

- **Add:** The `--list` (`-l`) option for `tepkit vasp check-dirs` to activate list mode.

### Core Changes

- None

### Bug Fixes

- **Fixed:** Option `--group/-g` not working in `vasp check-dirs` command.
- **Fixed:** Different behavior of `*` on windows and linux caused by `windows_expand_args`.
- **Fixed:** Incorrect auto name when saving CSV file in `tepkit.functions.phonopy.rms.rms()`.  
  (now `tepkit.RMS_of_3rdIFCs.csv` -> `tepkit.RMS_of_2ndIFCs.csv`)
- **Fixed:** Support `lib64` in `Fourthorder_tools/setup.py` file.

### Miscellaneous

- **Add:** the `__main__.py` file to enable `python -m tepkit` entry.
- **Update:** The README logo link and the release number displayed in the documentation.

---

## 0.2.1 (2025-12-29)

### CLI Changes

- **Add:** 2 new commands `tepkit vasp check` and `tepkit vasp check-dirs`
- **Remove:** 2 obsolete commands `tepkit thirdorder check` and `tepkit fourthorder check-dirs`
  (now use `tepkit vasp check-dirs` instead)


- **Add:** 1 new command group `tepkit vasp kpoints`
- **Add:** 1 new command `tepkit vasp kpoints auto`
- **Move:** `tepkit vasp f32|plot-kpoints` ➜ `tepkit vasp kpoints plot`


- **Add:** 1 new command group `tepkit vasp poscar`
- **Add:** 1 new command `tepkit vasp poscar volume`
- **Move:** `tepkit vasp f21|supercell` ➜ `tepkit vasp poscar supercell`


- **Add:** 1 new command group `tepkit vasp others`
- **Move:** `tepkit f01|dp` ➜ `tepkit others f01|dp`

### Core Changes

- **Add:** 1 new class `tepkit.io.vasp.RegularKpoints`
- **Add:** 1 new module `tepkit.io.mlip`
  - **Add:** 1 new class `tepkit.io.mlip.MlipCfg`

### Miscellaneous

- **Add:** `logger.raw` as a shortcut for `logger.opt(raw=True)`
- **Update:** `StructuredTextFile.to_file()` now uses `\n` (LF) as its default newline.
