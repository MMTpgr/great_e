import great_expectations as gx
import pandas as pd
import json
from utilities import *

# Load CSVs
df_bad = pd.read_csv("client_bad.csv")   # minimal schema
df_good = pd.read_csv("client_good.csv") # well-covered schema

# Context
context = gx.get_context()
ds = context.data_sources.add_pandas("pandas")

# Assets + Batches
bad_asset = ds.add_dataframe_asset("client_bad")
good_asset = ds.add_dataframe_asset("client_good")

batch_bad = bad_asset.add_batch_definition_whole_dataframe("batch_bad").get_batch({"dataframe": df_bad})
batch_good = good_asset.add_batch_definition_whole_dataframe("batch_good").get_batch({"dataframe": df_good})

from great_expectations.expectations.core import (
    ExpectColumnValuesToBeUnique,
    ExpectColumnValuesToNotBeNull,
    ExpectColumnValuesToMatchRegex,
)

expectations = [
    ExpectColumnValuesToBeUnique(column="id"),                      
    ExpectColumnValuesToNotBeNull(column="nom"), 
    ExpectColumnValuesToNotBeNull(column="adresse"),                   
    ExpectColumnValuesToMatchRegex(column="statut", regex="^(noob|pro|hacker)$"),                
    ExpectColumnValuesToBeUnique(column="email"),                   
    ExpectColumnValuesToMatchRegex(column="compensation", regex=r"^\d+(\.\d+)?\s?\$$"),
]

# --- Run validations ---
bad_results = [batch_bad.validate(exp) for exp in expectations]
good_results = [batch_good.validate(exp) for exp in expectations]

# --- Save results ---
with open("j_bad_results.json", "w") as f:
    json.dump([r.to_json_dict() for r in bad_results], f, indent=2)

with open("j_good_results.json", "w") as f:
    json.dump([r.to_json_dict() for r in good_results], f, indent=2)


print("\n\nCouverture du schema de donnes:\n")

metrics = compute_schema_metrics(df_bad, Path("j_bad_results.json"))
pretty_print(metrics)

print("\n___________________________________\n\n Resultats des tests:")
print(summarize_validations())
