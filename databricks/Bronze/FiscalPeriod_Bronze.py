# Databricks notebook source
# MAGIC %md
# MAGIC ###Run Shared Libraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md
# MAGIC ###Set Variables

# COMMAND ----------

Entity = "FiscalPeriod"
EntityPath = f"Others/{Entity}/"

# COMMAND ----------

# MAGIC %md
# MAGIC ###Read From Delta Raw Path

# COMMAND ----------

read_df = readFromDeltaPath(EntityPath)
display(read_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Save to Bronze schema

# COMMAND ----------

saveDeltaTableToCatalog(read_df,"Bronze",Entity)
