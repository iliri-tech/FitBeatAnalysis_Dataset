import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt 
import seaborn as sns 


#Import dailyActivity 

daily_activity = pd.read_csv("dailyActivity_merged.csv")

#print the structure 

print(daily_activity.shape)
print(daily_activity.head())
print(daily_activity.info())

#Lets see how unique users have 
print("unique users")
print(daily_activity['Id'].nunique())
print(daily_activity['ActivityDate'].min(), daily_activity['ActivityDate'].max())

#Convert ActivityDate from strg in date format
daily_activity['ActivityDate'] = pd.to_datetime(daily_activity['ActivityDate'], format='%m/%d/%Y')

print(daily_activity['ActivityDate'].head(10))
print(daily_activity['ActivityDate'].dtype)

#controle for duplicated rows and for value 0 on TotalSteps column
print("Duplicate rows:", daily_activity.duplicated().sum())
print("Days with 0 steps:", (daily_activity['TotalSteps']== 0 ).sum())

print(daily_activity.columns.tolist())
print(daily_activity.describe())
print(daily_activity.isnull().sum())

#how days had used eatch user
days_per_user = daily_activity.groupby('Id')['ActivityDate'].nunique()
print(days_per_user)
print(days_per_user.describe())
print("Users with fewer than 10 days:")
print(days_per_user[days_per_user < 10])

#how many users we have with 0 steps
#how many 0 step days has eatch users 

zero_steps = daily_activity[daily_activity['TotalSteps']== 0 ]

print("Total zero-step observation: ", len(zero_steps))
print("Users affected:", zero_steps['Id'].nunique())

print("\nZero-step observations per user:")
print(
    zero_steps.groupby('Id')
    .size()
    .sort_values(ascending=False)
)

#data quality investigation 
#if total_steps is 0 how does it efect other columns 
print(zero_steps.shape)

print(
    zero_steps[
        ['TotalSteps',
         'TotalDistance',
         'VeryActiveMinutes',
         'FairlyActiveMinutes',
         'LightlyActiveMinutes',
         'SedentaryMinutes',
         'Calories']
    ].describe()
)

zero_steps[zero_steps['FairlyActiveMinutes'] > 0][
    ['Id',
     'ActivityDate',
     'TotalSteps',
     'TotalDistance',
     'VeryActiveMinutes',
     'FairlyActiveMinutes',
     'LightlyActiveMinutes',
     'SedentaryMinutes',
     'Calories']
]

print("Fairly active:", (zero_steps['FairlyActiveMinutes'] > 0).sum())
print("Very active:", (zero_steps['VeryActiveMinutes'] > 0).sum())
#By the investigation it is shown that we have 61 cases when the tracker hasn't been used so we need to remove this observation to not efect our analysis.

daily_activity_clean = daily_activity[daily_activity['TotalSteps']> 0].copy()

print("Original rows:", len(daily_activity))
print("Clean rows:", len(daily_activity_clean))
print("Removed Rows",len(daily_activity)-len(daily_activity_clean))

print(daily_activity_clean['TotalSteps'].describe())

#Until now we have analyze only days .Now we will analyze users 


user_activity = (
    daily_activity_clean
    .groupby('Id')
    .agg(
        avg_steps=('TotalSteps', 'mean'),
        avg_distance=('TotalDistance','mean'),
        avg_calories=('Calories','mean'),
        avg_sedentary_minutes=('SedentaryMinutes', 'mean'),
        avg_very_active_minutes=('VeryActiveMinutes', 'mean'),
        avg_fairly_active_minutes=('FairlyActiveMinutes', 'mean'),
        avg_lightly_active_minutes=('LightlyActiveMinutes', 'mean'),
        days_recorded=('ActivityDate', 'nunique')
    )
    .reset_index()
)

print(user_activity.head())
#wich users are more active .


top_active = (
    user_activity
    .sort_values('avg_steps', ascending=False)
    .head(10)
)
print(top_active[['Id','avg_steps','days_recorded']])

#wich users are least  active .

