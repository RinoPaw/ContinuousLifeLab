set -eu
cd "$HOME/yuan-foundations/upstream/AlChemy/LambdaReactor"
cc -ansi -D_DEFAULT_SOURCE -O3 -I../IPC/Socket -I../IPC/Shmem -c main_residue.c -o main_residue.o
cc -o ALCHEMY_RESIDUE avl.o avlaccess.o getopt.o io.o lambda.o conversions.o options.o regex.o utilities.o randomexpr.o filter.o reactor_spatial.o interact.o ../IPC/Socket/socket.o ../IPC/Shmem/shmem.o peephole.o type_client.o main_residue.o -lm
cd "$HOME/yuan-foundations/batch19"
mkdir -p residue
cd residue
cp ../world8 state
cp ../batch15/alchemy/17001_local/alchemy.inp alchemy.inp
python3 - <<'PY'
from pathlib import Path
from collections import Counter
c=Counter(l.split(' ',3)[3] for l in Path('state').read_text().splitlines())
Path('initial').write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(c.items()),1)))
PY
sed -i -e 's/number of collisions to perform =.*/number of collisions to perform = 500/' -e 's/snapshot interval =.*/snapshot interval = 250/' alchemy.inp
YUAN_PARTICLE_MODE=local YUAN_FORCE=material YUAN_PARTICLE_STATE=state YUAN_RESIDUE=local "$HOME/yuan-foundations/upstream/AlChemy/LambdaReactor/ALCHEMY_RESIDUE" > events.log 2>stderr.log
cmp state world0
wc -l world2 world2.residue
grep -c '^EVENT:' events.log
grep -c '^RES:' events.log
