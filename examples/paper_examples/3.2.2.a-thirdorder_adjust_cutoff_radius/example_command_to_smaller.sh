#!/usr/bin/env sh
set -e

# Set THIRDORDER_DIR to use an existing thirdorder installation.
thirdorder_dir="${THIRDORDER_DIR:-.}"
for script in thirdorder_vasp.py thirdorder_common.py; do
    if [ ! -s "${thirdorder_dir}/${script}" ]; then
        echo "Missing ${script}. Set THIRDORDER_DIR to the directory containing both thirdorder scripts, or copy them here." >&2
        exit 1
    fi
done

supercell="3 3 1"
old_cutoff="-3"
new_cutoff="-2"
old_work_dir="cutoff-3-complated"
new_work_dir="cutoff-2-new"

# python thirdorder_vasp.py sow ${supercell} ${new_cutoff}
# tepkit thirdorder set --dir ${new_work_dir}
tepkit thirdorder adjust_cutoff --old ${old_work_dir} --new ${new_work_dir}

find ${old_work_dir}/job* -name vasprun.xml | sort -n | python "${thirdorder_dir}/thirdorder_vasp.py" reap ${supercell} ${old_cutoff}
mv "FORCE_CONSTANTS_3RD" "./FORCE_CONSTANTS_3RD (${supercell} ${old_cutoff})"

find ${new_work_dir}/job* -name vasprun.xml | sort -n | python "${thirdorder_dir}/thirdorder_vasp.py" reap ${supercell} ${new_cutoff}
mv "FORCE_CONSTANTS_3RD" "./FORCE_CONSTANTS_3RD (${supercell} ${new_cutoff})"
