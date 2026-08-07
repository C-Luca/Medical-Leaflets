import pandas as pd

df = pd.read_excel('Final_Medical_Discrepancies.xlsx')
final_garbage = [
    r'GENERAL CLASSIFICATION',
    r'Mon Tue Wed',           
    r'REG_\d+',               
    r'Via Ribes',             
    r'\+ \d+',                
    r'local representative', 
    r'submission of a PSUR'   
]

pattern_regex = '|'.join(final_garbage)
mask_garbage = df['Original_EN'].astype(str).str.contains(pattern_regex, case=False, regex=True)

df_final = df[~mask_garbage].copy()
df_final.to_excel('Ready_For_Manual_Review.xlsx', index=False)

print(f"cleaned {len(df) - len(df_final)} final noise rows.")