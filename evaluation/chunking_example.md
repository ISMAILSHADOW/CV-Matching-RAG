# Chunking Strategy & Arabic NLP Normalization Breakdown

This document provides a practical demonstration of our data processing pipeline. It showcases how a raw unstructured Arabic CV is processed, normalized (using `camel_tools`), and systematically chunked using our `140 tokens / 30 token overlap` strategy.

## 1. Raw Text Extraction (From PyMuPDF)
*Document: `arabic_graphic_designer_cv.pdf`*

> أﺣﻤﺪ ﻣﺤﻤﺪ ﻧﺒﺬة ﻋﻨﻲ ﻣﺼﻤﻢ ﺟﺮاﻓﻴﻚ ﻣﺤﺘﺮف وﻣﺘﺨﺼﺺ ﻓﻲ ﻓﻨﻮن اﻟﺘﺨﻄﻴﻂ اﻹﺑﺪاﻋﻲ وﺗﺼﻤﻴﻢ اﻟﺠﺮاﻓﻴﻚ. ﺑﻔﻀﻞ ﻣﻬﺎراﺗﻲ اﻟﻔﻨﻴﺔ واﻹﺑﺪاﻋﻴﺔ، أﻗﻮم ﺑﺘﺤﻮﻳﻞ اﻷﻓﻜﺎر واﻟﻤﻔﺎﻫﻴﻢ إﻟﻰ ﻗﻄﻊ ﻓﻨﻴﺔ راﺋﻌﺔ. ﻋﻤﻠﻲ ﻳﺸﻤﻞ ﺗﺼﻤﻴﻢ اﻟﺸﻌﺎرات، واﻟﻤﻮاد اﻟﻤﻄﺒﻮﻋﺔ، واﻟﺮﺳﻮم اﻟﻤﺘﺤﺮﻛﺔ، وﻛﺬﻟﻚ ﺗﺠﻤﻴﻊ اﻟﺼﻮر واﻟﻤﻮاد اﻟﻤﺮﺋﻴﺔ ﻹﻧﺸﺎء ﺗﺼﺎﻣﻴﻢ اﺳﺘﺜﻨﺎﺋﻴﺔ. اﻟﺨﺒﺮات اﻟﻤﻬﻨﻴﺔ ﻳﻨﺎﻳﺮ 2022 - اﻵن اﺳﺘﻮدﻳﻮ ﻓﻨﻮن اﻟﻄﺒﺎﻋﺔ ﻣﺼﻤﻢ ﺟﺮاﻓﻴﻚ ﺧﺒﻴﺮ ﺗﻠﺨﺼﺖ ﻣﻬﺎﻣﻲ ﻓﻲ أﻋﻤﺎل اﻟﺘﺼﻤﻴﻢ واﻟﺘﺨﻄﻴﻂ. ﺗﻌﺪﻳﻞ اﻟﺼﻮر اﻻﻓﺘﺘﺎﺣﻴﺔ ﻟﻠﻌﻤﻼء واﻟﻤﺠﻼت. ﺗﺼﻤﻴﻢ ﻣﻨﺸﻮرات وﺳﺎﺋﻞ اﻟﺘﻮاﺻﻞ اﻻﺟﺘﻤﺎﻋﻲ. ﻳﻨﺎﻳﺮ 2018 - اﻛﺘﻮﺑﺮ 2021 اﺳﺘﻮدﻳﻮ ﻓﻨﻮن اﻟﻄﺒﺎﻋﺔ ﻣﺼﻤﻢ ﺟﺮاﻓﻴﻚ ﻣﺒﺘﺪئ. اﻟﻤﺮاﺟﻊ اﻟﻤﻬﻨﻴﺔ د. أﺣﻤﺪ اﻟﺴﻴﺪ ﺷﺮﻛﺔ اﻟﻮﻓﺎء ﻟﻠﺘﺼﻤﻴﻢ اﻟﺪاﺧﻠﻲ hello@reallygreatsite.com ﻣﺼﻤﻢ ﺟﺮاﻓﻴﻚ ﻣﻌﻠﻮﻣﺎت اﻟﺘﻮاﺻﻞ hello@reallygreatsite.com +123-456-7890 123 Anywhere St., Any City اﻟﺘﻌﻠﻴﻢ ﺟﺎﻣﻌﺔ اﻟﻘﺎﻫﺮة | 2015 - 2018 دﺑﻠﻮﻣﺔ ﻓﻲ ﻓﻨﻮن اﻟﻮﺳﺎﺋﻂ ﺟﺎﻣﻌﺔ ﺣﻠﻮان | 2012 - 2015 ﻣﺎﺟﺴﺘﻴﺮ ﻓﻰ ﻓﻨﻮن اﻟﻮﺳﺎﺋﻂ اﻟﻤﻬﺎرات ﺗﺼﻤﻴﻢ اﻟﺠﺮاﻓﻴﻚ اﻟﺮﺳﻢ اﻟﺘﺼﻮﻳﺮ اﻟﻔﻮﺗﻮﻏﺮاﻓﻲ اﻟﺮﺳﻮم اﻟﻤﺘﺤﺮﻛﺔ ﺗﺼﻮﻳﺮ ﻣﻘﺎﻃﻊ اﻟﻔﻴﺪﻳﻮ اﻟﺘﺨﻄﻴﻂ اﻟﻠﻐﺎت اﻟﻠﻐﺔ اﻟﻌﺮﺑﻴﺔ اﻟﻠﻐﺔ اﻻﻧﺠﻠﻴﺰﻳﺔ اﻟﻠﻐﺔ اﻻﻟﻤﺎﻧﻴﺔ. مشاريع إضافية: قمت بتصميم الهوية البصرية لشركة الأمل، مما أدى إلى زيادة التفاعل بنسبة 30 بالمئة. كما شاركت في حملة تسويقية لمستشفى الشفاء، وصممت اللوحات بالكامل. طورت واجهة المستخدم لتطبيق توصيل، مع التركيز على تحسين تجربة الاستخدام.

