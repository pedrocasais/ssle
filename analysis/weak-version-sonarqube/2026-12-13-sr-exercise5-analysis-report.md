# Code analysis
## sr-exercise5 
#### Branch sr/exercise5
#### Version not provided 

**By: default**

*Date: 2026-12-13*

*Analyzed the: 2026-12-13*

## Introduction
This document contains results of the code analysis of sr-exercise5



## Configuration

- Quality Profiles
    - Names: Sonar way core [Python]; Sonar way core [XML]; 
    - Files: b1e5c6ed-dd27-47a4-8044-a4719a5a7bdd.json; 9d3d672c-6956-4efd-bb53-20b3bbc36c95.json; 


 - Quality Gate
    - Name: Sonar way
    - File: Sonar way.xml

## Synthesis

### Analysis Status

Reliability | Security | Security Review | Maintainability |
:---:|:---:|:---:|:---:
A | E | A | A |

### Quality gate status

| Quality Gate Status | ERROR |
|-|-|

Metric|Value
---|---
Coverage on New Code|OK
Duplicated Lines (%) on New Code|OK
New Issues|ERROR (1 is greater than 0)


### Metrics

Coverage | Duplications | Comment density | Median number of lines of code per file | Adherence to coding standard |
:---:|:---:|:---:|:---:|:---:
0.0 % | 0.0 % | 5.4 % | 40.5 | 99.8 %

### Tests

Total | Success Rate | Skipped | Errors | Failures |
:---:|:---:|:---:|:---:|:---:
0 | 0 % | 0 | 0 | 0

### Detailed technical debt

Reliability|Security|Maintainability|Total
---|---|---|---
-|0d 2h 10min|-|0d 2h 10min


### Metrics Range

\ | Cyclomatic Complexity | Cognitive Complexity | Lines of code per file | Coverage | Comment density (%) | Duplication (%)
:---|:---:|:---:|:---:|:---:|:---:|:---:
Min | 3.0 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0
Max | 54.0 | 47.0 | 282.0 | 0.0 | 9.9 | 0.0

### Volume

Language|Number
---|---
Python|282
XML|1
Total|283


## Issues

### Issues count by severity and types

Type / Severity|INFO|MINOR|MAJOR|CRITICAL|BLOCKER
---|---|---|---|---|---
BUG|0|0|0|0|0
VULNERABILITY|0|2|0|4|5
CODE_SMELL|0|0|0|0|0


### Issues List

Name|Description|Type|Severity|Number
---|---|---|---|---
Secrets should not be hard-coded||VULNERABILITY|BLOCKER|1
Web servers should not bind to all network interfaces||VULNERABILITY|BLOCKER|4
CSRF protections should not be disabled||VULNERABILITY|CRITICAL|4
Clear-text protocols should not be used||VULNERABILITY|MINOR|2


## Security Hotspots

### Security hotspots count by category and priority

Category / Priority|LOW|MEDIUM|HIGH
---|---|---|---
LDAP Injection|0|0|0
Object Injection|0|0|0
Server-Side Request Forgery (SSRF)|0|0|0
XML External Entity (XXE)|0|0|0
Insecure Configuration|0|0|0
XPath Injection|0|0|0
Authentication|0|0|0
Weak Cryptography|0|0|0
Denial of Service (DoS)|0|0|0
Log Injection|0|0|0
Cross-Site Request Forgery (CSRF)|0|0|0
Open Redirect|0|0|0
Permission|0|0|0
SQL Injection|0|0|0
Encryption of Sensitive Data|0|0|0
Traceability|0|0|0
Buffer Overflow|0|0|0
File Manipulation|0|0|0
Code Injection (RCE)|0|0|0
Cross-Site Scripting (XSS)|0|0|0
Command Injection|0|0|0
Path Traversal Injection|0|0|0
HTTP Response Splitting|0|0|0
Others|0|0|0


### Security hotspots


