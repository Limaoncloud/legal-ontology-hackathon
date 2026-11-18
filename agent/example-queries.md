# Example queries for the lh_finance source

Add these as example queries on the mounted `lh_finance` source (natural language question and T-SQL). The agent retrieves the closest examples by similarity.

**Fees billed by financial year**
```sql
SELECT p.fiscal_year, SUM(f.fees_billed_gbp) AS fees_billed_gbp
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
GROUP BY p.fiscal_year
ORDER BY p.fiscal_year;
```

**WIP by matter at the end of FY27 P07 (a balance: filter to one period, never sum across periods)**
```sql
SELECT f.matter_id, m.matter_name, f.wip_closing_gbp
FROM dbo.matter_financials AS f
JOIN dbo.matters AS m ON m.matter_id = f.matter_id
WHERE f.period_id = 'FY27-P07' AND f.wip_closing_gbp > 0
ORDER BY f.wip_closing_gbp DESC;
```

**Fees billed in FY26 by primary NOSLegal sector (no double counting)**
```sql
SELECT s.sector_code, SUM(f.fees_billed_gbp) AS fees_billed_gbp
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
JOIN dbo.matter_sectors AS s ON s.matter_id = f.matter_id AND s.is_primary = 1
WHERE p.fiscal_year = 'FY26'
GROUP BY s.sector_code
ORDER BY fees_billed_gbp DESC;
```

**Matter-related hours by work type and quarter in FY27**
```sql
SELECT m.work_type_code, p.fiscal_quarter, SUM(f.hours_recorded) AS hours
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
JOIN dbo.matters AS m ON m.matter_id = f.matter_id
WHERE p.fiscal_year = 'FY27'
GROUP BY m.work_type_code, p.fiscal_quarter;
```
