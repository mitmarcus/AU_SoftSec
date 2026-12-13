# Software Security: Course Materials

Instructor: Dr. Abhishek Vaish · Autumn 2026 · 11 weeks, 5 units

This folder holds every teaching file for the course: the master slides for each unit, the exercises and labs, and the reading material, arranged in the order of the course plan. Each unit folder follows the same layout:

- **Lectures**: master slide decks (PowerPoint) or lecture notes (PDF)
- **Exercises / Labs and Demos / Case Studies**: what students do in class or hand in
- **Reading Material**: handouts and study references

Zip files are kept as they were given to students. What is inside each one is listed below.

```
Software Security/
├── README.md
├── 00 Course Admin/
│   ├── Course Plan - Lesson Plan.pdf
│   ├── Course Catalogue Description.pdf
│   └── Exam and Grading (version sent to students).docx
├── Unit 1 - Introduction to Software Security/
├── Unit 2 - Vulnerabilities and Attacks/
├── Unit 3 - Secure Coding and Implementation/
├── Unit 4 - Secure Architecture and Component Integration/
└── Unit 5 - Security Testing and Continuous Validation/
```

---

## 00 Course Admin

| File | What it is |
|---|---|
| `Course Plan - Lesson Plan.pdf` | Unit-by-unit lesson plan: weeks, descriptions, learning objectives, tables of contents and exercises for Units 1–5. |
| `Course Catalogue Description.pdf` | The official course catalogue entry (general aims, learning objectives). |
| `Exam and Grading (version sent to students).docx` | Exam form and grading rubric as sent to students: individual oral exam (20 min preparation + 20 min exam), one drawn question out of 15 (three per unit), 7-point scale, the two assignment reports count towards one overall grade. |

---

## Unit 1: Introduction to Software Security (Weeks 1–3)

Security and adversarial thinking, defects vs vulnerabilities, security requirements, security as a constraint-satisfaction problem, design principles, SSDLC and DevSecOps.

| Folder | File | Content |
|---|---|---|
| Lectures | `L1 - Core Security Thinking to Security Requirements.pdf` | Lecture 1: adversarial view of a normal design, "is every defect a vulnerability?", turning security thinking into requirements. (1.1–1.3) |
| Lectures | `L2 - Security Design Principles - Why Security Fails.pdf` | Lecture 2 (31.08.2026): CIA triad, security as constraint satisfaction, security design principles. (1.4–1.5) |
| Lectures | `L3 - SSDLC and DevSecOps.pdf` | Lecture 3: why security must start early, SSDLC and DevSecOps. (1.6–1.7) |
| Exercises | `Exercise 1 - Software Defect vs Security Vulnerability.pdf` | Classify issues (e.g. railway reservation double booking) as defect, quality, reliability, safety, security or other. |
| Exercises | `Exercise 2 - Why Does Security Fail (Incidents).pdf` | Analyse real breaches (Uber, Target, Equifax, Capital One, TalkTalk, Ashley Madison, TJX, British Airways, Codecov) for why security failed. |

## Unit 2: Vulnerabilities and Attacks (Weeks 4–5)

From weakness to vulnerability (week 4) and from vulnerability to attack (week 5): anatomy and root causes of vulnerabilities, CWE / CAPEC / CVE / CVSS, common vulnerability families.

| Folder | File | Content |
|---|---|---|
| Lectures | `Software Vulnerabilities.pdf` | Spectrum of vulnerabilities, bug vs vulnerability, root causes (drone altitude example). |
| Lectures | `Analyzing Software Vulnerabilities (ADFMS code review).pdf` | Attack surface and worked code-review examples from the drone system (e.g. CWE-798 hard-coded credentials, plain-text passwords). |
| Exercises | `ADFMS Secure Code Review Lab.zip` | Autonomous Drone Fleet Management System v1.0 (C++): `ADFMS.cpp`, split source, line-numbered PDF, Windows binary, `REVIEW_TEMPLATE.md`. Find at least five vulnerabilities. |
| Exercises | `ADFMS Vulnerabilities - Traceability Matrix.zip` | Security traceability matrix (.xlsx) and line-numbered code listing for the ADFMS vulnerability analysis and classification. |
| Exercises | `Threat Modeling to DevSecOps Pipeline - Form Exercise.pdf` | Group form exercise (60–90 min) on a University Online Examination System: assets, threats, controls, pipeline. |
| Exercises | `Assignment 3 - SQL Injection and Stored XSS (Flask app).zip` | Intentionally vulnerable Flask app (login + bulletin board) with Dockerfile and devcontainer. Exploit CWE-89 and CWE-79, then state the fix. |
| Reading Material | `CWE Vulnerabilities - Student Reading Material.pdf` | Ten common CWEs analysed with one six-part method: name, characterisation, code, assumption violated, underlying factor, exploitability. |

## Unit 3: Secure Coding and Implementation (Weeks 7–8)

