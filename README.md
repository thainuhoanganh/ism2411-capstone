#  IT Help Desk Tickets Analysis — ISM2411 Capstone
Video Walkthrough: [Watch on YouTube](https://youtu.be/ES33fVqWggs?is=L2B8EHlzkxkW7s7C)

## Project Overview
This project analyzes 5,000 support tickets from an IT services company (`capstone_it_helpdesk.csv`) to identify seasonal workload spikes, financial losses from missed Service Level Agreement (SLA) deadlines, and the relationship between ticket priority, resolution speed, and customer satisfaction.

## Data Cleaning Summary
Before analysis, the raw dataset was cleaned in `capstone_anh.py`:
- Standardization & Deduplication: Standardized column names to snake_case, trimmed whitespace/capitalization, fixed category misspellings (`Netwrok` -> `Network`, `Hard Ware` -> `Hardware`), and removed duplicate ticket records.
- Data Types & Outliers: Parsed `opened_date` to datetime (dropping rows with missing dates), converted `billed_amount` to numeric values while retaining negative SLA deadline credits, filled missing `channel` values with `'Unknown'`, and removed invalid `9999.0` placeholder hours in `resolution_hours`.

## Key Findings & Visualizations

### 1. Fall Workload Surge Driven by Infrastructure & Software Issues
Question: What unusual trend occurred during the fall months, and which ticket category drove this spike?

![Monthly IT Help Desk Ticket Volume](charts/q1_monthly_volume.png)

- Finding: Ticket volume surged sharply in early fall, peaking at 559 tickets in September and 506 in October (compared to 338–422 tickets per month outside of fall). During the September–November fall period, volume was driven primarily by Network (301 tickets), Software (242 tickets), and Hardware (230 tickets) issues.
- Recommendation: Schedule temporary Tier-1 and Tier-2 technician overflow shifts ahead of September and prepare proactive maintenance checks for network and software systems before Q3 ends.

---

### 2. Negative SLA Credit Losses Concentrated in Critical & High Priorities
Question: Which priority levels, ticket categories, and client segments generate the highest rate of negative SLA credits that may indicate potential exploitation of high-priority designations, and what corrective measures can the organization take?

![Negative SLA Credit Rate by Ticket Category](charts/q2_sla_credit_by_category.png)

- Finding: Missed SLA deadlines resulted in $110,213.52 in negative SLA credits, occurring exclusively in Critical (83.89%) and High (52.47%) priority tickets. Complex categories suffered the highest credit rates—led by Security (67.48%) and Network (36.65%)—while credit rates remained consistent across client sizes (Small: 15.36%, Enterprise: 14.49%, Medium: 14.26%), showing that strict 4-to-8-hour deadlines on complex tickets are routinely breached rather than isolated to one client tier.
- Recommendation: Require supervisor approval before assigning `Critical` or `High` priority tags to non-outage tickets, and renegotiate SLA windows for complex `Security` investigations from 4 hours to a tiered response-and-resolution structure.

---

### 3. Higher Priority Tickets Have Slower Resolution Times and Lower Satisfaction
Question: If a ticket is given a higher priority level, does this actually result in faster resolution times and greater customer satisfaction?

![Average Customer Satisfaction Score by Priority Level](charts/q3_satisfaction_by_priority.png)

- Finding: Contrary to expectations, higher-priority tickets took significantly longer to resolve—averaging 21.79 hours for Critical and 16.22 hours for High, compared to 10.71 hours for Medium and 5.99 hours for Low. Consequently, average customer satisfaction dropped steadily as priority increased, falling from 4.43/5 for Low to 3.72/5 for Critical.
- Recommendation: Implement automated triage routing and dedicated escalation specialists for `Critical` and `High` tickets, paired with proactive status updates every 2 hours to prevent customer frustration during complex fixes.

## How to Run
1. Clone this repository and ensure Python 3 with `pandas`, `matplotlib`, and `seaborn` installed.
2. Place `capstone_it_helpdesk.csv` inside the `data/` folder.
3. Run the analysis script from the project root:
   ```bash
   python3 capstone_anh.py
   ```

## AI Disclosure
I used Gemini to verify English pronunciation, improve the conciseness and grammar of my video presentation script, and review my README structure against the capstone rubric. All data cleaning, Python programming, statistical analysis, and visualizations were written and verified independently by me.
