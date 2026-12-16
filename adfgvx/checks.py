"""Run the same edition and research checks locally and in GitHub Actions."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import os
import shlex
import subprocess
import sys
import tempfile
import time

from . import source_editions

ROOT = Path(__file__).resolve().parents[1]

# Recompute the published views even for prose changes.
VIEWS = """
python -m adfgvx.source_editions --check
python -m adfgvx.catalog --check
python -m adfgvx.navigation --check
python -m adfgvx.page_editions --check
"""

CORE = """
python -m unittest discover -s tests
python data/reviews/verify_source_image_publication.py
python -m adfgvx.verify
python data/reviews/check_package_inventories.py
python experiments/open_targets/manifest.py --verify
python data/reviews/check_reading_presentation.py
python data/reviews/verify_live_readable_mappings.py
python data/reviews/verify_catalog_source_identity.py
python data/reviews/verify_continuation_source_counts.py --verify
python data/reviews/verify_table_readable_mappings.py
python data/reviews/verify_seifert_readable_table.py
python data/reviews/verify_childs_material_coverage.py --verify
python data/reviews/verify_source_gap_audit.py --verify
python experiments/november_readings/verify.py --repo .
"""

# Each top-level experiments/*/verify.py accepts --verify unless listed here.
PLAIN = {
    "courier_recovery",
    "nov6_danube_completion",
    "open_source_records",
    "p170_new_methods",
    "p198_word_search",
    "radio_domain_model",
}

# Additional witnesses and independent algorithms have their own interfaces.
ADDITIONAL = """
python experiments/p137_governing_clause/verify_completion.py --verify
python experiments/p89_guard_battalion_extension/replay_search.py
python experiments/p89_destination_continuation/replay_search.py
python experiments/p163_infrastructure_clause/domain_words_oracle.py
python experiments/p116_optional_route_fragment/verify_approval.py --verify
python experiments/p116_optional_route_fragment/verify_footer.py --verify
python experiments/open_targets_continuation/verify_p214_completion.py --verify
python experiments/late_november_calendar_and_units/verify_traffic.py --verify
python experiments/late_november_calendar_and_units/verify_division.py --verify
python experiments/nov25_treaty_digits/verify_breslau.py --verify
python experiments/nov25_treaty_digits/verify_kiev.py --verify
python experiments/nov25_treaty_digits/verify_names.py --verify
python experiments/nov25_treaty_digits/verify_kiev_completion.py --verify
python experiments/nov7_9_joint_digits/verify_scan.py --verify
python experiments/nov16_18_reference_completion/verify_courier.py --verify
python experiments/nov13_joint_completion/verify_traffic.py --verify
python experiments/nov13_joint_completion/verify_transport.py --verify
python experiments/nov13_joint_completion/verify_compatibility.py --verify
python experiments/nov13_joint_completion/verify_coverage.py --verify
python experiments/nov11_romanian_ultimatum_report/independent.py --verify
python experiments/boots_request/geometry.py --verify
python experiments/boots_request/breslau_context/verify.py --verify
python experiments/aviation_connection/verify_companion.py --verify
python experiments/corpus_attack/build_source_pairs.py --verify
python experiments/corpus_attack/verify_source_pairs.py
python experiments/corpus_joint/build_readings.py experiments/corpus_joint/p205_inputs.json experiments/corpus_joint/p205_readings.json --verify
python experiments/corpus_joint/verify_p205.py
python experiments/p170_continuation/verify_seifert.py
python experiments/p170_continuation/verify_military.py
python experiments/p170_continuation/verify_military_context.py
python experiments/courier_recovery/build.py --verify
python experiments/armistice_transit_planning/geometry_audit.py --verify
python experiments/november_radio_service/geometry_audit.py --verify
python experiments/bidirectional_deciphering/phase_audit.py --verify
python experiments/post_push_copy_retrieval/retrieve.py --verify
python experiments/nov3_medical_radio_withdrawal/independent_source_audit.py --verify
python experiments/nov3_evening_and_nov4_radio/independent_source_audit.py --verify
python experiments/nov8_radio_keys_and_reports/independent_source_audit.py --verify
python experiments/hungarian_armistice_instructions/verify_parallel.py --verify
python experiments/nov8_radio_keys_and_reports/parallel_witnesses.py --verify
python experiments/early_radio_and_leave_records/verify_osmanie.py --verify
python experiments/p228_demobilization_fragment/verify_reference.py --verify
python experiments/p212_medical_fragment/verify_optional_underpersonal.py --verify
python experiments/p212_medical_fragment/verify_optional_transport_extension.py --verify
python experiments/p198_word_search/column_reuse.py --verify --repo .
python experiments/radio_domain_model/digit_symmetry/verify.py
python experiments/p170_new_methods/followup/verify.py --verify
python experiments/p215_raw_donor_bitset/verify_controls.py
python experiments/p73_new_methods/followup_20261103/verify.py
python experiments/known_key/verify_p170.py experiments/known_key/p170_experiment.json
python experiments/p153_recovery/verify_certificate.py
python experiments/p215_completion/verify_completions.py
python experiments/anchored_search/verify_results.py
python experiments/source_followup/verify_context.py --verify
python experiments/source_followup/audit_p186.py --verify
python experiments/p187b_adjacent_swap/audit.py --verify
python experiments/transport_followup/verify_transport_families.py
python experiments/transport_followup/analyze_linked_fields.py --verify
python experiments/p215_context/audit_interpretation.py --check
python experiments/parallel_decoder/summarize.py --verify
python experiments/source_similarity_extension/check_source.py --verify
python experiments/p198_joint_exact/verify_recorded.py
python experiments/p198_letter_bounds/verify_recorded.py
python experiments/p198_letter_bounds/domain_witnesses.py --verify
python experiments/p198_joint_six/verify_recorded.py
python experiments/p198_six_historical/verify_recorded.py
python experiments/p198_letter_bounds/verify_category_exact.py --verify
python experiments/p198_category_frontier/verify_recorded.py
python experiments/p198_category_frontier/verify_independent.py --verify
python experiments/contextual_key_constraints/verify_independent.py --verify
python experiments/open_targets/verify_light.py
python experiments/open_targets/p170_coordinate_budget.py
"""

# The original 3.13 job also checks SciPy assignments, C and C++ engines.
EXTENDED = """
make -C experiments/joint_search check
make -C experiments/fixed_search check
python experiments/p153_extension/analyze.py --verify
python experiments/p153_key_structure/analyze.py --verify
cc -O3 -std=c11 -Wall -Wextra -Werror -o /tmp/p153-enumerate experiments/p153_crib/enumerate.c
python experiments/p153_crib/verify_and_control.py --engine /tmp/p153-enumerate
python experiments/p153_crib/independent/enumerate_independent.py --input experiments/p153_crib/historical_input.txt --output /tmp/p153-independent.json
python experiments/p153_corpus/run_screen.py --verify
python experiments/p153_even_widths/check_exclusions.py --output /tmp/p153-even-exclusions.json
python experiments/p215_completion/check_editorial_alignment.py
python experiments/p215_completion/p215_editorial_alignment_independent.py --prior-readings data/prior_readings.json --expected experiments/p215_completion/editorial_alignment.json
cc -O3 -std=c11 -Wall -Wextra -Werror experiments/p153_odd_widths/enumerate_components.c -o /tmp/p153-components
python experiments/p153_odd_widths/run_and_verify.py --engine /tmp/p153-components --output /tmp/p153-components-results
"""


def documentation_only(paths):
    """Only standalone guides and generated reading views can use this route."""
    return bool(paths) and all(
        p in {"README.md", "AGENTS.md", "AUTHORS.md", "CONTRIBUTING.md",
              "data/README.md", "experiments/README.md", "sources/README.md"}
        or (p.startswith(("pages/", "topics/", "docs/")) and p.endswith(".md")
            and p not in {"docs/whole-material-coverage.md", "docs/source-gap-audit.md"})
        for p in paths
    )


def prose_change(base):
    # A shallow checkout might lack the before-commit of a multi-commit push.
    if len(base) != 40 or any(c not in "0123456789abcdef" for c in base):
        return False
    result = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--no-renames", base, "HEAD", "--"],
        cwd=ROOT, capture_output=True,
    )
    return result.returncode == 0 and documentation_only(
        os.fsdecode(result.stdout).rstrip("\0").split("\0")
    )


def commands(suite, extended):
    yield from VIEWS.strip().splitlines()
    if suite == "views":
        return
    yield from CORE.strip().splitlines()
    if suite == "core":
        return
    args = {name: "" for name in PLAIN}
    args["p73_new_methods"] = "" if extended else " --skip-assignment"
    scripts = sorted((ROOT / "experiments").glob("*/verify.py"))
    found = {script.parent.name for script in scripts}
    missing = set(args) - found
    if missing:
        raise ValueError(f"Missing custom verifiers: {sorted(missing)}")
    for script in scripts:
        name = script.parent.name
        if name != "november_readings":  # Included in CORE with input hash checks.
            yield f"python experiments/{name}/verify.py" + args.get(name, " --verify")
    yield from ADDITIONAL.strip().splitlines()
    if extended:
        yield from EXTENDED.strip().splitlines()


def families(plan):
    """Keep steps in one package serial, including native builds and their consumers."""
    groups = defaultdict(list)
    for command in plan:
        args = shlex.split(command)
        package = next((arg.split("/")[1] for arg in args if arg.startswith("experiments/")), None)
        groups[package or command].append(command)
    return groups


def run_group(group, tempdir):
    start = time.monotonic()
    for command in group:
        args = shlex.split(command)
        args = [str(tempdir / arg[5:]) if arg.startswith("/tmp/") else arg for arg in args]
        if args[0] == "python":
            args[0] = sys.executable
        result = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode:
            return command, result.stdout.decode(errors="replace"), time.monotonic() - start
    return None, None, time.monotonic() - start


def run(plan, workers):
    groups = families(plan)
    failures, times = [], []
    with tempfile.TemporaryDirectory(prefix="adfgvx-") as temp, ThreadPoolExecutor(workers) as pool:
        jobs = {pool.submit(run_group, group, Path(temp)): name for name, group in groups.items()}
        for i, future in enumerate(as_completed(jobs), 1):
            if i % 50 == 0:
                print(f"Finished {i}/{len(jobs)} groups.", flush=True)
            command, log, seconds = future.result()
            times.append((seconds, jobs[future]))
            if command:
                failures.append(command)
                print(f"FAILED   {command}\n{log}", file=sys.stderr, flush=True)
    for seconds, name in sorted(times, reverse=True)[:5]:
        print(f"{seconds:6.1f}s   {name}")
    if failures:
        raise SystemExit(f"{len(failures)} failed groups. First failure: {failures[0]}")
    print(f"Passed {len(plan)} checks across {len(groups)} groups.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("views", "core", "full"), default="full", nargs="?")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1))
    parser.add_argument("--select", action="store_true", help="print the selected suite and exit")
    parser.add_argument("--list", action="store_true", help="list commands without running them")
    parser.add_argument("--base", default="", help="allow a views-only run for a documentation diff")
    args = parser.parse_args()
    suite = "views" if prose_change(args.base) else args.suite
    if args.select:
        print(suite)
        return
    plan = list(commands(suite, sys.version_info >= (3, 11)))
    if args.list:
        print(*plan, sep="\n")
        return
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if not __debug__:
        parser.error("checks require Python assertions")
    print(f"Running {suite} on Python {sys.version.split()[0]} with {args.jobs} workers.", flush=True)
    created = source_editions.materialize_editions() if suite != "views" else []
    try:
        run(plan, args.jobs)
    finally:
        if created:
            _, preserved = source_editions.clean_editions(only=set(created))
            if preserved:
                raise SystemExit(f"Preserved changed fixtures: {preserved}")


if __name__ == "__main__":
    main()
