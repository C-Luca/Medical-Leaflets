import json
import pandas as pd

# 1. Load the existing CSV
csv_file_path = 'medicines_that_have_perplexity.csv'
try:
    df = pd.read_csv(csv_file_path)
    print(f"Loaded CSV with {len(df)} rows.")
except FileNotFoundError:
    print("Error: CSV file not found.")
    exit()

# 2. Load the JSON data
json_file_path = 'results_euro-llm-1.7b.json'
try:
    with open(json_file_path, 'r') as f:
        json_data = json.load(f)
except FileNotFoundError:
    print("Error: JSON file not found.")
    exit()

# 3. Create a lookup dictionary from the JSON
# We use a tuple of (medicine, language) as the key for precise matching
perplexity_lookup = {}
for item in json_data.get('results', []):
    # Normalize keys to lowercase to ensure matches correspond correctly
    key = (item['medicine'].lower(), item['language'].lower())
    perplexity_lookup[key] = item['perplexity']

# 4. Define a function to find perplexity
def get_perplexity(row):
    # Adjust column names if they differ in your CSV (e.g., 'medicine_name' vs 'medicine')
    med_name = str(row['medicine_name']).lower()
    lang = str(row['language']).lower()
    
    # Return the perplexity if found, otherwise return None (or 0)
    return perplexity_lookup.get((med_name, lang), None)

# 5. Apply the function to create the new column
df['perplexity'] = df.apply(get_perplexity, axis=1)

# 6. Save the updated CSV
output_filename = 'medicines_with_perplexity_merged.csv'
df.to_csv(output_filename, index=False)

print("\nMerge complete!")
print(f"Updated data saved to '{output_filename}'")
print(df[['medicine_name', 'language', 'perplexity']].head())