---

## 2. Chunking Execution (140 Words / 30 Word Overlap)
*Note: The text below demonstrates the output AFTER Arabic normalization (diacritics removed, letters unified) and appending the embedding prefix `"passage: "`.*

### Chunk 1 (Words 0 to 139)
**Prefix:** `passage: `
**Content:** احمد محمد نبذه عني مصمم جرافيك محترف ومتخصص في فنون التخطيط الابداعي وتصميم الجرافيك. بفضل مهاراتي الفنيه والابداعيه، اقوم بتحويل الافكار والمفاهيم الي قطع فنيه رائعه. عملي يشمل تصميم الشعارات، والمواد المطبوعه، والرسوم المتحركه، وكذلك تجميع الصور والمواد المرئيه لانشاء تصاميم استثنائيه. الخبرات المهنيه يناير 2022 - الان استوديو فنون الطباعه مصمم جرافيك خبير تلخصت مهامي في اعمال التصميم والتخطيط. تعديل الصور الافتتاحيه للعملاء والمجلات. تصميم منشورات وسائل التواصل الاجتماعي. يناير 2018 - اكتوبر 2021 استوديو فنون الطباعه مصمم جرافيك مبتدئ. المراجع المهنيه د. احمد السيد شركه الوفاء للتصميم الداخلي hello@reallygreatsite.com مصمم جرافيك معلومات التواصل hello@reallygreatsite.com +123-456-7890 123 Anywhere St., Any City التعليم جامعه القاهره | 2015 - 2018 دبلومه في فنون الوسائط جامعه حلوان | 2012 - 2015 ماجستير في فنون الوسائط المهارات تصميم الجرافيك الرسم التصوير الفوتوغرافي الرسوم المتحركه تصوير مقاطع الفيديو التخطيط اللغات اللغه العربيه اللغه الانجليزيه اللغه الالمانيه. مشاريع اضافيه: قمت بتصميم الهويه البصريه لشركه

### Chunk 2 (Words 110 to 164) - *Demonstrating the 30-word safety overlap*
**Prefix:** `passage: `
**Content:** جامعه القاهره | 2015 - 2018 دبلومه في فنون الوسائط جامعه حلوان | 2012 - 2015 ماجستير في فنون الوسائط المهارات تصميم الجرافيك الرسم التصوير الفوتوغرافي الرسوم المتحركه تصوير مقاطع الفيديو التخطيط اللغات اللغه العربيه اللغه الانجليزيه اللغه الالمانيه. مشاريع اضافيه: قمت بتصميم الهويه البصريه لشركه الامل، مما ادي الي زياده التفاعل بنسبه 30 بالمئه. كما شاركت في حمله تسويقيه لمستشفي الشفاء، وصممت اللوحات بالكامل. طورت واجهه المستخدم لتطبيق توصيل، مع التركيز علي تحسين تجربه الاستخدام.

---

## 3. Justification for Overlap Strategy
As shown above, Chunk 2 intentionally repeats the last ~30 words of Chunk 1 (starting from *"جامعه القاهره | 2015"*). This specific safety overlap mathematically guarantees that critical entity groups—such as a candidate's university name, graduation year, or a continuous list of skills—are not abruptly severed across vector boundaries, ensuring the LLM always receives complete contextual thoughts during retrieval.