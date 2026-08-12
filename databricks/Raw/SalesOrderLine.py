# Databricks notebook source
# MAGIC %md
# MAGIC ###Run Shared Libraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md
# MAGIC ###Define Variables 

# COMMAND ----------

entityName = "SalesOrderLine"
manifest = "Sales"
deltaLakePath = "DeltaLake/Raw/Sales/" + entityName

# COMMAND ----------

# MAGIC %md
# MAGIC ### Read Entity

# COMMAND ----------

read_df = readEntity(manifest,entityName)
display(read_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Write to Delta Lake
# MAGIC

# COMMAND ----------

writeRawToDeltaLake(read_df,deltaLakePath)
