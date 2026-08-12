# Databricks notebook source
dbutils.secrets.listScopes()

# COMMAND ----------

service_credential = dbutils.secrets.get(scope="secretscope",key="ClientSecret")
appid = dbutils.secrets.get(scope="secretscope",key="appid")
tenantid = dbutils.secrets.get(scope="secretscope",key="tenantid")

# COMMAND ----------

spark.conf.set("fs.azure.account.auth.type.noorulstorage.dfs.core.windows.net", "OAuth")
spark.conf.set("fs.azure.account.oauth.provider.type.noorulstorage.dfs.core.windows.net", "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set("fs.azure.account.oauth2.client.id.noorulstorage.dfs.core.windows.net", appid)
spark.conf.set("fs.azure.account.oauth2.client.secret.noorulstorage.dfs.core.windows.net", service_credential)
spark.conf.set("fs.azure.account.oauth2.client.endpoint.noorulstorage.dfs.core.windows.net", f"https://login.microsoftonline.com/{tenantid}/oauth2/token")

# COMMAND ----------

display(dbutils.fs.ls("abfss://oaonoperationsdev@noorulstorage.dfs.core.windows.net/"))
