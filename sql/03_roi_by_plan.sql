-- Typical ROI and renewal by plan.
SELECT plan, COUNT(*) AS accounts, ROUND(MEDIAN(roi_likely), 1) AS median_roi,
       ROUND(AVG(renewed), 3) AS renewal_rate, MAX(annual_price) AS annual_price
FROM accounts
GROUP BY plan
ORDER BY annual_price;
