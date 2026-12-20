import os,sys,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def run(*cmd):
    print('>',*cmd,flush=True)
    subprocess.run(cmd,check=True)
for source,name in [('src/main.cpp','graph'),('tests/check.cpp','check')]:
    run(os.environ.get('CXX','g++'),'-std=c++17','-O3','-Wall','-Wextra',source,'-o',name+('.exe' if os.name=='nt' else ''))
run('./check.exe' if os.name=='nt' else './check')
run(sys.executable,'bench.py')
run(sys.executable,'tests/audit.py')
run(sys.executable,'tests/scale.py')
run(sys.executable,'weights.py')
run(sys.executable,'certificate.py')
run(sys.executable,'study.py')
run(sys.executable,'dashboard.py')
