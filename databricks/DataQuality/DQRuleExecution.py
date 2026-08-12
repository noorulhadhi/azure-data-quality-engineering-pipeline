# Databricks notebook source
# MAGIC %run /Workspace/Repos/sithihadhija33@gmail.com/modernDW_databricks/DataQuality/Utilities

# COMMAND ----------

# MAGIC %run /Workspace/Repos/sithihadhija33@gmail.com/modernDW_databricks/DataQuality/DQChecks

# COMMAND ----------

df_rules = ReadTableFromDatabase("dqr.Vw_Rules")
display(df_rules)

# COMMAND ----------

for row in df_rules.collect():
    object_name = row["dqobjectname"]
    sourcelayer = row["sourcelayer"]
    targetlayer = row["targetlayer"]
    rulename   = row["dqrulename"]
    query     = row["sqlquery"]
    sourceattribute     = row["dqattribute1"]
    targetattribute     = row["dqattribute2"]
    
    
    match rulename:
        case "PrimaryKeyCheck":
            executePrimaryKeyCheck( object_name,sourcelayer,rulename,sourceattribute,query)
        case "NullCheck":
            executeNullCheck( object_name,sourcelayer,rulename,sourceattribute,query)
        case _:
            print(f"⚠️ Unknown rule type: {rulename}")


# COMMAND ----------

df_watermark = QueryFromDatabase("select watermarkvalue from dqr.incremental_load_mappings where tablename ='dqr.dqresults'")
watermarkvalue= df_watermark.collect()[0][0]
print(watermarkvalue)

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DecimalType, TimestampType

schema = StructType([
    StructField("objectname", StringType(), True),
    StructField("sourcelayer", StringType(), True),
    StructField("rulename", StringType(), True),
    StructField("sourceresult", DecimalType(), True),
    StructField("rundatetime", TimestampType(), True),
  
])

df_dq_results = (spark.read.format("csv")
    .option("header", "True")
    .schema(schema)
    .option("recursiveFileLookup", "true")
    .option("path", "/Volumes/devadbcdu/dataquality/dqcheckresults/").load())
df_dq_results_final = df_dq_results.filter(f"rundatetime > '{watermarkvalue}'")
display(df_dq_results)

# COMMAND ----------

WriteDataframeToDatabaseMode(df_dq_results_final,"dqr.dqresults","append")
