"""Refresh the website's data without calling any AI, so it's always free.

Run this after editing files in test_cases/, so the website shows the
current questions. Results from earlier runs are kept.

    python update_site.py
"""

from dotenv import load_dotenv

from evals import results

if __name__ == "__main__":
    # results.save() needs the secrets from .env to check that they aren't in the file.
    load_dotenv()
    results_data = results.load()
    results.add_test_cases(results_data)
    results.save(results_data)
    print(f"Website data updated: {len(results_data['categories'])} categories.")
