# Generate a ShengBTE CONTROL file from POSCAR

This example demonstrates how to generate a ShengBTE `CONTROL` file from a
`POSCAR` file using `tepkit shengbte control`.

---

To use this command you need to install the optional `f90nml` dependency:

```sh
python -m pip install tepkit f90nml
```

OR install the full tepkit package with all optional dependencies:

```sh
python -m pip install tepkit[all]
```
---

**The simplest usage** is to run the command `tepkit shengbte control` in a directory
containing a file named `POSCAR`.

For example, from this example directory:

```sh
cd input_2d
tepkit shengbte control
cd ..
```

This reads `POSCAR` and writes `CONTROL` in the current directory (`input_2d`),
using the default settings.

**To specify** the file paths and calculation settings explicitly, you can use the options:

```sh
tepkit shengbte control --poscar input_2d/POSCAR --temperature 300 --ngrid 65 65 1 --sc 4 4 1 --path CONTROL-advanced
```

Here:

- `--temperature 300`: calculate at 300 K.
- `--ngrid 65 65 1`: use a 65 × 65 × 1 *q*-point grid.
- `--sc 4 4 1`: specify the supercell used for `FORCE_CONSTANTS_2ND`.
- `--path CONTROL-advanced`: write the output to `./CONTROL-advanced`.

To generate a temperature range instead, replace `--temperature 300` with `--temperatures 100 1000 100`.  
This sets `T_min = 100`, `T_max = 1000` (inclusive), and `T_step = 100`, in kelvin.

If both temperature options are supplied, single temperature `--temperature` takes priority.

---

Run `bash example_command.sh` in this `shengbte_poscar_to_control` directory to
generate the example files.  
See the script comments for additional parameter combinations.
