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
Entity = "dimpromotable"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

promotablebronzedf= spark.table("bronze.promotable")

# COMMAND ----------

# MAGIC %md
# MAGIC ###Build Dimension/Fact table

# COMMAND ----------

promotabledf = promotablebronzedf.filter(promotablebronzedf.RecordId.isNotNull()
    ).select(
        promotablebronzedf.PromotionId,
        F.when(promotablebronzedf.LastProcessedChange_DateTime.isNull(), "1900-01-01").otherwise(promotablebronzedf.LastProcessedChange_DateTime).cast("timestamp").alias("LastProcessedChange_DateTime"),
        F.from_utc_timestamp(promotablebronzedf.DataLakeModified_DateTime,'CST').alias("DataLakeModified_DateTime"),
        F.trim(promotablebronzedf.PromotionName).alias("PromotionName"),
        F.trim(promotablebronzedf.PromoCode).alias("PromoCode"),
        F.trim(promotablebronzedf.PromoType).alias("PromoType"),
        promotablebronzedf.PromoPercentage,
        F.from_utc_timestamp(promotablebronzedf.ValidFrom,'CST').alias("ValidFrom"),
        F.from_utc_timestamp(promotablebronzedf.ValidTo,'CST').alias("ValidTo"),
        promotablebronzedf.IsActive,
        promotablebronzedf.RecordId.alias("PromoRecordId")
    ).withColumn("UpdatedDateTime", F.lit(UpdatedDateTime)
    ).withColumn("PartyHashKey", F.xxhash64("PromoRecordId")
    )
display(promotabledf)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Final dataframe

# COMMAND ----------

df_final = promotabledf

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Silver Schema

# COMMAND ----------

saveDeltaTableToCatalog(df_final, "silver", Entity)
