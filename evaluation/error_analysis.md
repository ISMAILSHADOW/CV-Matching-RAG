# Phase 4: In-Depth Error Analysis & System Limitations

This document provides a detailed breakdown of the three edge cases identified during the empirical evaluation of the CV Matching RAG System, as required by Phase 4 of the project specifications.

---

## 1. Cross-Lingual Bias & Language Overfitting (Arabic Support Limitation)

**The Query:**
> مين من المرشحين عنده خبرة في تطوير تطبيقات الموبايل؟
*(Translation: Which candidates have experience in mobile app development?)*

**System Output:**
The system retrieved two Arabic CVs (System Design and E-marketing), and the LLM explicitly stated: *"من خلال تحليل السيرتين الذاتيتين، نجد أن هناك لا مرشحين يمتلكون خبرة في تطوير تطبيقات الموبايل"* (There are no candidates with mobile app development experience).

**Retrieved Sources:**
1. `سيرة ذاتية تصميم الأنظمة تصميم بسيط أبيض أسود.pdf` (System Design CV)
2. `سيرة_ذاتية_أبيض_ورمادي_بسيطة_لمدير_تسويق_إلكتروني.pdf` (Marketing CV)

**Architectural Analysis (Why it failed):**
This is a classic case of **Language Bias Overfitting**. While the embedding model (`multilingual-e5-base`) supports cross-lingual search, it heavily penalized English CVs that contained the exact semantic match ("Mobile Development"). The Vector Database favored chunks that perfectly matched the *language* of the query (Arabic) over chunks that matched the *semantic intent* (Mobile App Development). Consequently, highly relevant English engineering CVs were completely excluded from the `Top-K` context window.

---

## 2. Deductive Hallucination (The Chunking Trap)

**The Query:**
> What is the exact number of years of experience the candidate has using React and Node.js?

**System Output:**
The LLM retrieved CVs for candidates *Sajad Mahyaei* and *Anaflous*. The LLM attempted to calculate Sajad's experience stating: *"Sajad Mahyaei graduated in 2015... He has been working as a Front End Software Engineer since 2022... we can infer that he has been using these technologies for at least 2 years."*

**Retrieved Sources:**
- `Sajad-Mahyaei-Web-Dev.pdf` (Chunk containing graduation year 2015 and current role starting in 2022).
- `resume.pdf` (Anaflous's CV, containing tech stack but no dates).

**Architectural Analysis (Why it failed):**
This failure highlights the **Deductive Hallucination** caused by our rigid 140-word chunking strategy. The chunking process separated the candidate's exact project durations from the specific skill tags (React/Node.js). Deprived of the explicit number of years within the retrieved chunk, the LLM resorted to flawed deductive reasoning—subtracting dates (2024 - 2022) and tying graduation dates to technology usage. In an HR context, this type of algorithmic guessing is highly unsafe, proving that semantic chunk boundaries might be necessary over strict word-count limits for temporal queries.

---

## 3. Dense Embedding vs. Strict Boolean Retrieval

**The Query:**
> I need a candidate who explicitly knows BOTH Node.js AND AWS.

**System Output:**
The system retrieved candidates *Sami Alharbi* and *Anirudh Maiya*. However, the LLM's own analysis noted a failure: *"Although his [Anirudh's] CV mentions web development skills including Node.js... it does not provide any information about his experience with AWS."*

**Retrieved Sources:**
- `Resume-AnirudhMaiya.pdf` (Contains Node.js, Azure, Google Cloud... but *not* AWS).
- `resume (1).pdf` (Contains Node.js and AWS).

**Architectural Analysis (Why it failed):**
This demonstrates the fundamental limitation of **Dense Vector Embeddings in Boolean Logic**. The query explicitly demanded a strict intersection (`Node.js AND AWS`). However, vector similarity search (`Top-K` via Cosine/L2 distance) operates on overall semantic proximity, not keyword filtering. The embedding space found Anirudh's chunk highly relevant because it contained "Node.js" and various cloud technologies (Azure, GCP), scoring a high similarity metric despite completely missing the required "AWS" keyword. This proves that RAG systems for HR must combine Dense Vector Search with sparse retrieval algorithms (like BM25) to strictly enforce mandatory requirements.