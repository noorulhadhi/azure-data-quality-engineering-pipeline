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
Entity = "dimpurchasecategory"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

purchaseCategoryDf= spark.table("bronze.purchcategory")

# COMMAND ----------

# MAGIC %md
# MAGIC ###Build Dimension/Fact table

# COMMAND ----------

dimpurchaseCategoryDf = purchaseCategoryDf.filter(purchaseCategoryDf.RecordId.isNotNull()
    ).select(
       purchaseCategoryDf.CategoryId,
       F.trim(purchaseCategoryDf.CategoryName).alias("CategoryName"),
       F.when(purchaseCategoryDf.LastProcessedChange_DateTime.isNull(), "1900-01-01").otherwise(purchaseCategoryDf.LastProcessedChange_DateTime).cast("timestamp").alias("LastProcessedChange_DateTime"),
       F.from_utc_timestamp(purchaseCategoryDf.DataLakeModified_DateTime,'CST').alias("DataLakeModified_DateTime"),
       purchaseCategoryDf.CategoryGroupId,
       purchaseCategoryDf.RecordId.alias("PurchCategoryRecordId"),       
    ).withColumn("UpdatedDateTime", F.lit(UpdatedDateTime)
    ).withColumn("PurchCategoryHashKey", F.xxhash64("PurchCategoryRecordId")
    )
display(dimpurchaseCategoryDf)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Final dataframe

# COMMAND ----------

df_final = dimpurchaseCategoryDf

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Silver Schema

# COMMAND ----------

saveDeltaTableToCatalog(df_final, "silver", Entity)

