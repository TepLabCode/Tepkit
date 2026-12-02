# Change Log

## 0.2.5 (Unreleased)

### CLI Changes

- Speed up `tepkit` by skipping subcommand imports.
- Add `--eps` and `--max-iter` to `tepkit shengbte control` to set the convergence tolerance and maximum number of iterations.
- Add `tepkit fourthorder vasp_reap` to generate `FORCE_CONSTANTS_4TH`.
- Deprecate `tepkit thirdorder vasp_sow` and `vasp_reap` following the release of [thirdorder 2.0](https://www.shengbte.org/announcements/thirdorder-py-v2-0-0-released).

### Core Changes

- Rename the Python function `tepkit.functions.thirdorder.vasp_reap` to `vasp_reap_3rd` and expose `vasp_reap_4th` for fourth-order jobs.

### Bug Fixes

- Fix an error triggered by newer versions of [Typer](https://github.com/fastapi/typer) when parameter default values are incompatible with their declared types.

### Miscellaneous

- Ship `tepkit.custom.config.toml` with an editable copy of the default settings.
- Raise the minimum required [Typer](https://github.com/fastapi/typer) version to [0.12.4](https://typer.tiangolo.com/release-notes/#0124-2024-08-17) to support `T | None` annotations in CLI parameters on Python 3.11+.

---

## 0.2.4 (2026-12-01)

### CLI Changes

- Add `--unique` (`-u`) and `--grid` (`-g`) to `tepkit vasp get-bz-kpoints`.

### Core Changes

- Add `WP3.plot()` to plot the ShengBTE three-phonon weighted phase space against frequency.
- Add `Control.eps` to read and set the ShengBTE `eps` parameter.
- Add an optional `label` for the main curve in `KappaTensorVsT.plot()`, `CumulativeKappaTensor.plot()`, and `CumulativeKappaVsOmegaTensor.plot()`.
- Add `Figure.close()` to close the underlying Matplotlib figure.

### Bug Fixes

- Fix layer-group detection with spglib 2.7.0 by using `spglib.get_layergroup()`, which also works with spglib 2.6.0.

### Miscellaneous

- Expand the VASP KPOINTS API documentation and remove the duplicate `RegularKpoints` class definition.
- Add a weighted phase-space plot to the ShengBTE plotting example.

---

## 0.2.3 (2026-08-29)

### CLI Changes

- None

### Core Changes

- **Update**: Enable EIGENVAL+EIGENVAL.
- **Add**: Class PiezoelectricTensor.
- **Update**: Add `Control.maxiter` property.

### Bug Fixes

- **Fixed:** Decimal KPOINTS weights.

### Miscellaneous

- Clean some test code.

---

## 0.2.2 (2026-04-17)

### CLI Changes

- **Update:** Add 1 new option `--list/-l` into `vasp check-dirs` command to activate list mode.

### Core Changes

- None

### Bug Fixes

- **Fixed:** Option `--group/-g` not working in `vasp check-dirs` command.
- **Fixed:** Different behavior of `*` on windows and linux caused by `windows_expand_args`.
- **Fixed:** Incorrect auto name when saving CSV file in `tepkit.functions.phonopy.rms.rms()`.  
  (now `tepkit.RMS_of_3rdIFCs.csv` -> `tepkit.RMS_of_2ndIFCs.csv`)
- **Fixed:** Support `lib64` in `Fourthorder_tools/setup.py` file.
- 
### Miscellaneous

- Add the `__main__.py` file to enable `python -m tepkit` entry.
- Update document.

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

- Add `logger.raw` as a shortcut for `logger.opt(raw=True)`
- Set the default newline of `StructuredTextFile.to_file()` to `\n` (LF)
