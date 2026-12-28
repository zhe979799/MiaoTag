"""合成波形单元测试，不生成或冒充实测记录。"""
from math import isclose
from tempfile import TemporaryDirectory
from pathlib import Path
from bench import analyze, FIELDS

def test_bench():
    with TemporaryDirectory() as wd:
        p=Path(wd)/'trace.csv'
        def trace(rows, names=FIELDS):
            p.write_text(','.join(names)+'\r\n'+''.join(','.join(map(str,row))+'\r\n'
                            for row in rows),encoding='utf-8-sig')
        def fail(*args,**kwargs):
            try:analyze(p,*args,**kwargs)
            except ValueError:return
            raise AssertionError('invalid data accepted')
        def step(delta=2000,pack=.1,board=.031):
            # 单位为 Ω 与 mA。第一段基线，第二段稳态负载。
            return [(t,3650-pack*i,3650-(pack+board)*i,i)
                    for t in range(20) for i in (0 if t<=8 else delta,)]
        trace(step())
        result=analyze(p,(0,7),(11,18),max_gap=1)
        assert not result['flags']
        assert result['vbat_min_mv']==3388
        values=result['step']
        assert isclose(values['pack_mohm'],100) and isclose(values['board_mohm'],31)
        assert isclose(values['reference_only_mv_at_3650_and_2000ma'],3388)
        assert isclose(result['used_mah'],2000*10.5/3_600_000)
        trace(step(pack=.18))
        problem=analyze(p,(0,8),(10,19),max_gap=.5)
        assert len(problem['flags'])==4 and problem['min_margin_mv']<0
        trace(step(delta=400))
        assert any('不足 2 A' in item for item in analyze(p,(0,8),(10,19))['flags'])
        # 不等间隔采样，一小时内电流从 0 线性爬升到 10 mA。
        trace([(360000*i,4000,3990-i,i) for i in (0,2,3,6,8,10)])
        profile=analyze(p,usable=150)
        assert isclose(profile['used_mah'],5) and isclose(profile['input_mwh'],20)
        assert profile['max_gap_ms']==1080000 and profile['repeating_profile_h']==30
        windows=analyze(p,(360000,1440000),(1800000,3240000))
        assert isclose(windows['step']['delta_ma'],4.5)
        assert isclose(windows['step']['board_mohm'],1000)
        fail((0,3),None)
        fail((0,500000),(499999,3600000))
        fail((-100,1200000),(1200000,3600000))
        fail((0,10),(11,20))
        fail(usable=float('nan'))
        fail(max_gap=0)
        for rows in ([],[(0,3900,3850,2)],[(1,3940,3900,3),(1,3900,3890,40)],
                     [(0,3700,'NaN',12),(1,3600,3580,200)],
                     [(0,3700,3600,-4),(3,3699,3655,20)],
                     [(0,3900,3899,'inf')],[(0,1,2,3,4)],[(0,1,2)]):
            trace(rows)
            fail()
        trace([(0,3,2,1),(10,5,4,3)],('t_ms','vbat_mv','vbat_mv','current_ma'))
        fail()
        trace([(0,3960,3960,0),(1,3960,3960,0),(2,3960,3960,0),(3,3960,3960,0)])
        fail((0,1),(2,3))
        fail(usable=100)
        print('PASS synthetic traces only. Nonuniform integration, clipped time windows, split impedance, rail limits, gap, malformed input.')
if __name__=='__main__':test_bench()

