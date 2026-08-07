import pandas as pd
import re

input_file = 'rezultate_discrepante_en_ro.xlsx' 
output_file = 'Cleaned_Discrepancies_En_Ro.xlsx'

def clean_and_filter_results(file_path):
    print(f"Reading file: {file_path}...")

    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    initial_count = len(df)
    
    # 1. Calculate Text Lengths
    df['len_en'] = df['Original_EN'].astype(str).str.len()
    df['len_ro'] = df['Best_Match_RO_Found'].astype(str).str.len()
    
    # 2. Calculate Ratio and define filters
    df['ratio'] = df['len_ro'] / df['len_en']
    
    mask_reasonable_ratio = df['ratio'] < 2
    boilerplate_patterns = [
        r'^See the end of section', 
        r'^What is in this leaflet',
        r'^What .* is used for',
        r'^\d+[\.\)]?\s*$',
        r'^Marketing Authorisation Holder'
    ]
    pattern_regex = '|'.join(boilerplate_patterns)
    mask_not_boilerplate = ~df['Original_EN'].astype(str).str.contains(pattern_regex, case=False, regex=True)
    
    # Apply filters
    df_clean = df[mask_reasonable_ratio & mask_not_boilerplate].copy()
    
    # 3. Sort by score and save
    df_clean = df_clean.sort_values(by='Similarity_Score', ascending=True)
    df_clean.to_excel(output_file, index=False)
    
    # Stats
    print("-" * 30)
    print(f"Processing Complete.")
    print(f"Original Rows: {initial_count}")
    print(f"Cleaned Rows:  {len(df_clean)}")
    print(f"Removed {initial_count - len(df_clean)} 'false alarms'.")
    print(f"Saved to: {output_file}")
    print("-" * 30)

if __name__ == "__main__":
    try:
        clean_and_filter_results(input_file)
    except FileNotFoundError:
        print(f"Error: Could not find '{input_file}'. Make sure the file is in the same folder.")