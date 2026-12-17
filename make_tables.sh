#!/bin/sh
# Regenerate every v2 table from results_v2/raw (stops at the first preflight error).
set -e
H="$(cd "$(dirname "$0")" && pwd)"
cd "$H"
export PYTHONPATH="$H" OMP_NUM_THREADS=1
python3 "$H/completeness_report.py"
python3 "$H/final_tables.py" > /dev/null
python3 "$H/thr_sensitivity.py" > /dev/null
python3 "$H/budget_tables.py" > /dev/null
python3 "$H/report_tables.py" qsearch > "$H/results_v2/tables/tables_qsearch.md"
python3 "$H/report_tables.py" prior > "$H/results_v2/tables/tables_prior.md"
python3 "$H/final_tables.py" confirm > /dev/null
python3 "$H/confirm_check.py" > /dev/null
python3 "$H/figure_data.py"
python3 "$H/extra_stats.py" > /dev/null
python3 "$H/run_level.py"
python3 "$H/sde_diag.py" --tables-only > /dev/null
python3 "$H/supplementary_tables.py"
echo "all tables regenerated in $H/results_v2/tables/"
