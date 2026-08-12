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
Entity = "dimvertical"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read Bronze tables

# COMMAND ----------

workerdf= spark.table("bronze.workertable")

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS silver.dimvertical (
# MAGIC   VerticalId BIGINT GENERATED ALWAYS AS IDENTITY,
# MAGIC   Vertical STRING
# MAGIC )
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ###Build Dimension/Fact table

# COMMAND ----------

df = workerdf.select(F.expr("trim(Vertical) AS Vertical")).distinct()
display(df)

# COMMAND ----------

verticaldf = spark.table("silver.dimvertical")
display(verticaldf)

# COMMAND ----------

newrowsdf=df.filter(F.col("Vertical").isNotNull()).exceptAll(verticaldf.select("Vertical"))
display(newrowsdf)

# COMMAND ----------

spark.sql("insert into silver.dimvertical(vertical) select  Vertical from {newrowsdf}",newrowsdf=newrowsdf)

# COMMAND ----------

display(spark.table("silver.dimvertical"))
