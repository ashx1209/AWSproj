import findspark
findspark.init()

from pyspark.sql import SparkSession

# 1. Initialize Spark Session configured for Windows local mode
spark = SparkSession.builder \
    .appName("CreditRiskPipeline_Ingestion") \
    .config("spark.driver.memory", "4g") \
    .config("spark.master", "local[*]") \
    .getOrCreate()

print("PySpark Session initialized successfully!")
print(f"PySpark Version: {spark.version}")

# 2. Path to your dataset on Windows
file_path = "accepted_2007_to_2018Q4.csv"

# 3. Read the CSV into a PySpark DataFrame
print("Reading CSV into PySpark (this may take a few seconds)...")
df = spark.read.csv(file_path, header=True, inferSchema=True)

# 4. Basic Data Validation
print("\n--- Data Summary ---")
print(f"Total Rows: {df.count()}")
print(f"Total Columns: {len(df.columns)}")

# Show the first 5 rows
print("\nFirst 5 Records:")
df.show(5, truncate=False)