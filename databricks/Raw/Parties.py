# Databricks notebook source
# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

entityName = "Parties"
manifest = "Purchase"
deltaLakePath = "DeltaLake/Raw/Purchase/" + entityName

# COMMAND ----------

partiesdf = readEntity(manifest,entityName)
display(partiesdf)

# COMMAND ----------

writeRawToDeltaLake(partiesdf,deltaLakePath)
