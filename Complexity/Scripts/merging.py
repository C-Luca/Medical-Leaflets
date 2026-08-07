import json
import pandas as pd

# 1. Load the JSON data
try:
    with open('results_euro-llm-1.7b.json', 'r') as f:
        json_data = json.load(f)

    # Extract the list of unique medicine names from the 'results' list
    # We use a set for faster lookup speeds
    target_medicines = set(item['medicine'] for item in json_data['results'])
    
    print(f"Found {len(target_medicines)} unique medicines in JSON.")

except FileNotFoundError:
    print("Error: JSON file not found.")
    target_medicines = set()

# 2. Load the CSV data

try:
    df = pd.read_csv('complexity_scores.csv')

    # 3. Filter the DataFrame
    # Keep only rows where 'medicine_name' exists in our target_medicines set
    filtered_df = df[df['medicine_name'].isin(target_medicines)]

    # Display the first few rows of the filtered data
    print("\nFiltered Data Sample:")
    print(filtered_df.head())
    
    # 4. Save the filtered data to a new CSV (Optional)
    filtered_df.to_csv('filtered_medicine_metrics.csv', index=False)
    print(f"\nSuccessfully saved {len(filtered_df)} rows to 'filtered_medicine_metrics.csv'")

except FileNotFoundError:
    print("Error: CSV file not found.")
except KeyError as e:
    print(f"Error: Column {e} not found in the CSV. Check your headers.")