"""Run real DTM CI on new files without changing the user's Git index."""
from pathlib import Path
import os,subprocess,sys
R=Path(__file__).resolve().parents[2];O=R/'source/dump_runtime'
env=dict(os.environ);objects=O/'ci_objects';objects.mkdir(exist_ok=True)
env['GIT_INDEX_FILE']=str(O/'ci.index');env['GIT_OBJECT_DIRECTORY']=str(objects)
real=Path(subprocess.check_output(['git','-C',str(R),'rev-parse','--git-path','objects'],text=True).strip())
env['GIT_ALTERNATE_OBJECT_DIRECTORIES']=str((real if real.is_absolute() else R/real).resolve())
subprocess.run(['git','-C',str(R),'read-tree','HEAD'],env=env,check=True)
new=['dumpTruck.xml','dumpTruck.i3d','store_dumpTruck.dds','scripts/DumpTruckBody.lua','tests/test_dump.py','docs/specs/dump.md']
new += [p.relative_to(R).as_posix() for p in (R/'assets/dumpTruck').iterdir() if p.suffix in ['.i3d','.shapes','.dds']]
subprocess.run(['git','-C',str(R),'add','--',*new],env=env,check=True)
with (O/'ci_check.log').open('w') as log:
    result=subprocess.run([sys.executable,str(R.parent/'Library/_DTMCI/ci/fs25_mod.py'),'check','--root',str(R)],env=env,stdout=log,stderr=subprocess.STDOUT)
print('DTM CI exit',result.returncode,'(temporary index and objects; real index untouched)')
sys.exit(result.returncode)
