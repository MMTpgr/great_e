import json
import pandas as pd
from pathlib import Path

def load_results(file_path, label):
    with open(file_path, "r") as f:
        data = json.load(f)

    rows = []
    for entry in data:
        expectation = entry["expectation_config"]["type"]
        success = entry.get("success", False)

        # Default pass percent from success flag
        pass_percent = 100 if success else 0

        # Try to refine with unexpected_percent if available
        result = entry.get("result", {})
        if "unexpected_percent_total" in result:
            pass_percent = 100 - result["unexpected_percent_total"]
        elif "unexpected_percent" in result:
            pass_percent = 100 - result["unexpected_percent"]

        rows.append({
            "Expectation": expectation,
            "Dataset": label,
            "Pass %": pass_percent
            
        })
    return rows

def summarize_validations():
    # Load both files
    bad_rows = load_results("j_bad_results.json", "Bad Schema")
    good_rows = load_results("j_good_results.json", "Good Schema")

    # Combine into DataFrame
    df = pd.DataFrame(bad_rows + good_rows)

    # Save summary to CSV
    df.to_csv("validation_summary.csv", index=False)

    print("Validation summary saved to validation_summary.csv")
    return df



# --- Schema coverage + suggestions ---
def compute_schema_metrics(df, result_file):
    with open(result_file, "r", encoding="utf-8") as f:
        results = json.load(f)

    covered_columns = set()
    details = {}

    for item in results:
        exp_conf = item.get("expectation_config", {})
        kwargs = exp_conf.get("kwargs", {})
        col = kwargs.get("column") or kwargs.get("column_name") or kwargs.get("col")
        if col:
            covered_columns.add(col)
            exp_type = exp_conf.get("expectation_type", "unknown_expectation")
            details.setdefault(col, []).append(exp_type)

    all_columns = set(df.columns)
    uncovered_columns = all_columns - covered_columns

    coverage_pct = 100 * len(covered_columns) / len(all_columns) if all_columns else 0.0
    total_expectations = sum(len(v) for v in details.values())
    density = total_expectations / len(covered_columns) if covered_columns else 0.0

    '''# Suggest expectations for uncovered columns
    suggestions = []
    for col in uncovered_columns:
        if df[col].dtype == "object":
            suggestions.append(f"ExpectColumnValuesToNotBeNull(column='{col}')")
        else:
            suggestions.append(f"ExpectColumnValuesToBeBetween(column='{col}', min_value={df[col].min()}, max_value={df[col].max()})")
'''
    return {
        "all_columns": all_columns,
        "covered_columns": covered_columns,
        "uncovered_columns": uncovered_columns,
        "coverage_pct": coverage_pct,
    }

def pretty_print(metrics):
    
    print(f"  All columns: {metrics['all_columns']}")
    print(f"  Covered columns: {metrics['covered_columns']}")
    print(f"  Uncovered columns: {metrics['uncovered_columns']}")
    print(f"  Schema coverage: {metrics['coverage_pct']:.1f}%")

    
