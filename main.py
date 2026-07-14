"""
main.py
CLI entry point for the Python Code Plagiarism Detector.

Usage:
    # Compare two specific files
    python main.py --files sample_files/a.py sample_files/b.py

    # Compare every .py file in a folder against every other one
    python main.py --dir sample_files

    # Set a custom threshold (default 60%) to flag matches
    python main.py --dir sample_files --threshold 70
"""

import argparse
import itertools
import os
import sys

from detector import compare_files


def find_python_files(directory):
    files = []
    for root, _, filenames in os.walk(directory):
        for name in filenames:
            if name.endswith(".py"):
                files.append(os.path.join(root, name))
    return sorted(files)


def print_result(result):
    print("-" * 60)
    print(f"File A : {result.file_a}")
    print(f"File B : {result.file_b}")
    print(f"AST similarity    : {result.ast_similarity}%")
    print(f"Token similarity  : {result.token_similarity}%")
    print(f"Overall similarity: {result.overall_similarity}%")
    print(f"Verdict           : {result.verdict}")


def main():
    parser = argparse.ArgumentParser(
        description="Detect similarity between Python source files (AST + token based)."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--files", nargs=2, metavar=("FILE_A", "FILE_B"),
                        help="Compare exactly two files")
    group.add_argument("--dir", metavar="DIRECTORY",
                        help="Compare every .py file in a directory against every other")
    parser.add_argument("--threshold", type=float, default=60.0,
                        help="Only print/flag pairs at or above this overall similarity %% (default: 60)")

    args = parser.parse_args()
    results = []

    if args.files:
        file_a, file_b = args.files
        results.append(compare_files(file_a, file_b))
    else:
        py_files = find_python_files(args.dir)
        if len(py_files) < 2:
            print(f"Need at least 2 Python files in '{args.dir}' to compare.")
            sys.exit(1)
        for file_a, file_b in itertools.combinations(py_files, 2):
            results.append(compare_files(file_a, file_b))

    results.sort(key=lambda r: r.overall_similarity, reverse=True)

    flagged = [r for r in results if r.overall_similarity >= args.threshold]

    print(f"\nCompared {len(results)} pair(s). "
          f"{len(flagged)} pair(s) at or above {args.threshold}% similarity.\n")

    for result in results:
        if result.overall_similarity >= args.threshold:
            print_result(result)

    if not flagged:
        print("No pairs met the threshold. Showing top match anyway:")
        if results:
            print_result(results[0])

    print("-" * 60)


if __name__ == "__main__":
    main()
