# Medical-Leaflets

### 1. 📊 Track 1: Multi-lingual Statistical Readability
- **English Pipeline**: Evaluates Flesch-Kincaid, Gunning Fog, Coleman-Liau, and ARI using `textstat`.
- **Multilingual Pipeline**: Custom tokenization and syllable-counting engine tailored to non-English EU languages using language-specific vowel sets and regex patterns.
- Maps continuous scores to standard qualitative verdicts (*Easy*, *Medium*, *Hard*, *Very Hard*).

### 2. 🧠 Track 2: Neural Perplexity & Artificial Complexity
- Measures language model perplexity (PPL) on a representative subset of **300 medicines (7,500 documents)**.
- Benchmarks three open-weights models:
  - `Qwen2.5-1.5B-Instruct` (Generalist model)
  - `MiniLingua-1B` (Compact multilingual model)
  - `EuroLLM-1.7B` (Specialized Euro-centric model)
- Applies **Z-Score Normalization per language** to eliminate cross-lingual tokenizer length bias.

### 3. 📈 Track 3: Statistical vs. Neural Correlation Analysis
- Evaluates the relationship between classical readability scores and neural perplexity.
- Uncovers **Simpson's Paradox**: while global correlation is weakly negative ($r = -0.27$), within-language correlations are consistently positive ($r = +0.32$ for English).

### 4. 🔍 Track 4: Automated Quality Assurance & Phrase Alignment (LaBSE)
- Uses **Language-agnostic BERT Sentence Embeddings (LaBSE)** to align English-Romanian sentence pairs.
- Implements a 3-level cleaning pipeline to strip administrative metadata (e.g., local representative contacts, batch numbers, Braille tags).
- Flagged missing safety information where cosine similarity fell below the strict threshold ($< 0.50$).

---

## 📁 Dataset Summary

- **Source**: European Medicines Agency (EMA) website.
- **Scale**: ~1,500 unique medicinal products.
- **Coverage**: 26 European languages.
- **Total Leaflets Parsed**: **37,867 documents** available in structured JSON & CSV formats.
- **Extraction Tools**: PyMuPDF (`fitz`), custom regex, NLTK.

---

## 📊 Key Findings & Results

1. **High Baseline Complexity**: Overwhelmingly, medical leaflets are categorized as **"Hard" or "Very Hard"**, confirming that official compliance does not ensure human readability.
2. **Resource Bias in Generalist LLMs**: Generalist models (Qwen, MiniLingua) exhibit high perplexity on low-resource, Baltic (Latvian, Lithuanian), Uralic (Estonian, Hungarian), and Slavic languages.
3. **EuroLLM Robustness**: `EuroLLM-1.7B` maintains stable perplexity ($\approx 3.5$) across all EU language families and shows near-zero document length bias ($r = 0.08$).
4. **Omission of Critical Safety Warnings**:
   - **Duloxetine Lilly**: An English warning regarding persistent sexual dysfunction after treatment cessation was completely missing in the Romanian translation.
   - **Livtencity**: The English safety warning "Do not take a double dose to make up for a forgotten dose" was omitted in the Romanian leaflet.
   - **Beromun**: Discrepancies found in latex/allergen packaging notifications across language versions.

---
