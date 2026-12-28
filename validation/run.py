"""只运行 MiaoTag-A5 内明确列出的离线检查，按顺序运行以控制内存占用。"""
from pathlib import Path
import os,sys,subprocess,argparse,platform,datetime
d=Path(__file__).resolve().parent
root=d.parent
tasks={
    'cam':['hardware/cam.py'],
    'prepare':['firmware/builder.py','--check'],
    'portal':['design/start.py','--check']
}
groups={
 'pcb': 'cam board clearances stencil power drop bench rf',
 'case': 'insert stack jig joints arc view',
 'device': 'prepare checkout bluetooth reacquire sensor awake eco clock energy trail home stage system',
 'cost': 'budget portal start',
 'release': 'objects handoff'
}
for names in groups.values():
    for item in names.split():tasks.setdefault(item,['validation/test_'+item+'.py'])
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('suites',nargs='*',help='pcb / case / device / cost 或单项名称，默认检查本工程的全部分组')
    a.add_argument('--record',action='store_true',help='通过后保存本工程整套检查的输出')
    args=a.parse_args()
    if not __debug__:a.error('检查脚本需要启用 assert，不能使用 -O')
    wanted=[]
    for name in args.suites or list(groups):
        for key in groups.get(name,name).split():
            if key not in tasks:a.error('未知检查项 '+key)
            if key not in wanted:wanted.append(key)
    if args.record and set(wanted)!=set(tasks):a.error('只记录完整的离线检查')
    env=os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    report=[]
    def log(s):
        s=s.replace(str(root),'.').replace(str(Path.home()),'~')
        print(s,flush=True)
        report.append(s)
    log('MiaoTag A5 · Rev 5  |  Independent offline checks  |  No device connected')
    log(datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')+'  |  Python '+platform.python_version()+'  |  '+platform.system()+' '+platform.machine())
    log('Physical, RF, price, carrier, battery safety and comfort tests require samples.')
    for s in wanted:
        log('\n> python3 -B '+' '.join(tasks[s]))
        with subprocess.Popen([sys.executable,'-Bu',*tasks[s]],env=env,cwd=root,stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT,encoding='utf-8',errors='replace') as proc:
            for line in proc.stdout:log(line.rstrip())
            if proc.wait():raise SystemExit('Check failed: '+s)
        log('Passed '+s)
    log('\nPassed '+str(len(wanted))+' offline checks.')
    if args.record:(d/'Checks.txt').write_text('\n'.join(report)+'\n',encoding='utf-8')
if __name__=='__main__':main()