least_active = (
    user_activity
    .sort_values('avg_steps')
    .head(10)
)
print(least_active[['Id','avg_steps','days_recorded']])


#We are going to create a plot to compare the top 10 leas activ users with top 10 active users 

# Select Top 10 and Least 10 users
top_10 = (
    user_activity
    .sort_values('avg_steps', ascending=False)
    .head(10)
    .copy()
)

least_10 = (
    user_activity
    .sort_values('avg_steps')
    .head(10)
    .copy()
)

# Add group
top_10['Group'] = 'Top 10 Active'
least_10['Group'] = 'Least 10 Active'

# Combine
comparison = pd.concat([top_10, least_10])

# Convert User ID to categorical/string
comparison['Id'] = comparison['Id'].astype(str)

# Sort for visualization
comparison = comparison.sort_values('avg_steps')

# Plot
plt.figure(figsize=(12, 9))

sns.barplot(
    data=comparison,
    x='avg_steps',
    y='Id',
    hue='Group',
    dodge=False,
    palette={
        'Top 10 Active': 'green',
        'Least 10 Active': 'red'
    }
)

plt.title('Top 10 vs Least 10 Users by Average Daily Steps', fontsize=16)
plt.xlabel('Average Daily Steps', fontsize=12)
plt.ylabel('User ID', fontsize=12)

plt.legend(title='User Group')

plt.tight_layout()
plt.show()

#as we can see there are users that have 2-4 days observation witch efects our analyze.


user_activity_10days = user_activity[
    user_activity['days_recorded'] >= 10
].copy()

print("Number of users:", len(user_activity_10days))
print(user_activity_10days[['Id', 'avg_steps', 'days_recorded']])


#"Among users with at least 10 valid recorded days, these users had the highest/lowest average daily steps."
top_10 = (
    user_activity_10days
    .sort_values('avg_steps', ascending=False)
    .head(10)
    .copy()
)

least_10 = (
    user_activity_10days
    .sort_values('avg_steps')
    .head(10)
    .copy()
)

print("TOP 10")
print(top_10[['Id', 'avg_steps', 'days_recorded']])

print("\nLEAST 10")
print(least_10[['Id', 'avg_steps', 'days_recorded']])


#Cleand Plot

top_10 = (
    user_activity_10days
    .sort_values('avg_steps', ascending=False)
    .head(10)
    .copy()
)

least_10 = (
    user_activity_10days
    .sort_values('avg_steps')
    .head(10)
    .copy()
)
# Add group
top_10['Group'] = 'Top 10 Active'
least_10['Group'] = 'Least 10 Active'

# Combine
comparison = pd.concat([top_10, least_10])

# Convert User ID to categorical/string
comparison['Id'] = comparison['Id'].astype(str)

# Sort for visualization
comparison = comparison.sort_values('avg_steps')

# Plot
plt.figure(figsize=(12, 9))

sns.barplot(
    data=comparison,
    x='avg_steps',
    y='Id',
    hue='Group',
    dodge=False,
    palette={
        'Top 10 Active': 'green',
        'Least 10 Active': 'red'
    }
)

plt.title(
    'Top 10 vs Bottom 10 Users by Average Daily Steps\n'
    '(Users with ≥10 Recorded Days)',
    fontsize=16
)
plt.xlabel('Average Daily Steps', fontsize=12)
plt.ylabel('User ID', fontsize=12)

plt.legend(title='User Group')

plt.tight_layout()
plt.show()



#Correlation between total steps  and calories.

correlation  =  daily_activity_clean[
    ['TotalSteps','Calories']
].corr()

print(correlation)

#as we can see correlation = 0.557377 witch means the days with more steps has a posibility to burn more calories .

#scatterplot 

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=daily_activity_clean,
    x='TotalSteps',
    y='Calories',
    alpha=0.6
)
plt.title('Daily Steps vs Calories Burned')
plt.xlabel('Total Steps')
plt.ylabel('Calories Burned')

plt.tight_layout()
plt.show()

#linearRegression 

plt.figure(figsize=(10, 6))

