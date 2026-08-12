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
# MAGIC ###Set Variables

# COMMAND ----------

Entity = "PartyAddress"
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
