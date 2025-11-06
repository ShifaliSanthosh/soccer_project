from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("DirectTest") \
    .config("spark.master", "local[*]") \
    .getOrCreate()

df = spark.range(5).toDF("num")
df.show()

spark.stop()
