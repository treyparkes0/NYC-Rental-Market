# Class rubric

This is the assignment overview for the Hofstra web-scraping final project. It is the grading standard for the NYC and New Jersey rental project. The folder name remains NYC Rental Market Intelligence.

The overview does not split "Project Content and Analysis" into smaller point rows. The build plan in [PROJECT_PLAN.md](PROJECT_PLAN.md) follows this text.

Filenames for this student use the last name Parkes:

- `FinalProject_Parkes.zip`
- `Report_Parkes.pdf`
- `Presentation_Parkes.pdf`

## Overview

In this project, you will work individually to collect and analyze data by scraping one or more websites. You are encouraged to use methods such as visualization, statistical analysis, data mining, or text mining to uncover meaningful insights. Bonus points will be awarded to students who frame their project around solving a real or hypothetical business problem.

This is your opportunity to demonstrate your ability to collect real-world data, process and analyze it, and communicate your findings effectively.

## Project objective

Your goal is to use scraped web data to tell a compelling story or answer a meaningful question. You may:

- Take a hypothesis-driven approach to test assumptions,
- Use exploratory analysis to find patterns, or
- Solve a business-focused problem with real-world value.

Projects that communicate clear, insightful narratives aligned with practical applications will be especially rewarded.

## Project steps and requirements

### 1. Dataset collection with web scraping

- Choose a website (or multiple) and collect data using web scraping techniques. Your scraping must be done via Python in a Jupyter Notebook.
- If you need help identifying a data source, reach out early.

### 2. Data preprocessing

- If needed, clean and prepare your data for analysis.
- Use appropriate tools (Python preferred, but you can use other tools like R and Excel).

### 3. Data analysis

- Conduct your analysis using techniques of your choice (visualization, statistical analysis, data mining/text mining).
- Again, use appropriate tools (Python preferred, but you can use other tools like R and Excel).

### 4. Report preparation

- Submit a report that explains your project clearly and professionally. The report should summarize the problem or question you are addressing, the data source(s) and scraping process, how you cleaned and prepared the data, your analysis methods, and key findings or insights.
- Format: ~2,500 words, double-spaced, 12-point Times New Roman font.

### 5. Presentation preparation

- Prepare a presentation based on your report, limited to 7 minutes, which will be followed by an additional 3 minutes for Q&A.
- The presentation should include up to eight PowerPoint slides, saved as a PDF.
- The first slide should include the project title and your name.

## Deliverables

- Project files: a ZIP folder containing the Jupyter Notebook and any supporting code or data files, named `FinalProject_<LastName>.zip`
- Report: named `Report_<LastName>.pdf`
- Presentation slides: named `Presentation_<LastName>.pdf`

## Assessment and grading

- Project Content and Analysis: 75%
- Presentation: 25%
- Late penalty: submissions are subject to a 4% deduction per hour past the due date.
- Academic integrity: plagiarism in any form will be treated as academic misconduct. Review the "Policy on Academic Honesty" in the course outline.

## How this project meets the rubric

| Rubric item | Where it will be satisfied |
|---|---|
| Individual work | Trey Parkes. The notebook and report describe work you can explain |
| Python scraping in Jupyter | Tier 3 notebook, using the class `urllib` and BeautifulSoup sequence. The notebook shows the URL, headers, delay, parse, and page loop |
| Preprocessing | Tier 4 cleaning notebook, with missing values kept separate from false. Missing square feet stay missing |
| Analysis | Tier 5 notebooks, chosen after the sample size and fields are known. Charts and tests run in the notebooks |
| Business problem, bonus criterion | A young professional who works in Manhattan is choosing where to rent across the five NYC boroughs and nearby New Jersey. The market sample covers median rent, one-bedrooms, two-bedrooms, budget tiers, and rent per bedroom. Rent per square foot uses only rows whose own HTML page prints rent and square feet. Staten Island stays in the question. On December 9, 2026, `https://www.nybits.com/search/staten_island-rentals.html` returned HTTP 404, so NYBits contributed zero Staten Island rows. Nassau and Suffolk are out of scope |
| Report | Export `Report_Parkes.pdf`. In the PDF, confirm about 2,500 words, 12-point Times New Roman, and double spacing. The text comes from actual results |
| Presentation | Export `Presentation_Parkes.pdf`. At most 8 slides. Slide 1 has the project title and the name Trey Parkes |
| ZIP | `FinalProject_Parkes.zip` includes the notebooks, `src/`, raw scraped CSVs, supplemental files, and the cleaned table |

## Export checklist

- Report PDF: `Report_Parkes.pdf`, about 2,500 words, 12-point Times New Roman, double-spaced.
- Slide PDF: `Presentation_Parkes.pdf`, at most 8 slides, title and Trey Parkes on slide 1.
- Project ZIP: `FinalProject_Parkes.zip`, with the notebooks, code, and the supporting data files named above.
