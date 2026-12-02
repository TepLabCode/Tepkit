# Work with thirdorder

```{admonition} thirdorder 2.0
:class: note

thirdorder 2.0 is a Python package for computing third-order force constants from forces on displaced supercells. It includes three command-line tools: `thirdorder-vasp`, `thirdorder-espresso`, and `thirdorder-castep`. Each provides `sow` to generate displaced supercells and `reap` to compute force constants from the resulting forces.

The instructions below cover thirdorder 1.x. For version 2.0, see the [official release announcement](https://www.shengbte.org/announcements/thirdorder-py-v2-0-0-released) and the [Bitbucket repository](https://bitbucket.org/sousaw/thirdorder).
```

`thirdorder` was originally developed based on Python2.  
Some of its contents have become less compatible with Python3.  
**Tepkit** provides some ways to make thirdorder more suitable for the current environment.

## Installation

The original installation script (`setup.py`) of thirdorder needs the `distutils` package to work.
However, `distutils` has been deprecated since Python 3.10 and been removed since Python 3.12. [^1]

**Tepkit** provides a new `setup.py` file which uses the more modern `setuptools` package to compile and install the `thirdorder` package.  
**You can find the scripts at `Tepkit/tools/thirdorder_tools/*`.**

In addition, our script can automatically obtain the pathes of the `spglib` libraries installed by python. You no longer need to find and fill the pathes in the script by yourself anymore.

How to use the scripts:

1. Download a thirdorder 1.x release from the [release page](https://bitbucket.org/sousaw/thirdorder/downloads/?tab=tags) and extract it, or clone the repository and check out the corresponding 1.x tag.
2. Replace the original `setup.py` and `cthirdorder_core.pxd` file with the ones by Tepkit.
3. Install the required packages of thirdorder by the command `pip install -r requirements.txt`.
4. Install thirdorder by the command `python setup.py install`.
5. The `thirdorder` package will be installed as `thirdorder_core` in the python site-packages directory.
6. Try the following code to test if the installation is successful.

**For Windows:**

```
import spglib
import os
spglib_dll_dir = os.path.dirname(spglib.__file__)
spglib_dll_handle = os.add_dll_directory(spglib_dll_dir)
import thirdorder_core
```
**For Linux:**

```
import spglib
import os
import ctypes
libsymspg_so_path = os.path.join(os.path.dirname(spglib.__file__), "lib", "libsymspg.so.2")
ctypes.cdll.LoadLibrary(libsymspg_so_path)
import thirdorder_core
```

On Linux, you can also add the directory containing the shared library [^2]
to the loader search path before starting Python.

```bash
export LD_LIBRARY_PATH=/path/to/spglib/lib:$LD_LIBRARY_PATH
```

On Windows, use the Python snippet above before importing `thirdorder_core`
in each new process. Keep the handle returned by `os.add_dll_directory` open
while the DLL is needed.


## Run

### Step 1 - Generate Poscars

Original command:

```bash
python thirdorder_vasp.py sow 3 3 1 -3
```

Tepkit command:

```bash
tepkit thirdorder vasp_sow -a 3 3 1 -3
```

### Step 2 - Set Job Folders

Original command:

```bash
workdir="./jobs"
cp INCAR KPOINTS POTCAR ${workdir}
for i in 3RD.POSCAR.*
do
    d=${workdir}/job-${i##*.}
    mkdir $d
    mv $i $d/POSCAR
    ln -s ../INCAR ../KPOINTS ../POTCAR $d
done
```

Tepkit command:

```bash
tepkit thirdorder set_jobs --to ./jobs
```

### Step 3 - Check Duplicate Jobs

```bash
tepkit thirdorder check_dupl --dir jobs
```

### Step 4 - Run Jobs

Run a static VASP force calculation in each `jobs/job-*` directory using
your usual VASP launcher or batch scheduler. Each job uses its own displaced
`POSCAR` and the common `INCAR`, `KPOINTS`, and `POTCAR` from step 2.
Before collecting the results, check that every displacement has a completed
`vasprun.xml` with forces.

### Step 5 - Get Results

Original command:

```bash
find jobs/job-* -name vasprun.xml | sort | python thirdorder_vasp.py reap 3 3 1 -3
```

Tepkit command:

```bash
tepkit thirdorder vasp_reap -a 3 3 1 -3 --from ./jobs
```

[^1]: [distutils — Building and installing Python modules — Python 3.13.2 documentation](https://docs.python.org/3/library/distutils.html)

[^2]: For Windows, it's `symspg.dll`. For Linux, it's `libsymspg.so.2`.

