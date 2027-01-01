"""Write per-source health to the Actions summary; cached content is not a fresh import."""
from pathlib import Path
import json,os
snapshot=json.loads(Path('src/data/public-writing.json').read_text())
lines=['## Writing refresh', '', '| Source | Status | Fetched | Included | Last success | Latest included |','| --- | --- | ---: | ---: | --- | --- |']
for s in snapshot['sources']:
 lines.append(f"| {s['name']} | {s['status']} | {s.get('fetchedCount','?')} | {s.get('includedCount','?')} | {s.get('lastSuccess') or 'never'} | {s.get('newestIncluded') or 'none'} |")
 if s['status']!='fresh':
  print(f"::warning::{s['name']} status {s['status']}; source refresh incomplete. Previously verified articles retained.")
out=os.environ.get('GITHUB_STEP_SUMMARY')
if out:
 with open(out,'a') as f:f.write('\n'.join(lines)+'\n')
else:print('\n'.join(lines))
