#!/usr/bin/env python3
"""What the listener said about earlier melodies, kept in the agent's workspace. Python 3 standard library only.

  verdicts.py show                                                       every verdict so far, oldest first
  verdicts.py add --take FOLDER --kind KIND --seed N --plan ID --words "what the listener said, word for word"

The file is melody-book/verdicts.jsonl under the folder given with --workspace, or under the folder that holds skills/."""
import argparse, datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('do', choices=['show', 'add'])
    for k in ('take', 'kind', 'seed', 'plan', 'words', 'workspace'): A.add_argument('--' + k)
    a = A.parse_args(); up = os.path.dirname(HERE)
    if not a.workspace and os.path.basename(up) != 'skills': sys.exit('give the workspace folder with --workspace')
    path = os.path.join(a.workspace or os.path.dirname(up), 'melody-book', 'verdicts.jsonl')
    if a.do == 'add':
        if not (a.take and a.words and a.words.strip()): sys.exit('add needs --take and --words')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'a', encoding='utf8') as f: f.write(json.dumps(dict(date=datetime.datetime.now().astimezone().isoformat(timespec='minutes'), take=a.take, kind=a.kind, seed=a.seed, plan=a.plan, words=a.words), ensure_ascii=False) + '\n')
        print('kept in ' + path); return
    if not os.path.exists(path): print('no verdicts yet'); return
    with open(path, encoding='utf8') as f:
        for l in f:
            if l.strip(): v = json.loads(l); print(f'{v["date"]}  {v["take"]}  kind {v["kind"]}, seed {v["seed"]}, plan {v["plan"]}\n  the listener said: {v["words"]}')
if __name__ == '__main__': main()
