"""仅离线读放电波形 CSV。电压分别取 J1 和模组端本地差分，电流放电为正。"""
import argparse
import csv
import json
import math
from pathlib import Path

FIELDS = ('t_ms', 'j1_mv', 'vbat_mv', 'current_ma')
VBAT_MIN, VBAT_MAX = 3300.0, 4300.0


def samples(reader):
    if reader.fieldnames is None or sorted(reader.fieldnames) != sorted(FIELDS):
        raise ValueError("CSV 表头必须包含且仅包含 " + ','.join(FIELDS))
    for r in reader:
        try:
            if None in r:
                raise ValueError('列数过多')
            values = tuple(float(r[k]) for k in FIELDS)
            if not all(map(math.isfinite, values)):
                raise ValueError('非有限值')
        except (ValueError, TypeError) as exc:
            raise ValueError(f'第 {reader.line_num} 行列数或读数有误') from exc
        t, pack, soc, current = values
        if current < 0 or pack < 0 or soc < 0:
            raise ValueError(f'第 {reader.line_num} 行检测到负读数。只接受同向放电数据')
        if max(soc, pack) > 10000 or current > 50000:
            raise ValueError(f'第 {reader.line_num} 行异常。检查 mV、mA 或量程')
        yield values


class Interval:
    """梯形积分。首尾可落在采样点之间，按两端观测线性插值。"""
    def __init__(self, limits=None):
        self.limits = limits
        self.dt = self.gap = 0.0
        self.area = [0.0]*4
        self.count = 0
        self.low = self.high = self.peak = None

    def observe(self, row):
        t, j, v, i = row
        if self.limits and not self.limits[0] <= t <= self.limits[1]:
            return
        self.count += 1
        if self.low is None or v < self.low[1]:
            self.low = (t, v)
        if self.high is None or v > self.high[1]:
            self.high = (t, v)
        if self.peak is None or i > self.peak[1]:
            self.peak = (t, i)

    def add(self, a, b):
        left, right = a[0], b[0]
        if self.limits:
            left = max(left, self.limits[0])
            right = min(right, self.limits[1])
        if left >= right:
            return
        gap = b[0]-a[0]
        self.gap = max(self.gap, gap)
        duration = right-left
        self.dt += duration
        # 电池端输入功率为 mV × mA，即 µW。
        v1 = (*a[1:], a[1]*a[3])
        v2 = (*b[1:], b[1]*b[3])
        f = ((left-a[0])+(right-a[0])) / (2*gap)
        for k, (x, y) in enumerate(zip(v1, v2)):
            self.area[k] += duration*(x+f*(y-x))

    def mean(self):
        if self.count < 2 or self.dt <= 0:
            raise ValueError('每个积分窗口至少需两个采样点，请检查窗口范围和时间单位')
        return [s/self.dt for s in self.area]

    def describe(self):
        j, v, i, p = self.mean()
        return dict(samples=self.count, duration_ms=self.dt, max_gap_ms=self.gap,
                    j1_mean_mv=j, vbat_mean_mv=v, mean_ma=i, input_mean_mw=p/1000,
                    vbat_min_mv=self.low[1], vbat_min_t_ms=self.low[0],
                    vbat_max_mv=self.high[1], vbat_max_t_ms=self.high[0],
                    peak_ma=self.peak[1], peak_t_ms=self.peak[0])