sns.regplot(
    data=daily_activity_clean,
    x='TotalSteps',
    y='Calories',
    scatter_kws={'alpha': 0.5},
    line_kws={'color': 'red'}
)
plt.title('Daily Steps vs Calories Burned')
plt.xlabel('Total Steps')
plt.ylabel('Calories Burned')

plt.tight_layout()
plt.show()

#We are calculating the total active minutes

daily_activity_clean['total_activ_minutes']= daily_activity_clean['VeryActiveMinutes']+daily_activity_clean['SedentaryMinutes']+daily_activity_clean['FairlyActiveMinutes']+daily_activity_clean['LightlyActiveMinutes']

daily_activity_clean

daily_activity_clean['minutes_with_activity']= daily_activity_clean['total_activ_minutes']-daily_activity_clean['SedentaryMinutes']

daily_activity_clean


# we need to see the correlation between the activ minutes with calories 


correlation  =  daily_activity_clean[
    ['minutes_with_activity','Calories']
].corr()

print(correlation)

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=daily_activity_clean,
    x='minutes_with_activity',
    y='Calories',
    alpha=0.6
)
plt.title('Minutes with activities vs Calories Burned')
plt.xlabel('Minutes with activities')
plt.ylabel('Calories Burned')

plt.tight_layout()
plt.show()

#Linear Regresion 

plt.figure(figsize=(10, 6))

sns.regplot(
    data=daily_activity_clean,
    x='minutes_with_activity',
    y='Calories',
    scatter_kws={'alpha': 0.5},
    line_kws={'color': 'red'}
)
plt.title(' Minutes with activities vs Calories Burned')
plt.xlabel('Minutes with activities')
plt.ylabel('Calories Burned')

plt.tight_layout()
plt.show()

#Lets se how usage is distributed across the days of the week 

daily_activity_clean['DayOfWeek'] = daily_activity_clean.ActivityDate.dt.day_name()
daily_activity_clean
day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']

day_counts = daily_activity_clean['DayOfWeek'].value_counts().reindex(day_order)
plt.figure(figsize=(8, 6))
plt.bar(day_counts.index,day_counts.values, color='aqua', width=0.6)


plt.xlabel('Day of Week')
plt.ylabel('Freq')
plt.xticks(rotation = 45)
plt.title('Freq by Day of Week');
plt.tight_layout()
plt.show()


daily_activity_clean


#Lets se the averaage activity of users per day of week 

day_summary = (
    daily_activity_clean
    .groupby('DayOfWeek')
    .agg(
        avg_steps=('TotalSteps', 'mean'),
        avg_calories=('Calories', 'mean'),
        avg_active_minutes=('minutes_with_activity', 'mean'),
        avg_sedentary_minutes=('SedentaryMinutes', 'mean'),
        observations=('Id', 'size')
    )
    .reindex(day_order)
)
display(day_summary)

#Lets make the plot 

plt.figure(figsize=(10,6))
sns.barplot(
data = day_summary.reset_index(),
    x = 'DayOfWeek',
    y= 'avg_steps'
)
plt.title('Average Daily Steps by Day of Week')
plt.xlabel('Day of Week')
plt.ylabel('Average Daily Steps')
plt.xticks(rotation=30)

plt.tight_layout()
plt.show()

plt.figure(figsize=(10,6))
sns.barplot(
data = day_summary.reset_index(),
    x = 'DayOfWeek',
    y= 'avg_active_minutes'
)
plt.title('Average Active Minutes by Day of Week')
plt.xlabel('Day of Week')
plt.ylabel('Average Active Minutes')
plt.xticks(rotation=30)

plt.tight_layout()
plt.show()

plt.figure(figsize=(10,6))
sns.barplot(
data = day_summary.reset_index(),
    x = 'DayOfWeek',
    y= 'avg_sedentary_minutes'
)
plt.title('Average Sedentary Minutes by Day of Week')
plt.xlabel('Day of Week')
plt.ylabel('Average Sedentary Minutes')
plt.xticks(rotation=30)

plt.tight_layout()
plt.show()