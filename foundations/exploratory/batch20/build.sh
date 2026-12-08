set -eu
cd "$HOME/yuan-foundations/upstream/AlChemy/LambdaReactor"
cc -ansi -D_DEFAULT_SOURCE -O3 -I../IPC/Socket -I../IPC/Shmem -c main_assay.c -o main_assay.o
cc -o ALCHEMY_ASSAY avl.o avlaccess.o getopt.o io.o lambda.o conversions.o options.o regex.o utilities.o randomexpr.o filter.o reactor_spatial.o interact.o ../IPC/Socket/socket.o ../IPC/Shmem/shmem.o peephole.o type_client.o main_assay.o -lm
cd "$HOME/yuan-foundations/batch19/residue"
printf '%s\t%s\n' '\x.x' '\f.\x.x' '\n.\f.\x.(f)((n)f)x' '\f.\x.(f)x' '\x.(x)x' '\x.(x)x' | TERM=dumb "$HOME/yuan-foundations/upstream/AlChemy/LambdaReactor/ALCHEMY_ASSAY" | tail -12
