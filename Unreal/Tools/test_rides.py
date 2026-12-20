"""Optional Linux integration test. Pass a source-built UnrealEditor-Cmd path."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sources = root/'Tools'/'PlayTest'


def test(exe, tmp):
    engine = exe.parents[2]
    version = json.loads((exe.parent/'UnrealEditor.version').read_bytes())
    minor = version['MinorVersion']
    if (version['MajorVersion'],minor) not in ((5,5),(5,8)):
        raise SystemExit("Use a 5.5 or 5.8 editor build.")
    project = tmp/'FRBRun.uproject'
    settings = json.loads((root/'RoboticsBuilding.uproject').read_bytes())
    settings['EngineAssociation'] = f'5.{minor}'
    settings['Modules'] = [dict(Name='FRBRun',Type='Runtime',LoadingPhase='PostEngineInit')]
    project.write_text(json.dumps(settings,indent=2))
    src = tmp/'Source'/'FRBRun'
    src.mkdir(parents=True)
    shutil.copy2(sources/'FRBRun.cpp',src)
    shutil.copy2(sources/'FRBRun.Build.cs.in',src/'FRBRun.Build.cs')
    target = (sources/'FRBRunEditor.Target.cs.in').read_text()
    if minor == 8:
        target = target.replace('BuildSettingsVersion.V5','BuildSettingsVersion.Latest')
        target = target.replace('EngineIncludeOrderVersion.Unreal5_5','EngineIncludeOrderVersion.Latest')
    (src.parent/'FRBRunEditor.Target.cs').write_text(target)
    shutil.copytree(root/'Config',tmp/'Config')
    shutil.copytree(root/'Content'/'FRB',tmp/'Content'/'FRB')
    subprocess.run(['bash',engine/'Build/BatchFiles/Linux/Build.sh','FRBRunEditor','Linux','Development',
                    '-Project='+str(project),'-NoEngineChanges','-NoHotReload','-MaxParallelActions=3',
                    '-Module=FRBRun','-NoUBA','-NoUBALocal','-NoBuildUHT','-NoAdaptiveUnity'],
                   cwd=tmp,check=True)
    # A module-only build omits the manifest. Use the local editor build ID
    # rather than shipping a binary specific to a single installation.
    manifest = dict(BuildId=version['BuildId'],Modules={'FRBRun':'libUnrealEditor-FRBRun.so'})
    (tmp/'Binaries/Linux/UnrealEditor.modules').write_text(json.dumps(manifest))
    for name in ('Building','RoofHeight'):
        run = subprocess.run([exe,project,'/Game/FRB/'+name,'-game','-nullrhi','-RenderOffscreen',
                              '-unattended','-NoSplash','-NoSound','-nosourcecontrol','-nop4','-NoAnalytics',
                              '-NoEngineAnalytics','-NoLiveCoding','-NoCrashDialog','-stdout','-FullStdOutLogOutput',
                              '-NoLogTimes','-usefixedtimestep','-fps=60','-corelimit=8'],cwd=tmp,timeout=300,
                             stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
        print(name)
        for line in run.stdout.splitlines():
            if 'FRBGLASS' in line or 'FRBSTAIR' in line or 'FRBDOOR' in line or 'FRBROOM' in line or 'FRBTEST' in line or 'FRBNAV' in line or 'Error:' in line:
                print(line)
        probes = [line for line in run.stdout.splitlines() if 'FRBNAV phase=' in line]
        if (len(probes)<24 or any('lobby=1 cabin=0 route=0' not in line for line in probes)):
            raise SystemExit(f'Lobby or shaft navigation failed for {name}.')
        if (run.returncode or 'Error:' in run.stdout or 'FRBTEST PASS' not in run.stdout
                    or 'FRBNAV initial PASS' not in run.stdout
                    or 'FRBGLASS pause=' not in run.stdout or 'resumed=1' not in run.stdout
                    or 'FRBROOM PASS' not in run.stdout or 'FRBROOM FAIL' in run.stdout
                    or 'FRBSTAIR L2 PASS' not in run.stdout or 'FRBSTAIR L3 PASS' not in run.stdout
                    or 'FRBGLASS PASS' not in run.stdout or 'FRBGLASS FAIL' in run.stdout
                    or 'FRBDOOR PASS' not in run.stdout or 'FRBDOOR FAIL' in run.stdout):
            raise SystemExit(f'Visitor test failed for {name}.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('python3 Tools/test_rides.py /path/to/Engine/Binaries/Linux/UnrealEditor-Cmd')
    with tempfile.TemporaryDirectory(prefix='frb-rides-') as tmp:
        test(Path(sys.argv[1]).resolve(),Path(tmp))
