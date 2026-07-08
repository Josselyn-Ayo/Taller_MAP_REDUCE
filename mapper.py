import sys

filename = sys.argv[1]
with open(filename, 'r') as f:
    with open(f"{filename}.out", 'w') as out:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            date_str = parts[0]
            time_str = parts[1]
            user = parts[2].split(":")[1]

            if time_str < "08:00:00" or time_str > "18:00:00":
                out.write(f"{user}\t{date_str} {time_str}\n")
