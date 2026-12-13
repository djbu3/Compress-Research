"""Generate summary tables directly from the two aggregate CSVs."""
import csv

def table(records,head,keys):
    print("|"+"|".join(head)+"|")
    print("|"+"|".join(["---"]*len(head))+"|")
    for row in records:
        def format_key(k):
            value=row[k]
            return f"{float(value):.2f}" if "." in value else (value or "–")
        print("|"+"|".join(format_key(k) for k in keys)+"|")
    print()

with open("by_candidate.csv") as src:
    print("## All one-row interventions\n")
    table(csv.DictReader(src),
          ["family","k","eligible","added rows","final wins","final losses","area wins","area losses","peak wins","peak losses"],
          ["family","k","eligible","candidates","final_win","final_loss","area_win","area_loss","peak_win","peak_loss"])
with open("by_policy.csv") as src:
    rows=list(csv.DictReader(src))
    for family in ("stochastic","designed"):
        print(f"## {family.capitalize()} histories\n")
        table([r for r in rows if r["family"]==family],
              ["policy","final B","peak B","area B·steps","full peak B","full area B·steps","area wins","area losses"],
              ["policy","final","peak","area","full_peak","full_area","area_win","area_loss"])
