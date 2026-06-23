from pyspark.sql import SparkSession


# SPARK SESSION

spark = SparkSession.builder \
    .appName("Accidents_Analyse") \
    .master("local[*]") \
    .config("spark.driver.memory", "6g") \
    .config("spark.sql.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .enableHiveSupport() \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

print("Spark démarré avec Hive + HDFS")


# LOAD DATA

spark.sql("USE projet_bigdata")

df = spark.table("accidents")
df.createOrReplaceTempView("accidents")

print("Lignes :", df.count())
print("Colonnes :", len(df.columns))


# SAVE RESULTS TO HDFS

def save_to_storage(df_result, name):

    df_result.write \
        .mode("overwrite") \
        .parquet(f"hdfs://namenode:9000/accidents/resultats/{name}")

    print(f"Saved {name} → HDFS")



# Q1 - STATE

q1 = spark.sql("""
SELECT State,
       COUNT(*) AS total,
       ROUND(AVG(Severity),2) AS gravite_moy
FROM accidents
GROUP BY State
ORDER BY total DESC
""")

q1.show()
save_to_storage(q1, "by_state")


# Q2 - HOUR

q2 = spark.sql("""
SELECT HOUR(Start_Time) AS heure,
       COUNT(*) AS total
FROM accidents
GROUP BY HOUR(Start_Time)
ORDER BY heure
""")

q2.show()
save_to_storage(q2, "by_hour")


# Q3 - WEATHER

q3 = spark.sql("""
SELECT Weather_Condition,
       COUNT(*) AS total
FROM accidents
WHERE Weather_Condition IS NOT NULL
GROUP BY Weather_Condition
ORDER BY total DESC
""")

q3.show()
save_to_storage(q3, "by_weather")


# Q4 - SEVERITY

q4 = spark.sql("""
SELECT Severity,
       COUNT(*) AS total
FROM accidents
GROUP BY Severity
ORDER BY Severity
""")

q4.show()
save_to_storage(q4, "by_severity")

# Q5 - DAY / NIGHT

q5 = spark.sql("""
SELECT Sunrise_Sunset,
       COUNT(*) AS total
FROM accidents
WHERE Sunrise_Sunset IS NOT NULL
GROUP BY Sunrise_Sunset
ORDER BY total DESC
""")

q5.show()
save_to_storage(q5, "day_night")


# Q6 - TOP CITIES

q6 = spark.sql("""
SELECT City,
       State,
       COUNT(*) AS total
FROM accidents
WHERE City IS NOT NULL
GROUP BY City, State
ORDER BY total DESC
LIMIT 10
""")

q6.show()
save_to_storage(q6, "top_cities")

print("FIN : Analyse + HDFS terminé")

spark.stop()