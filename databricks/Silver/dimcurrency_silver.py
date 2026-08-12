# Databricks notebook source
# MAGIC %md
# MAGIC ###Run SharedLibraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md
# MAGIC ###Defining Variables

# COMMAND ----------

UpdatedDateTime = datetime.datetime.now()
Entity = "dimcurrency"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

currencyDf= spark.table("bronze.currency")

# COMMAND ----------

# MAGIC %md
# MAGIC ###Build Dimension/Fact table

# COMMAND ----------

dimcurrencyDf = currencyDf.filter(currencyDf.RecordId.isNotNull()
    ).select(
       currencyDf.CurrencyId,
       F.trim(currencyDf.Code).alias("CurrencyCode"),
       F.when(currencyDf.LastProcessedChange_DateTime.isNull(), "1900-01-01").otherwise(currencyDf.LastProcessedChange_DateTime).cast("timestamp").alias("LastProcessedChange_DateTime"),
       F.from_utc_timestamp(currencyDf.DataLakeModified_DateTime,'CST').alias("DataLakeModified_DateTime"),
       F.trim(currencyDf.Country).alias("Country"),
       F.trim(currencyDf.CurrencyName).alias("CurrencyName"),
       currencyDf.RecordId.alias("CurrencyRecordId"), 
    ).withColumn("UpdatedDateTime", F.lit(UpdatedDateTime)
    ).withColumn("CurrencyHashKey", F.xxhash64("CurrencyRecordId")
    )
display(dimcurrencyDf)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Final dataframe

# COMMAND ----------

df_final = dimcurrencyDf

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Silver Schema

# COMMAND ----------

saveDeltaTableToCatalog(df_final, "silver", Entity)