How languages, type systems, memory models and runtimes shape security: memory safety, input and data handling, concurrency, and secure coding in Agentic AI.

| Folder | File | Content |
|---|---|---|
| Lectures | `Secure Coding Across Languages.pptx` | C++, Java, Python and Rust compared: memory models, static vs dynamic typing, runtime checks, unsafe deserialisation, Rust `unsafe`. (3.1–3.4) |
| Lectures | `Agentic AI Systems and the Injection Problem.pptx` | Agents as LLMs in a loop, an agentic SOC triage defender, the prompt-injection problem, experiments and demo. (3.5, group activity) |
| Exercises | `SRRS - Comparison of Languages (Python, Java, C++, Rust).zip` | Secure Railway Reservation System handover package: one service in four languages, specification, requirements, trust boundaries, test cases, report template. Build, break, analyse, compare, fix, retest, report. |
| Reading Material | `Secure Coding Across Languages - Study Reference.pdf` | 18-page study reference for Unit 3: who is responsible for security (programmer, compiler, runtime) in each language. |
| Reading Material | `Unsafe Deserialization Illustration (Java).docx` | Step-by-step example of a serialised session cookie tampered to gain admin. |

## Unit 4: Secure Architecture and Component Integration (Week 9)

Secure components and interfaces, interface vulnerabilities, secure integration, trust boundaries and control placement.

| Folder | File | Content |
|---|---|---|
| Lectures | `Case Study 1 - Components, Interfaces and Integration (CVE-2022-22947).pptx` | Spring Cloud Gateway: an exposed management interface, the four weaknesses behind CVE-2022-22947, and fixes in code (validate input, minimise exposure, fail safely, log). (4.1–4.2) |
| Lectures | `Case Study 2 - Integration (secure parts, insecure system).pptx` | Three components that each pass review but together can be taken over. Six secure-integration rules: zero trust, validate at the boundary, least privilege, isolation, failure containment, vet dependencies. (4.3–4.4) |
| Case Studies | `ClickFix Cache Smuggling - Trust Boundary Case Study.pdf` | October 2026 ClickFix campaign: trust boundaries TB1–TB5, CWE classification of design weaknesses, and class-level fixes. (4.4–4.5) |

The Unit 4 exercise in the course plan (CVE-2022-22947 simulated in a Python Booking Service) uses the same Booking Service as Unit 5; see `Unit 5/Labs and Demos/Part 1`.

## Unit 5: Security Testing and Continuous Validation (Weeks 10–11)

SAST, DAST, SCA, IAST and fuzzing; shift-left; security testing in CI/CD; security gates.

| Folder | File | Content |
|---|---|---|
| Lectures | `Unit 5 - Security Testing.pptx` | Shift left, the five techniques on one demo app, comparing them, interpreting results, bridge to CI/CD. (5.1–5.3) |
| Labs and Demos | `Part 1 - Booking Service Demo (SAST, SCA, Fuzzing, DAST, IAST).zip` | Deliberately vulnerable Flask service with four planted bugs (`eval()` in routes.py, old `requests` CVE, parser crash, unauthenticated admin endpoint) plus fuzz scripts. |
| Labs and Demos | `Part 1 - Demo Commands (copy-paste).md` | Commands in lecture order: setup, Bandit, pip-audit, fuzzing, DAST with curl. |
| Labs and Demos | `Part 2 - Booking Service with Security Gate (CI-CD).zip` | Same service plus `gate.py` and a GitHub Actions workflow (`.github/workflows/security.yml`). (5.3–5.4) |
| Labs and Demos | `Part 2 - GitHub Actions Lab Manual.pdf` | Step-by-step lab: build the pipeline on GitHub, make it a required gate, and write a Security Findings Report. |
| Labs and Demos | `Fuzzing Exercise - Xpdf CVE-2019-13288 (AFL++).zip` | Fuzz Xpdf 3.02 with AFL++ to reproduce CVE-2019-13288 (uncontrolled recursion, CWE-674): Readme, Dockerfile, screenshots, example solution. (5.5) |
| Reading Material | `Security Testing Analysis Report.pdf` | Companion report: each technique as test case, result and analysis on the Booking Service. |

---

## Notes on how files were organised

- **Duplicates removed:** the CWE reading material, the Unit 5 deck and the Xpdf fuzzing zip were each uploaded twice as identical files; one copy of each is kept.
- **Renamed:** files were given readable names (web-encoded names such as `%20` and "- Copy" were cleaned up). Contents are unchanged.
- **Unit 1 and Unit 2 lectures** exist only as PDFs; no PowerPoint masters for those units were among the files.
- **Placement judgement calls:** the Flask SQLi/XSS assignment (dated late September) is placed in Unit 2, week 5 "From Vulnerabilities to Attacks"; the ClickFix case study is placed in Unit 4 for its trust-boundary analysis; the SRRS package is placed in Unit 3 as the cross-language comparison exercise.
