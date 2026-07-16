Analyze the Apache-style access log at `/app/access.log` and write a summary to
`/app/report.json`.

Success criteria:

1. `/app/report.json` exists and contains a valid JSON object.
2. The object has exactly these keys: `total_requests`, `unique_ips`, and
   `top_path`.
3. `total_requests` is the integer number of non-empty log records, and
   `unique_ips` is the integer number of distinct client IP addresses.
4. `top_path` is the string request path occurring most often in the log.
