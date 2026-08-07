import pandas as pd

df = pd.read_excel('Cleaned_Discrepancies_En_Ro.xlsx')
garbage_patterns = [
    r'UNIQUE IDENTIFIER',
    r'PC SN NN',
    r'PARTICULARS TO APPEAR',
    r'INFORMATION IN BRAILLE',
    r'Justification for not including',
    r'MARKETING AUTHORISATION',
    r'Tel:', 
    r'Fax:',
    r'@',                 
    r'Batch', 
    r'Lot \d+',           
    r'http',              
    r'EU/\d+/\d+',        
    r'MINIMUM PARTICULARS'
]

# Create a filter mask
pattern_regex = '|'.join(garbage_patterns)
mask_garbage = df['Original_EN'].astype(str).str.contains(pattern_regex, case=False, regex=True)

df_final = df[~mask_garbage].copy()

df_final.to_excel('Final_Medical_Discrepancies.xlsx', index=False)

print(f"Removed {len(df) - len(df_final)} rows of administrative noise.")
print(f"Final usable rows: {len(df_final)}")