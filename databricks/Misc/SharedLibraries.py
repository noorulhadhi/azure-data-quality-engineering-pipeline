# Databricks notebook source
import pyspark.sql.functions as F 
import datetime
import pandas as pd
import dateutil

# COMMAND ----------


ADLS_DEV_BASE_PATH = "abfss://oaonoperationsdev@noorulstorage.dfs.core.windows.net/"
DELTALAKE_RAW_PATH = "DeltaLake/Raw/"

# COMMAND ----------

# DBTITLE 1,Cell 4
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

def readEntity(manifestPath, entity):

    filePath = (
        ADLS_DEV_BASE_PATH +
        "oaon-sandbox.operations.dynamics.com/Tables/" +
        manifestPath + "/" +
        entity + "/" +
        entity + ".csv"
    )

    df = (
        spark.read.format("csv")
        .option("header", "true")
        .option("inferSchema", "true")
        .load(filePath)
    )

    return df

# COMMAND ----------

def writeRawToDeltaLake(entityDf,deltaLakePath):
    entityDf.write.option("overwriteSchema","True").option("mergeSchema","True").mode("overwrite").option("path",ADLS_DEV_BASE_PATH + deltaLakePath).save()


# COMMAND ----------


def readFromDeltaPath(entityName):
    df = (spark.read.format("delta")
      .option("path",f"{ADLS_DEV_BASE_PATH}/{DELTALAKE_RAW_PATH}{entityName}")
      .load()
      )
    return df


# COMMAND ----------

def saveDeltaTableToCatalog(df,schema,tableName):
    schema = schema.lower()
    tableName = tableName.lower()
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    df.write.format("delta").mode("overwrite").option("mergeSchema","True").saveAsTable(f"{schema}.{tableName}")

# COMMAND ----------

def appendToDeltaTable(df,schema,tableName):
    schema = schema.lower()
    tableName = tableName.lower()
    df.write.format("delta").mode("append").option("mergeSchema","True").saveAsTable(f"{schema}.{tableName}")
