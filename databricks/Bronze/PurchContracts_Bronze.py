# Databricks notebook source
# MAGIC %md
# MAGIC ###Run Shared Libraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md
# MAGIC ###Set Variables

# COMMAND ----------

Entity = "PurchContracts"
EntityPath = f"Purchase/{Entity}/"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read From Delta Raw Path

# COMMAND ----------

partiesdf = readFromDeltaPath(EntityPath)
display(partiesdf)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Save to Bronze schema

# COMMAND ----------

saveDeltaTableToCatalog(partiesdf,"Bronze",Entity)
