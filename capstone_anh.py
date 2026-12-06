'''
ISM2411 Capstone — IT Help Desk Tickets Analysis
Author: Nu Hoang Anh Thai
Date: 12/6/2026

M13 Data Quality Inspection:
1. Column names contain spaces and uppercase letters (e.g., 'Ticket ID', 'Opened Date')
2. 'opened_date' has 27 missing values and is stored as text (may include invalid dates/TBD)
3. 'billed_amount' is stored as text with '$' and ',' symbols, and contains negative values (refunds/credits)
4. 'channel' (text column) is missing 120 values; 'satisfaction' (numeric column) is missing 702 values
5. 'category' contains inconsistent capitalization, extra spaces, and two misspellings: 'Netwrok' and 'Hard Ware'
6. Duplicate rows exist (5,000 total rows vs. max Ticket ID 54960 starting at 50001)
7. 'resolution_hours' contains an impossible placeholder value of 9999.0

Business Questions:
1.What unusual trend occurred during the fall months, and which ticket category drove this spike?

2. Which priority levels, ticket categories, and client segments generate the highest rate of negative SLA credits
that may indicate potential exploitation of high-priority designations and what corrective measures can the organization take?

3. If a ticket is given a higher priority level, does this actually result in faster resolution times and greater customer satisfaction?


AI Disclosure:
Used Gemini to look up pandas data cleaning syntax, matplotlib/seaborn charting syntax, and verify code structure; all business questions, data interpretations, and recommendations are my own
'''


import pandas as pd 
import matplotlib.pyplot as plt
import seaborn as sns 

