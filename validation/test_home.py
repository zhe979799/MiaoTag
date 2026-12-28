"""只比较开关 4G 的增量；读取真实任务占时，重入网电流、时间和飞行底流是假设。"""
from test_energy import run, ROOT, capacity
import csv,sys

def run_all():
    with (ROOT/'design/Day.csv').open(encoding='utf-8-sig') as src:
        normal=list(csv.DictReader(src))
    situations=[
        ('日常，8 秒入网','mixed',8,150,.55,9),
        ('日常，20 秒入网','mixed',20,150,.55,9),
        ('日常，28 秒入网','mixed',28,150,.55,9),
        ('日常，46 秒超时退避','mixed',46,150,.55,9),
        ('日常，待机偏高','mixed',8,150,1.10,9),
        ('全天静止，有家庭热点','seen',8,150,.55,14),
        ('日常，未配置家庭热点','away',8,150,.55,15),
        ('日常，弱网不暂关','mixed',8,150,.55,16)]
    result=[['工况','常规底流mA','飞行底流mA','记录离网秒','入网次','回网mA','每次秒','原始日耗mAh',
             '节省待机mAh','再入网mAh','估计日耗mAh','预计小时','省电不暂关h','4G提交数']]
    for title,behaviour,duration,current,off,idx in situations:
        daily,seconds,n,sent=run(title,behaviour,eco=True,poor=idx==16,nap=True,join_s=duration)
        base=float(normal[idx]['idle_mA'])
        saved=(base-off)*seconds/3600
        attach=current*duration*n/3600
        net=daily-saved+attach
        result.append([title,base,off,seconds,n,current,duration,round(daily,6),round(saved,6),
                       round(attach,6),round(net,6),round(capacity*24/net,2),
                       float(normal[idx]['A8_h']),sent])
        print(title,round(seconds/3600,3),'h offline',n,'rejoins',sent,'posts',round(net,2),'mAh',result[-1][-3],'h', flush=True)
    a,b,c,d,e,f,g,h=result[1:]
    assert a[-3]>b[-3] and a[-3]>c[-3] and a[-3]>e[-3] and a[-3]>a[-2]
    assert a[-1]==int(normal[9]['uploads']) and a[-1]>=b[-1]>=c[-1]
    assert c[4]<a[4] and d[4]<a[4] and d[-3]<a[-3] and f[-3]>a[-3]
    for row in (g,h):
        assert row[3]==0 and row[4]==0 and row[-3]==row[-2]
    path=ROOT/'design/Home.csv'
    if '--save' in sys.argv:
        with path.open('w',newline='',encoding='utf-8-sig') as o:csv.writer(o).writerows(result)
    with path.open(encoding='utf-8-sig') as i:assert list(csv.reader(i))==[[str(x) for x in row] for row in result]
    print('PASS eight opt-in schedules. No shutdown on weak LTE or absent AP, modem rejoin overhead included.')
if __name__=='__main__':run_all()
