import argparse
import json
import os
import re
import requests

CACHE_PATH = "problems_cache.json"
API_URL = "https://codeforces.com/api/problemset.problems"

def fetch_and_cache_problems():
    print("Fetching problems from API...")
    resp = requests.get(API_URL)
    resp.raise_for_status()
    data = resp.json()
    if data['status'] != 'OK':
        raise RuntimeError("API error")
    with open(CACHE_PATH, 'w') as f:
        json.dump(data, f)
    return data['result']['problems']

def load_cached_problems():
    if not os.path.exists(CACHE_PATH):
        return fetch_and_cache_problems()
    with open(CACHE_PATH) as f:
        data = json.load(f)
    return data['result']['problems']

def parse_problem_id(problem_id_str):
    # Regex: digits at start + rest (index)
    match = re.fullmatch(r"(\d+)([A-Za-z]\d*)", problem_id_str)
    if not match:
        raise ValueError("Problem ID format invalid.")
    contest_id = int(match.group(1))
    index = match.group(2)
    return contest_id, index

def find_problem(problems, contest_id, index):
    for p in problems:
        if p.get('contestId') == contest_id and p.get('index') == index:
            return p
    return None

def main():
    parser = argparse.ArgumentParser(description="Codeforces Problem Explorer")
    parser.add_argument("problem_id", help="problem ID, e.g. 4A, 1316E, 2118D2")
    parser.add_argument("-t", "--tags", action="store_true", help="show problem tags")
    parser.add_argument("-r", "--refresh", action="store_true", help="refresh cache")
    args = parser.parse_args()

    if args.refresh or not os.path.exists(CACHE_PATH):
        problems = fetch_and_cache_problems()
    else:
        problems = load_cached_problems()

    try:
        contest_id, index = parse_problem_id(args.problem_id)
    except ValueError as e:
        print(f"Error: {e}")
        return

    problem = find_problem(problems, contest_id, index)
    if problem is None:
        print("Problem not found.")
        return

    print(f"{problem['name']}")
    print(f"{problem.get('rating', 'N/A')}")
    if args.tags:
        print(f"[{', '.join(problem.get('tags', []))}]")

if __name__ == "__main__":
    main()
