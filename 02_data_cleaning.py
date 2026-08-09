import warnings
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, when


import os
import sys

# # Point this to the directory where you placed the 'bin' folder
# os.environ['HADOOP_HOME'] = r'C:\hadoop'
# os.environ['hadoop.home.dir'] = r'C:\hadoop'

# Suppress the Pandas future warning for a cleaner terminal
warnings.filterwarnings("ignore", category=FutureWarning)

# 1. Initialize Spark Session
print("Starting PySpark session...")
spark = SparkSession.builder \
    .appName("CreditRiskPipeline_Cleaning") \
    .config("spark.driver.memory", "1g") \
    .config("spark.executor.memory", "1g") \
    .master("local[1]") \
    .getOrCreate()
# spark = SparkSession.builder \
#     .appName("CreditRiskPipeline_Cleaning") \
#     .config("spark.driver.memory", "4g") \
#     .master("local[*]") \
#     .getOrCreate()
spark.sparkContext.setLogLevel("ERROR") # Hides the messy warning logs

# 2. Load the Data
print("Loading data... (this takes a few seconds)")
filepath="accepted_2007_to_2018Q4.csv"
df = spark.read.csv(filepath, header=True, inferSchema=True)

print(f"--- Original Data ---")
print(f"Rows: {df.count()} | Columns: {len(df.columns)}\n")

# 3. Filter for relevant loan statuses
# We only want finished loans to predict risk (either paid off or defaulted)
print("Filtering for 'Fully Paid' and 'Charged Off' loans...")
valid_statuses = ["Fully Paid", "Charged Off"]
df_filtered = df.filter(col("loan_status").isin(valid_statuses))

total_filtered_rows = df_filtered.count()
print(f"Rows after filtering: {total_filtered_rows}\n")

# 4. Drop columns with more than 60% missing (NULL) values
print("Scanning columns for missing data...")

# Calculate the number of NULLs in every single column
null_counts = df_filtered.select([
    count(when(col(c).isNull(), c)).alias(c) for c in df_filtered.columns
]).collect()[0].asDict()

# Identify columns where the missing percentage is greater than 60%
threshold = 0.60
columns_to_drop = [
    column_name for column_name, null_amount in null_counts.items() 
    if (null_amount / total_filtered_rows) > threshold
]

print(f"Found {len(columns_to_drop)} columns missing >60% of data. Dropping them...")

# Actually drop the columns from the dataframe
df_cleaned = df_filtered.drop(*columns_to_drop)

print(f"\n--- Cleaned Data Summary ---")
print(f"Remaining Rows: {df_cleaned.count()}")
print(f"Remaining Columns: {len(df_cleaned.columns)}")

# 5. Show a sample of the cleaned schema
print("\nFirst 10 remaining columns:")
for c in df_cleaned.columns[:10]:
    print(f" - {c}")

# 6. Save the Cleaned Data to Parquet format
print("\nSaving cleaned dataset to Parquet format... (this takes a moment)")
df_cleaned.write.mode("overwrite").parquet("cleaned_loans.parquet")
print("Saved successfully as 'cleaned_loans.parquet'!")

spark.stop()