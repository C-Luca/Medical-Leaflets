import csv
import sys
import regex

# Import YOUR existing functions
from complexity import (
    calculate_comprehension_complexity,
    tokenize_words,
    tokenize_sentences,
)

INPUT_CSV = "cleaned.csv"
OUTPUT_CSV = "complexity_scores.csv"

csv.field_size_limit(sys.maxsize)

def average_word_length(words):
    if not words:
        return 0.0
    return sum(len(w) for w in words) / len(words)


def process_row(row):
    medicine_name = row["medicine_name"]
    language = row["language"]
    text = row["text_content"]

    words = tokenize_words(text)
    sentences = tokenize_sentences(text)

    word_count = len(words)
    sentence_count = len(sentences)

    avg_words_per_sentence = (
        word_count / sentence_count if sentence_count > 0 else 0.0
    )

    avg_word_len = average_word_length(words)

    complexity_result = calculate_comprehension_complexity(text, language)

    return {
        "medicine_name": medicine_name,
        "language": language,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "average_words_per_sentence": round(avg_words_per_sentence, 2),
        "average_word_length": round(avg_word_len, 2),
        "complexity_score": round(complexity_result.score, 2),
        "score_interpretation": complexity_result.interpretation,
    }


def main():
    with open(INPUT_CSV, newline="", encoding="utf-8") as infile, open(
        OUTPUT_CSV, "w", newline="", encoding="utf-8"
    ) as outfile:

        reader = csv.DictReader(infile)
        fieldnames = [
            "medicine_name",
            "language",
            "word_count",
            "sentence_count",
            "average_words_per_sentence",
            "average_word_length",
            "complexity_score",
            "score_interpretation",
        ]

        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            try:
                result = process_row(row)
                writer.writerow(result)
            except Exception as e:
                print(
                    f"Error processing {row.get('medicine_name', 'UNKNOWN')}: {e}"
                )


if __name__ == "__main__":
    main()
