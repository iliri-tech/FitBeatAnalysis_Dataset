# Bellabeat Case Study: How Can a Wellness Technology Company Play It Smart?

**Author:** [Ilir Pajo]
**Date:** August 2026
**Tools used:** Python (pandas, matplotlib, seaborn)

---

## 📋 Summary

This case study is part of the Google Data Analytics certification and analyzes data from smart fitness devices (FitBit) to extract insights into user behavior, aimed at informing the marketing strategy for **Bellabeat App**.

The process follows the six standard phases of data analysis: **Ask → Prepare → Process → Analyze → Share → Act**.

---

## 1. Ask — Defining the Business Problem

### Context

Bellabeat is a women-focused health technology company, founded by Urška Sršen and Sando Mur in 2013. The company manufactures several smart wellness products (Leaf, Time, Spring, and the Bellabeat App), and aims to become a bigger player in the global smart device market.

Urška Sršen, co-founder and Chief Creative Officer, believes that analyzing fitness data from smart devices could reveal new growth opportunities for the company.

### Business Task

> Analyze smart fitness device (FitBit) usage data to identify trends in how consumers use their wellness devices, and use these insights to guide the marketing strategy for **Bellabeat App**.

### Key Questions

1. What are some trends in smart device usage?
2. How could these trends apply to Bellabeat customers?
3. How could these trends influence Bellabeat's marketing strategy?

### Stakeholders

- **Urška Sršen** — Co-founder & Chief Creative Officer (primary stakeholder)
- **Sando Mur** — Co-founder, mathematician, executive team member
- **Bellabeat Marketing Analytics Team**

---

## 2. Prepare — Data Source and Assessment

### Data Source

**FitBit Fitness Tracker Data** (CC0: Public Domain, available via Mobius on Kaggle) — contains personal fitness data from FitBit users who consented to sharing their data, including minute-level output for physical activity, heart rate, and sleep monitoring.

**Specific datasets used:**

- `dailyActivity_merged.csv` — 457 rows, 35 unique users

**Time period:** March 12, 2016 – April 9, 2016 (~29 days)

### ROCCC Data Assessment

| Criterion         | Rating         | Explanation                                                                                  |
| ----------------- | -------------- | -------------------------------------------------------------------------------------------- |
| **Reliable**      | ⚠️ Average     | Only 35 users — a relatively small sample not necessarily representative of the whole market |
| **Original**      | ⚠️ Third-party | Data was collected via Amazon Mechanical Turk, not directly from Bellabeat                   |
| **Comprehensive** | ⚠️ Partial     | Only 16 of 35 users have heart rate data; not all users log every day                        |
| **Current**       | ❌ Outdated    | Data is from 2016; smart device user behavior has evolved since then                         |
| **Cited**         | ✅ Citable     | Public source, CC0 licensed, available for verification                                      |

**Main limitation:** The small sample size (35 users) and the outdated time period (2016) are significant limitations that should be highlighted in any conclusion — findings should be treated as indicative, not definitive, for Bellabeat's entire customer base.

### Organization

The data was stored in a locally organized folder structure and imported into Python (pandas) for cleaning, analysis, and visualization.

---

## 3. Process — Data Cleaning

### Tools Chosen

**Python (pandas, matplotlib, seaborn)** was chosen as the primary tool due to its flexibility in handling complex transformations and creating repeatable visualizations.

### Documented Cleaning Steps

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Data import
daily_activity = pd.read_csv("dailyActivity_merged.csv")
```

**1. Converting the date type**
`ActivityDate` had been imported as text (`string`); it was converted to a proper date format:

```python
daily_activity['ActivityDate'] = pd.to_datetime(daily_activity['ActivityDate'], format='%m/%d/%Y')
```

**2. Checking for duplicate rows**

```python
print("Duplicate rows:", daily_activity.duplicated().sum())
```

✅ No duplicate rows found.

**3. Checking for null values**

```python
print(daily_activity.isnull().sum())
```

✅ No null values in any column (457/457 non-null across all columns).

**4. Identifying and removing "zero steps" days**

I found **61 instances** where `TotalSteps = 0`. Investigation showed that in these cases, the other columns (calories, active minutes) were also nearly zero — a clear indicator that **the device wasn't worn at all** that day, rather than the user actually being inactive.

```python
zero_steps = daily_activity[daily_activity['TotalSteps'] == 0]
print("Total zero-step observations:", len(zero_steps))
print("Users affected:", zero_steps['Id'].nunique())

# Cleaning decision: remove these observations to avoid skewing the analysis
daily_activity_clean = daily_activity[daily_activity['TotalSteps'] > 0].copy()
```

**Result:** 457 rows → **396 clean rows** (61 removed).

**5. Filtering users with few recorded days**

Some users had only 2-4 recorded days, which would skew cross-user comparisons (e.g., "top 10 most active"). A minimum threshold was set: **≥10 recorded days** to be included in user-level comparative analyses.

**6. Creating new calculated variables**

```python
# Total minutes with real activity (excluding sedentary minutes)
daily_activity_clean['minutes_with_activity'] = (
    daily_activity_clean['VeryActiveMinutes'] +
    daily_activity_clean['FairlyActiveMinutes'] +
    daily_activity_clean['LightlyActiveMinutes']
)

