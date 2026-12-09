# Reproduce A1 stock rescue

Read R0 and [PROTOCOL.md](PROTOCOL.md) first. All seeds are development only. Native source [../a1_scale/scale.cpp](../a1_scale/scale.cpp), Git blob 02171fbd811fa8447ae09a377ff97c869921e012. Build script blob db14ac00cb121dd64a62bc387391744edf2bc639; generated rescue.cpp SHA256 3a3f050aa43852a09fb6a5c12913a37a55b073a4549e48cd2eca98c9e287a750. Original C++ code unchanged outside explicit rescue. Test environment: Linux, GCC C++17, Python with NumPy, SciPy 1.17.0, NetworkX 3.6.1. Approximately 7GB raw output for full previous72 plus24 rescue runs; allow additional space for build and manifests. Four workers tested, 24-worker PC not tested. 

From this directory:
```sh
g++ -O3 -std=c++17 ../a1_scale/scale.cpp -o scale
python build_rescue.py ../a1_scale/scale.cpp rescue.cpp
g++ -O3 -std=c++17 rescue.cpp -o rescue
python prepare_native.py /path/to/native ./scale --workers 4 --include-width8
python run.py /path/to/native /path/to/rescue ./rescue --workers 4
python analyze.py /path/to/native /path/to/rescue
python network.py /path/to/native /path/to/rescue
python partner_axial.py /path/to/native /path/to/rescue
```
On Windows substitute your available C++17 compiler and executable names (e.g. clang++ and scale.exe/rescue.exe). Use dedicated new output directories. Existing exact historical files can be supplied in place of regenerating native. The optional native generation helper is newly written, equivalent argument schedule but not separately tested on Windows. The rescue build/run and analyses were executed and validated on Linux. No remote-tool retry or access workaround is required. 

Rescue event kinds 5/6 are explicit reservoir import/export. Added activation provenance donor ID0, tag -1, excluded from biological activation edge matrix; do not feed these streams to old observers unaware of the new events. Local CSV has two rows per width at sweep1536 (before, after); use rescue.csv to account for the intervention. run.csv energy/mass columns require separate rescue in/out ledger; analyze.py checks this. First native generation uses existing unchanged simulator; validate with original scale protocol. Check all 24 runs against summary.json and RESULTS.md. Exact files may depend on little-endian binary platform; independent replay is required on a new platform. Raw outputs are not tracked in GitHub. No execution of formal seeds or new basal laws.
