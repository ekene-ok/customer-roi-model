-- Renewal rate by the value a customer gets back (likely case).
SELECT CASE WHEN roi_likely < 1 THEN 'Under 1x' WHEN roi_likely < 3 THEN '1x to 3x'
            WHEN roi_likely < 10 THEN '3x to 10x' ELSE '10x or more' END AS roi_band,
       COUNT(*) AS accounts,
       ROUND(AVG(renewed), 3) AS renewal_rate
FROM accounts
GROUP BY 1
ORDER BY MIN(roi_likely);
