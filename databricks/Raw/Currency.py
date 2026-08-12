# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# MAGIC %md
# MAGIC ###Run Shared Libraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md
# MAGIC ###Define Variables

# COMMAND ----------

entityName = "Currency"
manifest = "Others"
deltaLakePath = "DeltaLake/Raw/Others/" + entityName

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