def analyze(file, baseline=None, pulse=None, usable=None, max_gap=None):
    if (baseline is None) != (pulse is None):
        raise ValueError('基线和脉冲窗口需同时指定')
    if baseline is not None:
        a, b = baseline
        c, d = pulse
        if not all(map(math.isfinite, (a,b,c,d))) or not a < b <= c < d:
            raise ValueError('窗口应按时间排列，基线在前，两段不可重叠')
    if any(x is not None and (not math.isfinite(x) or x <= 0) for x in (usable, max_gap)):
        raise ValueError('可用容量和最大采样间隔应为正数')
    whole = Interval()
    windows = [whole]
    if baseline is not None:
        windows.extend([Interval(baseline), Interval(pulse)])
    begin = last = None
    with Path(file).open(encoding='utf-8-sig', newline='') as fp:
        for row in samples(csv.DictReader(fp)):
            if last is None:
                begin = row[0]
            elif not (row[0] > last[0] and math.isfinite(row[0]-last[0])):
                raise ValueError('时间戳必须严格递增，无重复或回退')
            for window in windows:
                window.observe(row)
                if last is not None:
                    window.add(last, row)
            last = row
    result = whole.describe()
    result['used_mah'] = whole.area[2]/3_600_000
    result['input_mwh'] = whole.area[3]/3_600_000_000
    result['min_margin_mv'] = whole.low[1]-VBAT_MIN
    flags = []
    result['flags'] = flags
    result['scope'] = '仅对已采样点筛查，不能判定射频瞬态、安全、量产或真实续航达标'
    if whole.low[1] < VBAT_MIN or whole.high[1] > VBAT_MAX:
        flags.append('VBAT 采样点越出 3.3–4.3 V 工程窗口')
    if max_gap is not None and whole.gap > max_gap:
        flags.append('记录间隔超过给定上限，积分和极值可能失真')
    if usable is not None:
        if result['mean_ma'] <= 0:
            raise ValueError('零电流无法外推时长')
        result['assumed_usable_mah'] = usable
        result['repeating_profile_h'] = usable/result['mean_ma']
    if baseline is not None:
        if begin > a or last[0] < d:
            raise ValueError('积分窗口超出记录范围')
        rest, load = windows[1:]
        j0, v0, i0, _ = rest.mean()
        j1, v1, i1, _ = load.mean()
        delta = i1-i0
        if delta <= 0:
            raise ValueError('脉冲段平均电流必须大于基线平均电流')
        pack = (j0-j1)*1000/delta
        total = (v0-v1)*1000/delta
        board = total-pack
        result['step'] = dict(
            baseline=rest.describe(), pulse=load.describe(), delta_ma=delta,
            pack_drop_mv=j0-j1, board_drop_mv=(j1-v1)-(j0-v0),
            pack_mohm=pack, board_mohm=board, total_mohm=total,
            reference_only_mv_at_3650_and_2000ma=3650-total*2)
        if pack < -1e-8 or board < -1e-8:
            flags.append('等效电阻为负，检查窗口、量测参考和同步误差')
        if pack > 100 + 1e-8:
            flags.append('整包含引线的阶跃电阻超过 100 mΩ 设计目标')
        if total > 150 + 1e-8:
            flags.append('全路径阶跃电阻超过 150 mΩ 设计预算')
        if delta < 1999.999:
            flags.append('阶跃不足 2 A，不能据此确认 2 A 工况')
        if rest.count < 5 or load.count < 5:
            flags.append('稳态窗口样点太少，优先缩短采样间隔')
        if abs(j0-3650) > 50:
            flags.append('基线超出 3.65 V ± 50 mV，低压端需另测')
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file', help='CSV，表头为 '+','.join(FIELDS))
    cli.add_argument('--baseline-ms', type=float, nargs=2, metavar=('START','END'), help='阶跃前稳态窗口')
    cli.add_argument('--pulse-ms', type=float, nargs=2, metavar=('START','END'), help='阶跃后稳态窗口')
    cli.add_argument('--usable-mah', type=float, help='可用容量，按整段记录周期性重复外推')
    cli.add_argument('--max-gap-ms', type=float, help='给定允许的最大采样间隔')
    opt = cli.parse_args()
    try:
        result = analyze(opt.file,opt.baseline_ms,opt.pulse_ms,opt.usable_mah,opt.max_gap_ms)
        print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
        return int(bool(result['flags']))
    except (OSError,ValueError,csv.Error) as err:
        cli.error(str(err))


if __name__ == '__main__':
    raise SystemExit(main())

