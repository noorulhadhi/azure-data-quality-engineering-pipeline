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
Entity = "dimpaymenttypes"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

salesorderlinedf= spark.table("bronze.salesorderline")
display(salesorderlinedf)

# COMMAND ----------

# MAGIC %md ###Create silver dimension table

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS silver.dimpaymenttypes(
# MAGIC PaymentTypeId INT,
# MAGIC PaymentTypeDesc STRING
# MAGIC )

# COMMAND ----------

# MAGIC %md ###Build Dimension/Fact table

# COMMAND ----------

df = salesorderlinedf.select("PaymentTypeDesc").distinct()
display(df)

# COMMAND ----------

paymenttypedf = spark.table("silver.dimpaymenttypes")
display(paymenttypedf)

# COMMAND ----------

newrowsdf=df.exceptAll(paymenttypedf.select("PaymentTypeDesc"))
display(newrowsdf)

# COMMAND ----------

maxdf = spark.sql("select ifnull(max(PaymentTypeId),0) as maxid from {df}",df=paymenttypedf)
toprow = maxdf.head(1)
maxid = toprow[0][0]
print(maxid)

# COMMAND ----------

import pyspark.sql.window as W

# COMMAND ----------

idsdf = newrowsdf.withColumn("PaymentTypeId", F.row_number().over(window=W.Window.orderBy(F.col("PaymentTypeDesc"))))
display(idsdf)

# COMMAND ----------

idsFinal = idsdf.withColumn("PaymentTypeId", F.col("PaymentTypeId")+maxid)
display(idsFinal)

# COMMAND ----------

# MAGIC %sql
# MAGIC select  * from silver.dimpaymenttypes

# COMMAND ----------

# MAGIC %md
# MAGIC ###Final dataframe

# COMMAND ----------

df_final = idsFinal

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Silver Schema

# COMMAND ----------

appendToDeltaTable(df_final,"silver",Entity)

# COMMAND ----------

# MAGIC %sql
# MAGIC select  * from silver.dimpaymenttypes
