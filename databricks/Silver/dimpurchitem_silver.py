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
Entity = "dimpurchitem"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

purchaseItemDf= spark.table("bronze.purchitem")

# COMMAND ----------

# MAGIC %md
# MAGIC ###Build Dimension/Fact table

# COMMAND ----------

dimpurchaseItemDf = purchaseItemDf.filter(purchaseItemDf.RecordId.isNotNull()
    ).select(
       purchaseItemDf.ItemId,
       F.trim(purchaseItemDf.Txt).alias("ProductName"),
       F.when(purchaseItemDf.LastProcessedChange_DateTime.isNull(), "1900-01-01").otherwise(purchaseItemDf.LastProcessedChange_DateTime).cast("timestamp").alias("LastProcessedChange_DateTime"),
       F.from_utc_timestamp(purchaseItemDf.DataLakeModified_DateTime,'CST').alias("DataLakeModified_DateTime"),
       F.from_utc_timestamp(purchaseItemDf.ValidFrom,'CST').alias("ValidFrom"),
       F.from_utc_timestamp(purchaseItemDf.ValidTo,'CST').alias("ValidTo"), 
       purchaseItemDf.Price.alias("ProductPerUnitCost"),
       purchaseItemDf.RecordId.alias("PurchItemRecordId"),
       purchaseItemDf.CategoryID.alias("CategoryID"),       
    ).withColumn("UpdatedDateTime", F.lit(UpdatedDateTime)
    ).withColumn("PurchItemHashKey", F.xxhash64("PurchItemRecordId")
    )
display(dimpurchaseItemDf)


# COMMAND ----------

# MAGIC %md
# MAGIC ###Final dataframe

# COMMAND ----------

df_final = dimpurchaseItemDf

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Silver Schema

# COMMAND ----------

saveDeltaTableToCatalog(df_final, "silver", Entity)
