-- 1. 季度收入同比与同比增速变化（LAG 窗口函数，滞后 4 个季度）
WITH q AS (
  SELECT quarter, revenue_100m,
         LAG(revenue_100m, 4) OVER (ORDER BY quarter) AS rev_ly
  FROM quarterly_revenue
)
SELECT quarter, revenue_100m,
       ROUND(100.0 * (revenue_100m / rev_ly - 1), 1) AS yoy_pct
FROM q
WHERE rev_ly IS NOT NULL;

-- 2. 2026Q3 各业务对总收入同比的贡献（由同比增速倒推上年同期）
WITH s AS (
  SELECT segment, q3_2026_100m AS cur,
         CASE WHEN yoy_pct IS NOT NULL THEN q3_2026_100m / (1 + yoy_pct / 100.0) END AS ly
  FROM segment_q3
),
tot AS (SELECT revenue_100m AS ly_total FROM quarterly_revenue WHERE quarter = '2025Q3')
SELECT s.segment,
       ROUND(s.cur, 2) AS q3_2026,
       ROUND(COALESCE(s.ly, tot.ly_total - (SELECT SUM(ly) FROM s WHERE ly IS NOT NULL)), 2) AS q3_2025,
       ROUND(100.0 * (s.cur - COALESCE(s.ly, tot.ly_total - (SELECT SUM(ly) FROM s WHERE ly IS NOT NULL))) / tot.ly_total, 2) AS contribution_pp
FROM s CROSS JOIN tot
ORDER BY contribution_pp DESC;

-- 3. 2025 年各业务收入占比
SELECT segment, rev_2025_100m,
       ROUND(100.0 * rev_2025_100m / SUM(rev_2025_100m) OVER (), 1) AS share_of_4_segments_pct
FROM segment_annual_2025
ORDER BY rev_2025_100m DESC;

-- 4. 2026Q1 各业务同比
SELECT segment, ROUND(100.0 * (q1_2026_100m / q1_2025_100m - 1), 1) AS yoy_pct
FROM segment_q1;
