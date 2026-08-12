# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# MAGIC %md ###Run SharedLibraries

# COMMAND ----------

# MAGIC %run ../Misc/SharedLibraries

# COMMAND ----------

# MAGIC %md ###Defining Variables

# COMMAND ----------

UpdatedDateTime = datetime.datetime.now()
Entity = "dimparty"

# COMMAND ----------

# MAGIC %md ###Read Bronze tables

# COMMAND ----------

partiesDf= spark.table("bronze.parties")
partyaddressDf = spark.table("bronze.partyaddress")

# COMMAND ----------

# MAGIC %md ###Build Dimension/Fact table

# COMMAND ----------

dimPartyDf = partiesDf.join(
    partyaddressDf, partiesDf.PartyId == partyaddressDf.PartyNumber, "left"
    ).filter(partiesDf.RecordId.isNotNull()
    ).select(
        partiesDf.PartyId,
        F.trim(partiesDf.PartyName).alias("PartyName"),
        F.when(partiesDf.LastProcessedChange_DateTime.isNull(), "1900-01-01").otherwise(partiesDf.LastProcessedChange_DateTime).cast("timestamp").alias("LastProcessedChange_DateTime"),
        F.from_utc_timestamp(partiesDf.DataLakeModified_DateTim, 'CST').alias("DataLakeModified_DateTim"),
        F.trim(partiesDf.PartyAddressCode).alias("PartyAddressCode"),
        F.from_utc_timestamp(partiesDf.EstablishedDate, 'CST').cast("timestamp").alias("EstablishedDate"),
        F.trim(partiesDf.PartyEmailId).alias("PartyEmailId"),
        F.trim(partiesDf.PartyContactNumber).alias("PartyContactNumber"),
        partiesDf.RecordId.alias("PartyRecordId"),
        F.trim(partiesDf.TaxId).alias("TaxId"),
        F.trim(partyaddressDf.Address).alias("Address"),
        F.trim(partyaddressDf.City).alias("City"),
        F.trim(partyaddressDf.State).alias("State"),
        F.trim(partyaddressDf.Country).alias("Country"),
        F.trim(partyaddressDf.ZipCode).alias("ZipCode"),
        F.trim(partyaddressDf.Region).alias("Region"),
        F.from_utc_timestamp(partyaddressDf.ValidFrom, 'CST').cast("timestamp").alias("ValidFrom"),
        F.when(partyaddressDf.ValidTo.isNull(), "1900-01-01").otherwise(partyaddressDf.ValidTo).cast("timestamp").alias("ValidTo"),
        partyaddressDf.RecordId.alias("PartyAddressRecordId")
    ).withColumn("UpdatedDateTime", F.lit(UpdatedDateTime)
    ).withColumn("PartyHashKey", F.xxhash64("PartyRecordId")
    )

display(dimPartyDf)

# COMMAND ----------

# MAGIC %md ###Final dataframe

# COMMAND ----------

dimfinal=dimPartyDf

# COMMAND ----------

# MAGIC %md ## Write to Silver Schema

# COMMAND ----------

saveDeltaTableToCatalog(dimfinal, "silver", Entity)