# ── 1. LOAD & INSPECT ─────────────────────────────────────────
DATA_FILE = 'data/capstone_it_helpdesk.csv'
df = pd.read_csv(DATA_FILE)
print('Raw shape:', df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN DATA ─────────────────────────────────────────────
# Document every decision with a comment explaining WHY.
# Standardize column names
df.columns = [c.strip().lower().replace(' ' , '_') for c in df.columns]

# Remove duplicate rows
# Reason: duplicate ticket entries inflate ticket counts and distort revenue totals
df = df.drop_duplicates()

# Parse opened_date — coerce bad dates/TBD to NaT
df['opened_date'] = pd.to_datetime(df['opened_date'], errors='coerce')

# Drop rows missing essential identifiers
# Reason: cannot attribute tickets or analyze monthly trends without an opened date
df = df.dropna(subset=['opened_date'])

# Fix billed_amount: strip "$" and ",", convert to float
# Reason: retain negative billed_amount values because they represent valid SLA deadline credits needed for Q2 analysis
df['billed_amount'] = df['billed_amount'].str.replace('$', '', regex=False)
df['billed_amount'] = df['billed_amount'].str.replace(',', '', regex=False).astype(float)


# Standardize categorical columns and fix misspellings
for col in ['category', 'priority', 'channel', 'client_size']:
    df[col] = df[col].str.strip().str.title()

df['category'] = df['category'].replace({
    'Netwrok': 'Network',
    'Hard Ware': 'Hardware',
})

# Handle missing values
# Reason: fill missing text channel with 'Unknown' to keep records; leave numeric satisfaction as NaN so averages aren't skewed
df['channel'] = df['channel'].fillna('Unknown')

# Remove placeholder outliers in resolution_hours
# Reason: 9999.0 is a system entry placeholder, not actual resolution time
df = df[df['resolution_hours'] < 9999]

print("Cleaned shape:", df.shape)
print(df.isnull().sum())


# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df['month'] = df['opened_date'].dt.month
df['quarter'] = df['opened_date'].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ────────────────────────────────────────
print('\nDescriptive stats (clean):')
print(df.describe())
print('\nTotal billed revenue by category:')
print(df.groupby('category')['billed_amount'].sum().sort_values(ascending = False))


# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────────
# What unusual trend occurred during the fall months, and which ticket category drove this spike?

q1_monthly = df.groupby('month')['ticket_id'].count()
print('\nQ1 - Monthly Ticket Volume:')
print(q1_monthly)

# Check category breakdown during Fall months (September, October, November)
fall_df = df[df['month'].isin([9, 10, 11])]
q1_fall_cat = fall_df.groupby('category')['ticket_id'].count().sort_values(ascending=False)
print('\nQ1 - Ticket Volume by Category in Fall (Sep-Nov):')
print(q1_fall_cat)

plt.figure(figsize=(9, 5))
sns.lineplot(x=q1_monthly.index, y=q1_monthly.values, marker='o')
plt.title('Monthly IT Help Desk Ticket Volume')
plt.xlabel('Month')
plt.ylabel('Number of Tickets')
plt.xticks(range(1, 13))
plt.tight_layout()
plt.savefig('charts/q1_monthly_volume.png', dpi=150, bbox_inches='tight')
plt.show()
# Ticket volume spiked sharply in early fall, peaking at 559 tickets in September and 506 in October (compared to 338–422 in non-fall months),
# driven primarily by Network (301 tickets),Software (242), and Hardware (230) issues during September–November


# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────────
# Which priority levels, ticket categories, and client segments generate the highest rate of negative SLA credits
# that may indicate potential exploitation of high-priority designations and what corrective measures can the organization take?

sla_credits = df[df['billed_amount'] < 0]

print('\nQ2 - Total SLA Credit Loss ($):')
print(sla_credits["billed_amount"].sum())

print('\nQ2 - SLA Credit Rate (%) by Priority:')
q2_priority = (sla_credits.groupby('priority')['ticket_id'].count() / df.groupby('priority')['ticket_id'].count() * 100).sort_values(ascending=False)
print(q2_priority)

print('\nQ2 - SLA Credit Rate (%) by Category:')
q2_category = (sla_credits.groupby('category')['ticket_id'].count() / df.groupby('category')['ticket_id'].count() * 100).sort_values(ascending=False)
print(q2_category)

print('\nQ2 - SLA Credit Rate (%) by Client Size:')
q2_client = (sla_credits.groupby('client_size')['ticket_id'].count() / df.groupby('client_size')['ticket_id'].count() * 100).sort_values(ascending=False)
print(q2_client)

plt.figure(figsize=(10, 5))
sns.barplot(x=q2_category.index, y=q2_category.values)
plt.title('Negative SLA Credit Rate (%) by Ticket Category')
plt.xlabel('Ticket Category')
plt.ylabel('SLA Credit Rate (%)')
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig('charts/q2_sla_credit_by_category.png', dpi=150, bbox_inches='tight')
plt.show()
# Negative SLA credits cost the company $110,213.52 total, concentrated exclusively in Critical (83.89%) and High (52.47%) priority tickets—especially in Security (67.48%) and Network (36.65%) categories 
# across all client sizes (~14.3%–15.4%) — indicating that strict 4-to-8-hour SLA thresholds on complex tickets are routinely missed and should be mitigated through stricter priority approval rules and adjusted SLA windows


# ── 7. BUSINESS QUESTION 3────────────────────────────────────────
# If a ticket is given a higher priority level, does this actually result in faster resolution times and greater customer satisfaction?

q3_resolution = df.groupby('priority')['resolution_hours'].mean().sort_values(ascending=False)
q3_satisfaction = df.groupby('priority')['satisfaction'].mean().sort_values(ascending=False)

print('\nQ3 - Average Resolution Hours by Priority:')
print(q3_resolution)
print('\nQ3 - Average Satisfaction Score by Priority:')
print(q3_satisfaction)

plt.figure(figsize=(8, 5))
sns.barplot(x=q3_satisfaction.index, y=q3_satisfaction.values)
plt.title('Average Customer Satisfaction Score by Priority Level')
plt.xlabel('Priority Level')
plt.ylabel('Average Satisfaction Score (1-5)')
plt.ylim(0, 5)
plt.tight_layout()
plt.savefig('charts/q3_satisfaction_by_priority.png', dpi=150, bbox_inches='tight')
plt.show()
# Higher priority tickets actually experience the slowest average resolution times—21.79 hours for Critical and 16.22 hours for High vs. 5.99 hours for Low—which directly reduces average customer satisfaction from 4.43 (Low) down to 3.72 (Critical)


# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv('data/cleaned_capstone.csv', index=False)
print('\nCapstone complete. Clean data saved to data/cleaned_capstone.csv')