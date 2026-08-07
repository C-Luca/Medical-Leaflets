import pandas as pd
import matplotlib.pyplot as plt
import os

# File path
file_path = 'complexity_scores.csv'

# Load the dataset
try:
    df = pd.read_csv(file_path)

    # List of numerical metrics to average
    metrics = [
        'word_count', 
        'sentence_count', 
        'average_words_per_sentence', 
        'average_word_length', 
        'complexity_score'
    ]

    # Calculate averages per language
    lang_averages = df.groupby('language')[metrics].mean().reset_index()

    # Define a fixed order for languages (alphabetical) to keep plots consistent
    fixed_lang_order = sorted(lang_averages['language'].unique())
    lang_averages['language'] = pd.Categorical(
        lang_averages['language'], 
        categories=fixed_lang_order, 
        ordered=True
    )
    lang_averages = lang_averages.sort_values('language')

    # Iterate through each metric and save as a separate PNG
    for metric in metrics:
        plt.figure(figsize=(10, 6))
        
        # Plot bars using the consistent language order
        plt.bar(
            lang_averages['language'].astype(str), 
            lang_averages[metric], 
            color='skyblue', 
            edgecolor='navy'
        )
        
        # Formatting
        clean_title = metric.replace("_", " ").title()
        plt.title(f'Average {clean_title} by Language', fontsize=14)
        plt.ylabel('Average Value')
        plt.xlabel('Language')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Save individual file
        output_name = f'avg_{metric}.png'
        plt.savefig(output_name)
        plt.close()
        print(f"Successfully saved: {output_name}")

except FileNotFoundError:
    print(f"Error: The file '{file_path}' was not found.")
except Exception as e:
    print(f"An error occurred: {e}")