
import os
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/'
for root, dirs, files in os.walk(base):
    for f in sorted(files):
        if f.endswith('.png') and ('cand' in f or 'try' in f or 'far' in f or 'v7' in f or 'v8' in f or 'v9' in f):
            print(os.path.join(root,f))
