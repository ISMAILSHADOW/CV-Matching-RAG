## 1. Cross-Lingual Bias

**The Query:**
> مين من المرشحين عنده خبرة في تطوير تطبيقات الموبايل؟
*(Translation: Which candidates have experience in mobile app development?)*

**System Output:**
The system retrieved two Arabic CVs (System Design and E-marketing), and the LLM explicitly stated: *"من خلال تحليل السيرتين الذاتيتين، نجد أن هناك لا مرشحين يمتلكون خبرة في تطوير تطبيقات الموبايل"* (There are no candidates with mobile app development experience).

**Retrieved Sources:**
1. `‫كريم‬‫ ذو‬ ‫الفقار` (System Design CV)
2. `‫أميرة‬‫محمود` (Marketing CV)

**Architectural Analysis:**
This is a classic case of **Language Bias Overfitting**. While the embedding model (`multilingual-e5-base`) supports cross-lingual search, it heavily penalized English CVs that contained the exact semantic match ("Mobile Development"). The Vector Database favored chunks that perfectly matched the *language* of the query (Arabic) over chunks that matched the *semantic intent* (Mobile App Development). Consequently, highly relevant English engineering CVs were completely excluded from the `Top-K` context window.

---

## 2. Semantic mismatch

**The Query:** 
> Looking for a candidate with experience in cybersecurity and ethical hacking.

**System Output:** 
The system failed to retrieve the highly relevant CV for Ismail Gamal, likely returning irrelevant candidates or stating no match was found.

**Retrieved Sources:**
* Missed Target: `Ismail Gamal.pdf` (Contains terms like "security research" and "bug bounty hunting", but lacks the exact phrases "cybersecurity" or "ethical hacking").

**Architectural Analysis (Why it failed):** 
This is caused by a Semantic Gap in the Embedding Space. General embedding models often fail to map broad categories ("ethical hacking") to specific industry jargon ("bug bounty"). Because these conceptually related terms occupy separate dimensional spaces, their similarity score is too low to be in the `Top-K`.

---

## 3. Unable to follow strict boolean operators.

**The Query:**
> I need a candidate who explicitly knows BOTH Node.js AND AWS.

**System Output:**
The system retrieved candidates *Sami Alharbi* and *Anirudh Maiya*. However, the LLM's own analysis noted a failure: *"Although his [Anirudh's] CV mentions web development skills including Node.js... it does not provide any information about his experience with AWS."*

**Retrieved Sources:**
- `Anirudh Maiya.pdf` (Contains Node.js, Azure, Google Cloud... but *not* AWS).
- `Sami Alharb.pdf` (Contains Node.js and AWS).

**Architectural Analysis (Why it failed):** 
This highlights the limitation of **Dense Vector Embeddings with Boolean Logic**. Vector similarity operates on overall semantic proximity, not strict keyword filtering. A chunk containing "Node.js" alongside related cloud technologies (Azure, GCP) achieved a high similarity score, bypassing the strict requirement for the exact "AWS" keyword.