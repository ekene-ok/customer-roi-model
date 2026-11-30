-- Typical value and ROI in each case, and how many customers get back less than they pay.
SELECT c.case_name AS "case",
       ROUND(MEDIAN(CASE c.case_name WHEN 'low' THEN value_low WHEN 'likely' THEN value_likely ELSE value_high END), -1) AS median_yearly_value,
       ROUND(MEDIAN(CASE c.case_name WHEN 'low' THEN roi_low WHEN 'likely' THEN roi_likely ELSE roi_high END), 1)        AS median_roi,
       ROUND(AVG(CASE WHEN (CASE c.case_name WHEN 'low' THEN roi_low WHEN 'likely' THEN roi_likely ELSE roi_high END) < 1
                 THEN 1 ELSE 0 END), 3)                                                                                    AS share_under_1x
FROM accounts, (VALUES ('low'), ('likely'), ('high')) AS c(case_name)
GROUP BY c.case_name
ORDER BY CASE c.case_name WHEN 'low' THEN 1 WHEN 'likely' THEN 2 ELSE 3 END;
