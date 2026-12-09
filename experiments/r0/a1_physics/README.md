# Reproduce fixed carrier pilot
Read PROTOCOL.md and R0 first. Use Python 3.11+ (PC tested3.14.7), NumPy for independent snapshot audits and C++17 compiler. From this directory, in a new output directory:
```
python build.py ../a1_scale/scale.cpp physics.cpp
clang++ -O3 -std=c++17 physics.cpp -o physics.exe
python run.py physics.exe smoke --workers 6 --smoke
python run.py physics.exe pilot --workers 24
python analyze.py pilot
python audit.py pilot
```
Linux substitute g++ and ./physics. Ensure compiler runtime DLLs on PATH on Windows. Output directories must not exist. Mask histories are generated first and immutable, output per-run manifests. Allow at least several GB disk. PC results summary.json and RESULTS.md archived; raw output on PC. No formal seeds or mobility.