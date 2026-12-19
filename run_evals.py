"""Run AI evals from the command line.

Examples:
    python run_evals.py --target gemini                    # all categories
    python run_evals.py --target gemini --category math    # one category
    python run_evals.py --target gemini --no-cache         # ignore saved answers, call the API again
"""

import argparse

from dotenv import load_dotenv

import config
from evals import loader, results, runner
from evals.ask import list_targets, load_target, loaded_targets


def parse_args():
    """Read the options typed after `python run_evals.py`."""
    parser = argparse.ArgumentParser(description="Evaluate an AI system on the test cases in test_cases/.")
    parser.add_argument("--target", required=True, help=f"which AI to test: {', '.join(list_targets())}")
    parser.add_argument("--category", help="run only this category, e.g. math (default: all categories)")
    parser.add_argument("--no-cache", action="store_true", help="ignore saved answers and call the API again")
    return parser.parse_args()


def main():
    # Read secrets from .env before anything needs them.
    load_dotenv()
    args = parse_args()

    target = load_target(args.target)
    if args.category:
        category_names = [args.category]
    else:
        category_names = loader.list_categories()

    print(f"Evaluating '{args.target}' (model: {target.MODEL})")
    results_data = results.load()
    results.add_test_cases(results_data)

    for name in category_names:
        category = loader.load_category(name)
        print(f"\n{category['title']} ({len(category['cases'])} cases)")
        case_results = runner.run_category(args.target, category, use_cache=not args.no_cache)
        results.update(results_data, args.target, target, category, case_results)
        # Save after every category, so a crash later doesn't lose finished work.
        results.save(results_data)

    print_summary(results_data, args.target, category_names)
    print_token_usage()


def print_summary(results_data, target_name, category_names):
    """Print the pass rate of each category that was just run."""
    print(f"\nSummary for {target_name}:")
    target_results = results_data["targets"][target_name]
    for name in category_names:
        summary = target_results["categories"][name]["summary"]
        # {name:<22} pads the name to 22 characters so the columns line up;
        # {rate:.0%} shows 0.889 as "89%".
        line = f"  {name:<22} {summary['passed']}/{summary['total']} passed ({summary['pass_rate']:.0%})"
        if summary["errors"]:
            line += f", {summary['errors']} errors"
        print(line)
    print(f"\nResults saved to {config.RESULTS_FILE.relative_to(config.PROJECT_DIR)}")


def print_token_usage():
    """Print how many tokens each target used in this run. Cached answers cost nothing."""
    for name, target in loaded_targets.items():
        # Only targets that call a paid API keep a token count, so it's optional.
        tokens = getattr(target, "tokens_used", None)
        if tokens:
            print(
                f"Tokens used by '{name}' this run: {tokens['input']:,} input, "
                f"{tokens['output']:,} output, {tokens['thinking']:,} thinking"
            )


if __name__ == "__main__":
    main()