# Day of the week, for weekly pattern analysis
daily_activity_clean['DayOfWeek'] = daily_activity_clean.ActivityDate.dt.day_name()
```

### Final Verification

After cleaning, data integrity was confirmed through `describe()`, `dtypes`, and rechecking the number of unique users/days — ensuring the final dataset was ready for analysis without questionable values or gaps.

---

## 4. Analyze — Key Findings

### 4.1 Correlation Between Steps and Calories Burned

```python
correlation = daily_activity_clean[['TotalSteps', 'Calories']].corr()
# Result: r = 0.557
```

![Daily Steps vs Calories Burned](Images/Corralation(StepsVsCalories).png)

**Finding:** A moderate-to-strong positive correlation (r = 0.56) between step count and calories burned — more steps tend to be associated with more calories burned, as logically expected.

### 4.2 Correlation Between Active Minutes and Calories

![Minutes with Activity vs Calories](Images/MinutesWithAactivitiesVsCalories.png)

**Finding:**

- A clear positive relationship between active minutes and calories burned
- The intercept (~1,600-1,700 calories at 0 active minutes) accurately reflects **basal metabolic rate (BMR)** — the body burns calories even at rest
- Considerable variance around the regression line, indicating that other factors (individual BMR, sensor accuracy) also play a role

### 4.3 Logging Patterns by Day of the Week

![Frequency by Day of Week](Images/FrequencOfDailyUsage.png)

**Significant finding:**

| Day          | Logging Frequency |
| ------------ | ----------------- |
| Saturday     | 65 (highest)      |
| Friday       | 64                |
| Sunday       | 61                |
| Tuesday      | 60                |
| Monday       | 59                |
| Wednesday    | 45                |
| **Thursday** | **42 (lowest)**   |

Users log/wear the device **most consistently toward the end of the week** (Friday-Saturday), while engagement drops significantly **mid-week** (Wednesday-Thursday) — a decrease of ~35% compared to the most active days.

### 4.4 Average Steps and Active Minutes by Day of the Week

![Average Daily Steps by Day of Week](Images/AvhDailyStepsbyDaysofWeek.png)
![Average Active Minutes by Day of Week](Images/Active_minutesPerDay.png)

**Finding:** Average daily steps and average active minutes follow a very similar weekly shape — both dip on Tuesday, then climb again through Wednesday and Friday, peaking on Saturday. This confirms, at the activity-volume level, the same mid-week softening already observed in logging frequency: it isn't just that fewer people log on Tuesday, they're also moving less on the days they do log.

### 4.5 Comparison of Most vs. Least Active Users

![Top 10 vs Bottom 10 Users by Average Daily Steps](Images/ComparisonBetweenUsers.png)

By filtering for users with ≥10 recorded days, the most and least active users were identified (by average daily steps), revealing a considerable behavioral difference within the same dataset — the top 10 users average roughly 8,600 to over 17,000 steps/day, while the bottom 10 average only about 2,000 to 6,000 steps/day.

---

## 5. Share — Summary of Key Findings

1. **Engagement — both logging frequency and activity volume — drops mid-week (Tuesday-Thursday)** and peaks toward the weekend (Friday-Saturday), a consistent pattern across three independent metrics (logging frequency, average steps, and average active minutes).

2. **Calorie burn correlates positively, but not perfectly, with physical activity** (r ≈ 0.56 for steps, similar for active minutes) — baseline BMR plays an important role in total caloric expenditure, not just exercise.

3. **User behavior varies widely** — the most active users average over 17,000 steps/day while the least active average around 2,000, showing that Bellabeat's audience spans very different activity levels rather than a single "typical" user.

4. **Logging quality varies significantly across users** — 61 "zero steps" days show that not all users wear the device every day, and only 16/35 users have heart rate data, suggesting non-uniform use of the device's full features.

---

## 6. Act — Key Recommendations for Bellabeat App

### 🎯 Recommendation #1: Targeted Mid-Week Notifications

Since engagement drops significantly on Wednesday and Thursday, Bellabeat App should send **motivational push notifications specifically on these two days** (e.g., small daily challenges, gentle reminders) to bring users back into their routine and maintain consistent engagement throughout the week.

### 🎯 Recommendation #2: Segment Marketing by Activity Level

Since the gap between the most and least active users is so wide (roughly 2,000 vs. 17,000+ steps/day), a single one-size-fits-all message won't resonate with everyone. Bellabeat App should segment its messaging and goal-setting features — offering achievable, walking-focused goals for low-activity users while offering performance-oriented challenges for already-active users — so the app feels relevant across the full range of real-world activity levels, in line with Bellabeat's mission of holistic wellness for women.

### 🎯 Recommendation #3: Education on BMR and Calorie Burning

Since the correlation between activity and calories isn't perfect (r ≈ 0.56), the App could include educational features that help users understand that total caloric expenditure also includes basal metabolism, not just exercise — increasing the App's perceived value as a health education tool, not just a "step counter."

---

## 📁 Project Structure

```
portfolio/
├── README.md              # This document (full case study)
├── bellabeat_analysis.py  # Full Python analysis script
└── images/
    ├── steps_vs_calories.png
    ├── active_minutes_vs_calories.png
    ├── freq_by_day_of_week.png
    ├── avg_daily_steps_by_day.png
    ├── avg_active_minutes_by_day.png
    └── top_vs_bottom_users.png
```

## ⚠️ Study Limitations

- The small sample size (35 users) limits generalization to Bellabeat's entire customer base
- The data is from 2016 — actual consumer behaviors may have changed
- Only 16/35 users have complete heart rate data
- No demographic data (age, gender, location) for deeper segmentation
- It is strongly recommended to combine these findings with current, direct data from Bellabeat users for further verification and deeper analysis

---

_This case study was created as part of the Google Data Analytics certification, following the Ask-Prepare-Process-Analyze-Share-Act process._
