# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# MAGIC %md ###Run Shared Libraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md ###Define Variables 

# COMMAND ----------

entityName = "PurchContracts"
manifest = "Purchase"
deltaLakePath = "DeltaLake/Raw/Purchase/" + entityName

# COMMAND ----------

# MAGIC %md ### Read Entity

# COMMAND ----------

partiesdf = readEntity(manifest,entityName)
display(partiesdf)

# COMMAND ----------

# MAGIC %md ### Write to Delta Lake
# MAGIC

# COMMAND ----------

writeRawToDeltaLake(partiesdf,deltaLakePath)
