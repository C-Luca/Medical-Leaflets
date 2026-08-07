import json
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, zscore
import os

json_files = [
    "C:\\Research\\Arheologie_FAC\\Data\\results_qwen2.5-1.5b.json",    
    "C:\\Research\\Arheologie_FAC\\Data\\results_euro-llm-1.7b.json",   
    "C:\\Research\\Arheologie_FAC\\Data\\results_minilingua-1b.json", 
]

OUTPUT_DIR = 'perplexity_plots'
os.makedirs(OUTPUT_DIR, exist_ok=True)

lang_families = {
    'en': 'Germanic', 'de': 'Germanic', 'nl': 'Germanic', 'da': 'Germanic', 
    'no': 'Germanic', 'is': 'Germanic', 'sv': 'Germanic', 'cv': 'Germanic',
    'fr': 'Romance', 'es': 'Romance', 'it': 'Romance', 'pt': 'Romance', 'ro': 'Romance',
    'pl': 'Slavic', 'cs': 'Slavic', 'sk': 'Slavic', 'sl': 'Slavic', 
    'bg': 'Slavic', 'hr': 'Slavic',
    'lt': 'Baltic', 'lv': 'Baltic',
    'el': 'Hellenic', 'hu': 'Uralic', 'fi': 'Uralic', 'et': 'Uralic'
}

data_list = []
try:
    for file in json_files:
        if os.path.exists(file):
            with open(file, 'r', encoding='utf-8') as f:
                content = json.load(f)
                model_name = content.get('model', 'Unknown')
                for entry in content.get('results', []):
                    data_list.append({
                        'Model': model_name,
                        'Medicine': entry.get('medicine'),
                        'Language': entry.get('language'),
                        'Perplexity': entry.get('perplexity'),
                        'Word_Count': entry.get('word_count'),
                        'Family': lang_families.get(entry.get('language'))
                    })
        else:
            print(f"Fișierul {file} nu există. Se sare peste el.")
except Exception as e:
    print(f"Eroare la citire: {e}")

if not data_list:
    raise ValueError("Nu s-au încărcat date!")

df = pd.DataFrame(data_list)

# Calcul Z-Score per Model și Limbă
df['PPL_Z_Score'] = df.groupby(['Model', 'Language'])['Perplexity'].transform(
    lambda x: zscore(x, nan_policy='omit')
)
df['Log_Perplexity'] = np.log1p(df['Perplexity'])

sns.set_theme(style="whitegrid")

def save_plot_and_note(filename, title):
    """Funcție helper pentru a salva graficul și explicația"""
    plt.title(title, fontsize=14, pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, filename), dpi=300)
    plt.close()

# Resource Bias
plt.figure(figsize=(16, 8))
sorted_langs = df.groupby('Language')['Perplexity'].median().sort_values().index
sns.boxplot(x='Language', y='Log_Perplexity', hue='Model', data=df, order=sorted_langs, palette="viridis")
save_plot_and_note("1_resource_bias.png", "Resource Bias Analysis: Log-Perplexity by Language")

# Heatmap families
pivot_family = df.groupby(['Model', 'Family'])['Perplexity'].median().reset_index()
pivot_family = pivot_family.pivot(index='Model', columns='Family', values='Perplexity')
plt.figure(figsize=(10, 6))
sns.heatmap(pivot_family, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=.5)
save_plot_and_note("2_family_bias_heatmap.png", "The 'Slavic Gap': Average Perplexity by Language Family")

# Spearman Correlation
df_pivot_corr = df.pivot_table(index=['Medicine', 'Language'], columns='Model', values='PPL_Z_Score').dropna()
if not df_pivot_corr.empty:
    plt.figure(figsize=(8, 6))
    corr_matrix = df_pivot_corr.corr(method='spearman')
    sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", vmin=-1, vmax=1)
    save_plot_and_note("3_model_agreement.png", "Spearman Rank Correlation between Models")

# Text length correlation
results_len = []
for model in unique_models:
    subset = df[df['Model'] == model]
    coef, p = spearmanr(subset['Perplexity'], subset['Word_Count'])
    results_len.append({'Model': model, 'Spearman_Correlation': coef, 'P_Value': p})

res_df = pd.DataFrame(results_len)
plt.figure(figsize=(8, 5))
sns.barplot(x='Model', y='Spearman_Correlation', data=res_df, hue='Model') 
plt.axhline(0, color='black', linewidth=1)
plt.ylim(-1, 1)
save_plot_and_note("5_length_correlation.png", "Bias Check: Correlation PPL vs Word Count")