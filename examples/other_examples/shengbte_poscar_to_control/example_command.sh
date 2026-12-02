mkdir -p output_2d output_3d

# 2D, minimal: specify input/output; T = 300 K, ngrid = scell = (1, 1, 1).
tepkit shengbte control --poscar input_2d/POSCAR --path output_2d/CONTROL-default

# 2D, advanced: set a single temperature, q-point grid, supercell, and output path.
# Keep the out-of-plane grid and supercell equal to 1 for this monolayer.
# --eps sets the convergence tolerance; --max-iter sets the iteration limit.
# Omit these two options to use ShengBTE's defaults.
tepkit shengbte control --poscar input_2d/POSCAR --temperature 300 --ngrid 65 65 1 --supercell 4 4 1 --eps 1e-5 --max-iter 1000 --path output_2d/CONTROL-advanced

# 3D, minimal: use the same defaults with the bulk InAs structure.
tepkit shengbte control --poscar input_3d/POSCAR --path output_3d/CONTROL-default

# 3D, advanced: 100 to 1000 K (inclusive), step 100 K, with a 3D grid/supercell.
# Short aliases: -p = --poscar, --ts = --temperatures, -n = --ngrid, --sc = --supercell.
# Use a tighter convergence tolerance and an iteration limit of 500.
tepkit shengbte control -p input_3d/POSCAR --ts 100 1000 100 -n 12 12 12 --sc 5 5 5 --eps 1e-6 --max-iter 500 --path output_3d/CONTROL-advanced
