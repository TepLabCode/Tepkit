#!/usr/bin/env bash
ROOT=$(cd "$(dirname "$0")" && pwd) || exit 1
failed_scripts=()
declare -A failed_examples

fail() {
    failed_examples["${1%/*}"]=1
    failed_scripts+=("$1")
}

cd "$ROOT"/3.1.1.a* && sh -e example_command.sh || fail 3.1.1.a/example_command.sh

cd "$ROOT"/3.1.1.b* && sh -e example_command.sh || fail 3.1.1.b/example_command.sh

cd "$ROOT"/3.1.1.c* && sh -e example_command.sh || fail 3.1.1.c/example_command.sh

cd "$ROOT"/3.1.1.d* && python example_script.py || fail 3.1.1.d/example_script.py

echo "Skip example 3.2.2.a"

cd "$ROOT"/3.2.3.a* && sh -e example_command.sh || fail 3.2.3.a/example_command.sh

cd "$ROOT"/3.3.1.a* && python example_get_data.py || fail 3.3.1.a/example_get_data.py
cd "$ROOT"/3.3.1.a* && python example_plot.py || fail 3.3.1.a/example_plot.py

cd "$ROOT"/3.3.1.b* && sh -e example_command.sh || fail 3.3.1.b/example_command.sh

cd "$ROOT"/3.3.2.a* && sh -e example_command.sh || fail 3.3.2.a/example_command.sh
cd "$ROOT"/3.3.2.a* && python example_script-boltztrap2.py || fail 3.3.2.a/example_script-boltztrap2.py
cd "$ROOT"/3.3.2.a* && python example_script-shengbte.py || fail 3.3.2.a/example_script-shengbte.py

cd "$ROOT"/3.3.3.a* && python example_script.py || fail 3.3.3.a/example_script.py

cd "$ROOT"/3.3.3.b* && python example_script.py || fail 3.3.3.b/example_script.py

failed=${#failed_examples[@]}
echo "Examples: $((10 - failed)) passed, $failed failed, 1 skipped"
if (( failed )); then
    printf '  FAIL %s\n' "${failed_scripts[@]}"
    exit 1
fi
