import warnings
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, regexp_extract

# Suppress warnings
warnings.filterwarnings("ignore", category=FutureWarning)

# 1. Initialize Spark (with our safe memory settings)
print("Starting PySpark session...")
spark = SparkSession.builder \
    .appName("CreditRiskPipeline_Engineering") \
    .config("spark.driver.memory", "1g") \
    .config("spark.executor.memory", "1g") \
    .master("local[1]") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# 2. Load the Parquet data
# (Notice we don't need inferSchema=True anymore, Parquet remembers the data types!)
print("Loading Parquet data... (This will be much faster!)")
df = spark.read.parquet("cleaned_loans.parquet")

# 3. Target Labeling: Convert text outcomes to 0s and 1s
print("Transforming 'loan_status' into binary labels...")
df_engineered = df.withColumn(
    "label",
    when(col("loan_status") == "Charged Off", 1).otherwise(0)
)

# 4. String Extraction: Pull the integer out of the 'term' string
print("Extracting integers from 'term' column...")
df_engineered = df_engineered.withColumn(
    "term_months",
    regexp_extract(col("term"), r"(\d+)", 1).cast("integer")
)


# 5. Missing Data Imputation: Fill remaining empty cells
print("Filling remaining empty cells (Imputation)...")

# Fill all numeric empty cells with 0
df_engineered = df_engineered.na.fill(0)

# Fill all string/text empty cells with "Unknown"
df_engineered = df_engineered.na.fill("Unknown")

# 6. Display the transformations side-by-side
print("\n--- Engineered Data Preview ---")
df_engineered.select("loan_status", "label", "term", "term_months").show(10)

# 7. Save the Engineered Data
print("\nSaving engineered dataset to Parquet format... (this takes a moment)")
df_engineered.write.mode("overwrite").parquet("engineered_loans.parquet")
print("Saved successfully as 'engineered_loans.parquet'!")

spark.stop()