"""季度收入预测：滚动起点回测 4 种方法，并预测 2026Q4。"""
import numpy as np, pandas as pd

df = pd.read_csv("data/quarterly_revenue.csv")
y = df.revenue_100m.values
q = df.quarter.tolist()
qtr = np.array([int(s[-1]) for s in q])

def m_snaive(t):            # 去年同季
    return y[t-4]
def m_ttm(t):               # 去年同季 × 近 4 季滚动增速
    return y[t-4] * y[t-4:t].sum() / y[t-8:t-4].sum()
def m_last_yoy(t):          # 去年同季 × 上一季同比
    return y[t-4] * y[t-1] / y[t-5]
def m_reg(t):               # 对数线性趋势 + 季度虚拟变量（只用 t 之前的数据）
    idx = np.arange(t)
    X = np.column_stack([np.ones(t), idx] + [(qtr[:t] == k).astype(float) for k in (2, 3, 4)])
    beta, *_ = np.linalg.lstsq(X, np.log(y[:t]), rcond=None)
    xt = np.array([1, t] + [float(qtr[t % len(qtr)] == k) if t < len(qtr) else float(((t % 4) + 1) == k) for k in (2, 3, 4)])
    return float(np.exp(xt @ beta))

methods = {"去年同季": m_snaive, "去年同季×滚动增速": m_ttm, "去年同季×上季同比": m_last_yoy, "趋势+季节回归": m_reg}
start = q.index("2025Q1")
rows = []
for t in range(start, len(y)):
    r = {"quarter": q[t], "actual": y[t]}
    for name, f in methods.items():
        r[name] = round(f(t), 1)
    rows.append(r)
bt = pd.DataFrame(rows)
print(bt.to_string(index=False))
print("\nMAPE（%）：")
mape = {n: round(float(np.mean(np.abs(bt[n] - bt.actual) / bt.actual) * 100), 1) for n in methods}
print(mape)
# 分两段：增长平稳期（2025Q1-2026Q1）与放缓期（2026Q2-Q3）
for lab, sl in [("平稳期 2025Q1–2026Q1", slice(0, 5)), ("放缓期 2026Q2–Q3", slice(5, 7))]:
    sub = bt.iloc[sl]
    print(lab, {n: round(float(np.mean(np.abs(sub[n] - sub.actual) / sub.actual) * 100), 1) for n in methods})

# 预测 2026Q4（t = len(y)）
t = len(y)
qtr = np.append(qtr, 4)
fc = {"去年同季": y[t-4], "去年同季×滚动增速": m_ttm(t), "去年同季×上季同比": m_last_yoy(t)}
idx = np.arange(t)
X = np.column_stack([np.ones(t), idx] + [(qtr[:t] == k).astype(float) for k in (2, 3, 4)])
beta, *_ = np.linalg.lstsq(X, np.log(y), rcond=None)
fc["趋势+季节回归"] = float(np.exp(np.array([1, t, 0, 0, 1]) @ beta))
print("\n2026Q4 预测：", {k: round(v, 1) for k, v in fc.items()})
print("对应同比：", {k: round((v / y[t-4] - 1) * 100, 1) for k, v in fc.items()})

# 同比增速异常检测：用此前 8 个季度同比的均值和标准差
yoy = pd.Series(y[4:] / y[:-4] - 1, index=q[4:]) * 100
for qq in ["2026Q2", "2026Q3"]:
    i = yoy.index.get_loc(qq)
    hist = yoy.iloc[max(0, i-8):i] if qq == "2026Q2" else yoy.iloc[i-9:i-1]
    print(qq, "同比", round(yoy[qq], 1), "参考均值", round(hist.mean(), 1), "标准差", round(hist.std(), 1),
          "z =", round((yoy[qq] - hist.mean()) / hist.std(), 1))
bt.to_csv("data/backtest.csv", index=False)
