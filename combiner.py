import sys
from collections import defaultdict

filename = sys.argv[1]
grouped = defaultdict(list)

with open(filename, 'r') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        user, timestamp = line.split('\t', 1)
        grouped[user].append(timestamp)

out_filename = filename.replace('.out', '.comb')
with open(out_filename, 'w') as out:
    for user in sorted(grouped):
        times = ','.join(grouped[user])
        out.write(f"{user}\t{times}\n")
