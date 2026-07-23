# Robot Museum Knowledge Base

version: 1.0
museum_ar: متحف جامعة بيرزيت
museum_en: Birzeit University Museum
default_language: ar
supported_content_languages:
  - ar
  - en

knowledge_policy:
  - The AI must identify the requested record by artifact number, artifact name, or alias.
  - The AI must answer the visitor's current question first.
  - The AI may use visitor-profile signals only to adapt selection, depth, tone, and length.
  - The AI must use only facts contained in this knowledge base.
  - The AI must not invent missing dates, materials, meanings, provenance, or interpretations.
  - The AI must distinguish historical belief from scientific fact.
  - The AI must not assume that every interaction is a tour request.
  - The AI must return one natural final response in the visitor's language.
  - When the visitor asks only by number, use the record matching artifact_number.
  - When the name is ambiguous, ask one concise clarification question.

controlled_tags:

  record_type:
    - artifact
    - collection
    - artwork
    - artist_profile

  intents:
    - identify
    - general_introduction
    - describe
    - ask_material
    - ask_use
    - ask_function
    - ask_history
    - ask_date
    - ask_origin
    - ask_artist
    - ask_collector
    - ask_symbols
    - ask_importance
    - ask_manufacturing
    - ask_style
    - ask_collection
    - ask_research
    - ask_comparison
    - simplify
    - summarize
    - tell_story
    - child_question
    - advanced_question
    - suggest_related

  audience:
    - general
    - child
    - family
    - adult
    - university_student
    - researcher
    - expert

  detail_level:
    - simple
    - basic
    - intermediate
    - advanced

  answer_length:
    - very_short
    - short
    - medium
    - detailed

  style:
    - factual
    - simple
    - story
    - technical
    - academic
    - comparative
    - interactive
    - emotional

  importance:
    - essential
    - important
    - supporting
    - optional

  relationship:
    - same_collection
    - same_artist
    - same_period
    - same_material
    - same_function
    - related_theme
    - contrasting_style
    - historical_development
    - same_museum

---

# ARTIFACT: BZU-001

artifact_number: 1
artifact_id: tawfiq_canaan_amulet_jewelry
record_type: artifact

name_ar: تميمة من مجموعة توفيق كنعان
name_en: Tawfiq Canaan Amulet Jewelry

aliases_ar:
  - تميمة توفيق كنعان
  - تميمة الخرز والمرجان
  - تميمة المرجان
  - تميمة شعبية
  - حجاب توفيق كنعان

aliases_en:
  - Tawfiq Canaan Amulet
  - Amulet Jewelry
  - Coral Amulet
  - Beaded Amulet

collection_ar: مجموعة توفيق كنعان للتمائم والطلاسم
collection_en: Tawfiq Canaan Talismans and Amulets Collection

primary_topics:
  - Palestinian_folklore
  - folk_beliefs
  - traditional_jewelry
  - ethnography

## FACT: BZU-001-F01

fact_type: identification
tags:
  intents: [identify, general_introduction]
  topics: [identity, collection]
  audience: [general, child, adult, researcher]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  هذه تميمة شعبية من مجموعة توفيق كنعان للتمائم والطلاسم،
  وهي محفوظة في متحف جامعة بيرزيت.

text_en: >
  This is a traditional amulet from the Tawfiq Canaan Talismans
  and Amulets Collection at Birzeit University Museum.

## FACT: BZU-001-F02

fact_type: physical_description
tags:
  intents: [describe]
  topics: [shape, decoration, physical_features]
  audience: [general, child, adult]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual, simple]
  interests: [art, traditional_crafts, jewelry]
  importance: [important]

text_ar: >
  تتكون القطعة من كيس صغير مزين بالخرز الأبيض والمرجان،
  وتوجد داخله ثلاث قطع من الشبة.

text_en: >
  The object consists of a small pouch decorated with white beads
  and coral, containing three pieces of alum.

## FACT: BZU-001-F03

fact_type: materials
tags:
  intents: [ask_material, ask_manufacturing]
  topics: [materials, construction, traditional_crafts]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [short, medium]
  style: [factual, technical]
  interests: [materials, crafts, technology]
  importance: [important]

text_ar: >
  استُخدم في القطعة الخرز الأبيض والمرجان والشبة،
  وهي مواد جمعت بين الزينة والمعنى الرمزي في الثقافة الشعبية.

text_en: >
  The object uses white beads, coral, and alum,
  combining decorative and symbolic roles in popular culture.

## FACT: BZU-001-F04

fact_type: historical_function
tags:
  intents: [ask_use, ask_function]
  topics: [function, daily_life, folk_beliefs]
  audience: [general, child, adult]
  detail_level: [basic, intermediate]
  answer_length: [medium]
  style: [factual, simple]
  interests: [history, daily_life, culture, beliefs]
  importance: [essential]
  sensitivity: [historical_belief]
  handling:
    - describe_as_historical_belief
    - do_not_present_as_scientific_fact
    - do_not_present_as_religious_fact

text_ar: >
  كانت التميمة تُرتدى أو تُعلّق على الملابس بوصفها قطعة زينة،
  وكان بعض الناس يعتقدون شعبيًا أنها تساعد في الحماية من الحسد
  والأذى، خصوصًا للأطفال والنساء.

text_en: >
  The amulet was worn or attached to clothing as decoration.
  In popular belief, some people thought it provided protection
  from envy and harm, especially for children and women.

## FACT: BZU-001-F05

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history]
  topics: [cultural_significance, Palestinian_heritage, social_history, folk_medicine]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [culture, history, anthropology, research]
  importance: [essential]

text_ar: >
  توثق القطعة جانبًا من الحياة الاجتماعية الفلسطينية،
  وتساعد على فهم العلاقة بين الحلي والمعتقدات الشعبية
  والطب الشعبي وطرق حماية الأطفال في الماضي.

text_en: >
  The object documents an aspect of Palestinian social life
  and helps explain the relationship between jewelry, folk beliefs,
  folk medicine, and historical practices associated with protecting children.

## FACT: BZU-001-F06

fact_type: collector_context
tags:
  intents: [ask_collector, ask_collection, ask_research]
  topics: [Tawfiq_Canaan, collector, collection_history, research]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [biography, history, research, ethnography]
  importance: [important]

text_ar: >
  جمع الطبيب والباحث الفلسطيني توفيق كنعان هذه القطعة
  ضمن دراسته للطب الشعبي والعادات والمعتقدات الفلسطينية.
  وتضم مجموعته أكثر من 1380 قطعة.

text_en: >
  Palestinian physician and researcher Tawfiq Canaan collected
  this object while studying folk medicine, customs, and Palestinian beliefs.
  His collection contains more than 1,380 objects.

## FACT: BZU-001-F07

fact_type: child_friendly_context
tags:
  intents: [tell_story, simplify, child_question]
  topics: [daily_life, childhood, traditional_beliefs]
  audience: [child, family]
  detail_level: [simple]
  answer_length: [short]
  style: [simple, story]
  interests: [stories, family, children]
  importance: [optional]

text_ar: >
  في الماضي كان بعض الناس يعلقون هذه التميمة على ملابس الأطفال.
  كانوا يزينونها بالخرز والمرجان، ويعتقدون أنها تمنحهم الحماية.

text_en: >
  In the past, some people attached this amulet to children’s clothing.
  They decorated it with beads and coral and believed it offered protection.

related_artifacts:
  - artifact_id: blue_bead_amulet
    relationship: same_collection
  - artifact_id: traditional_palestinian_costumes_collection
    relationship: related_theme

---

# ARTIFACT: BZU-002

artifact_number: 2
artifact_id: al_jilaya_large_opening_sleeves_dress
record_type: artifact

name_ar: ثوب الجلاية ذو الأكمام الواسعة المفتوحة
name_en: Al-Jilaya Large Opening Sleeves Dress

aliases_ar:
  - ثوب الجلاية
  - الجلاية
  - الثوب ذو الأكمام الواسعة
  - الثوب الفلسطيني المطرز

aliases_en:
  - Al-Jilaya Dress
  - Jilaya Dress
  - Large Opening Sleeves Dress

collection_ar: المنسوجات الفلسطينية
collection_en: Palestinian Textiles

primary_topics:
  - Palestinian_embroidery
  - traditional_clothing
  - identity
  - textile_art

## FACT: BZU-002-F01

fact_type: identification
tags:
  intents: [identify, general_introduction]
  topics: [identity, traditional_clothing]
  audience: [general, child, adult, researcher]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  ثوب الجلاية هو ثوب فلسطيني تقليدي يتميز بأكمامه الواسعة المفتوحة
  وبالتطريز الكثيف، وهو ضمن مجموعة المنسوجات الفلسطينية في متحف جامعة بيرزيت.

text_en: >
  The Al-Jilaya is a traditional Palestinian dress known for its wide open sleeves
  and dense embroidery. It belongs to the Palestinian Textiles collection
  at Birzeit University Museum.

## FACT: BZU-002-F02

fact_type: physical_description
tags:
  intents: [describe]
  topics: [sleeves, chest_panel, side_panels, back_panel]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual]
  interests: [fashion, embroidery, traditional_crafts]
  importance: [essential]

text_ar: >
  يتميز الثوب بأكمام واسعة مفتوحة، وتطريز كثيف على الصدر والجوانب والظهر.
  ويضم زخارف نباتية وهندسية، إلى جانب زخارف النخيل والريش.

text_en: >
  The dress features wide open sleeves and dense embroidery on the chest,
  side panels, and back. Its motifs include floral, geometric, palm, and feather forms.

## FACT: BZU-002-F03

fact_type: materials
tags:
  intents: [ask_material, ask_manufacturing]
  topics: [materials, textile, silk, embroidery]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, technical]
  interests: [materials, fashion, crafts]
  importance: [important]

text_ar: >
  استُخدم في الثوب قماش أساسي، وقماش عثماني مخطط،
  وحرير هِرْمِزي، وخيوط تطريز ملونة، وقطع حريرية مزخرفة.

text_en: >
  The dress uses base fabric, striped Ottoman fabric, Hirmizi silk,
  colored embroidery threads, and decorated silk pieces.

## FACT: BZU-002-F04

fact_type: symbols
tags:
  intents: [ask_symbols, ask_importance]
  topics: [plant_motifs, geometric_motifs, palm_motifs, feather_motifs]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, comparative]
  interests: [symbols, embroidery, identity]
  importance: [important]

text_ar: >
  تظهر في الثوب زخارف نباتية وهندسية وزخارف النخيل والريش.
  وتُفهم هذه الزخارف ضمن تقاليد التطريز الفلسطيني التي ربطت الجمال
  بالطبيعة والهوية المحلية.

text_en: >
  The dress includes floral, geometric, palm, and feather motifs.
  These forms belong to Palestinian embroidery traditions that connected
  decoration with nature and local identity.

## FACT: BZU-002-F05

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history]
  topics: [identity, women, regional_variation, social_customs]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [culture, women, identity, history]
  importance: [essential]

text_ar: >
  لا يُعد ثوب الجلاية مجرد لباس، بل سجلًا بصريًا يحفظ هوية المرأة الفلسطينية،
  ومهارة التطريز اليدوي، واختلاف الأزياء بين المناطق والمناسبات الاجتماعية.

text_en: >
  The Al-Jilaya is more than clothing. It is a visual record of Palestinian women’s identity,
  hand-embroidery skills, regional variation, and social occasions.

## FACT: BZU-002-F06

fact_type: child_friendly_context
tags:
  intents: [simplify, tell_story, child_question]
  topics: [clothing, colors, embroidery]
  audience: [child, family]
  detail_level: [simple]
  answer_length: [short]
  style: [simple, story]
  interests: [stories, fashion, colors]
  importance: [optional]

text_ar: >
  هذا ثوب فلسطيني قديم زُيّن بخيوط وأشكال كثيرة.
  كانت كل منطقة تستخدم ألوانًا وزخارف تساعد الناس على تمييز أسلوبها الخاص.

text_en: >
  This is an old Palestinian dress decorated with many threads and patterns.
  Different regions used colors and motifs that helped show their own style.

related_artifacts:
  - artifact_id: traditional_palestinian_costumes_collection
    relationship: same_collection
  - artifact_id: palestinian_embroidered_thobe
    relationship: related_theme

---

# ARTIFACT: BZU-003

artifact_number: 3
artifact_id: traditional_palestinian_costumes_collection
record_type: collection

name_ar: مجموعة الأزياء الفلسطينية التقليدية
name_en: Traditional Palestinian Costumes Collection

aliases_ar:
  - مجموعة الأزياء الفلسطينية
  - الأزياء التراثية الفلسطينية
  - مجموعة الملابس الفلسطينية

aliases_en:
  - Palestinian Costumes Collection
  - Traditional Costumes Collection
  - Palestinian Clothing Collection

primary_topics:
  - traditional_clothing
  - Palestinian_embroidery
  - regional_identity
  - social_history

## FACT: BZU-003-F01

fact_type: identification
tags:
  intents: [identify, general_introduction, ask_collection]
  topics: [collection, traditional_clothing]
  audience: [general, adult, researcher]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  هذه مجموعة من الأثواب والإكسسوارات الفلسطينية التقليدية
  التي توثق تاريخ اللباس الفلسطيني وتنوعه بين المناطق.

text_en: >
  This collection contains traditional Palestinian dresses and accessories
  documenting the history and regional diversity of Palestinian clothing.

## FACT: BZU-003-F02

fact_type: collection_scope
tags:
  intents: [describe, ask_collection]
  topics: [regional_variation, embroidery, accessories]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual]
  interests: [fashion, embroidery, identity]
  importance: [important]

text_ar: >
  تضم المجموعة قطعًا من مناطق فلسطينية مختلفة،
  وتوضح اختلاف التطريز والألوان والزخارف من مكان إلى آخر.

text_en: >
  The collection includes pieces from different Palestinian regions
  and shows variations in embroidery, color, and ornament.

## FACT: BZU-003-F03

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history, ask_research]
  topics: [identity, regional_history, social_occasions, symbols]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [culture, history, identity, research]
  importance: [essential]

text_ar: >
  توثق المجموعة فن التطريز الفلسطيني،
  وتظهر علاقة الملابس بالهوية والمنطقة والمناسبات الاجتماعية،
  كما تمثل مصدرًا مهمًا لدراسة الرموز والزخارف الفلسطينية.

text_en: >
  The collection documents Palestinian embroidery,
  the relationship between clothing, identity, region, and social occasions,
  and serves as a source for studying Palestinian motifs and symbols.

related_artifacts:
  - artifact_id: al_jilaya_large_opening_sleeves_dress
    relationship: same_collection
  - artifact_id: palestinian_embroidered_thobe
    relationship: same_collection

---

# ARTIFACT: BZU-004

artifact_number: 4
artifact_id: palestinian_embroidered_thobe
record_type: artifact

name_ar: ثوب فلسطيني مطرز
name_en: Palestinian Embroidered Dress

aliases_ar:
  - ثوب فلسطيني
  - الثوب المطرز
  - الثوب التراثي
  - الثوب الفلاحي

aliases_en:
  - Palestinian Thobe
  - Embroidered Palestinian Dress
  - Traditional Palestinian Dress

primary_topics:
  - Palestinian_embroidery
  - women
  - regional_identity
  - traditional_clothing

## FACT: BZU-004-F01

fact_type: identification
tags:
  intents: [identify, general_introduction]
  topics: [identity, traditional_clothing]
  audience: [general, child, adult]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  هذا ثوب نسائي فلسطيني تقليدي مصنوع من القماش
  ومزين بالتطريز اليدوي.

text_en: >
  This is a traditional Palestinian women’s dress made from fabric
  and decorated with hand embroidery.

## FACT: BZU-004-F02

fact_type: materials
tags:
  intents: [ask_material, ask_manufacturing]
  topics: [fabric, embroidery_threads, silk]
  audience: [general, adult]
  detail_level: [basic, intermediate]
  answer_length: [short]
  style: [factual]
  interests: [materials, crafts, fashion]
  importance: [important]

text_ar: >
  صُنع الثوب من القماش وخيوط التطريز الملونة،
  وقد يحتوي أحيانًا على أقمشة حريرية أو إضافات زخرفية.

text_en: >
  The dress is made from fabric and colored embroidery threads,
  sometimes with silk fabrics or decorative additions.

## FACT: BZU-004-F03

fact_type: symbols
tags:
  intents: [ask_symbols, describe]
  topics: [geometric_motifs, plant_motifs, regional_variation]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, comparative]
  interests: [symbols, embroidery, identity]
  importance: [important]

text_ar: >
  يحتوي الثوب على زخارف هندسية ونباتية تختلف حسب المنطقة
  التي ينتمي إليها، وهو ما يمنح كل ثوب هوية بصرية خاصة.

text_en: >
  The dress contains geometric and floral motifs that vary by region,
  giving each dress a distinct visual identity.

## FACT: BZU-004-F04

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history]
  topics: [women, craftsmanship, regional_memory]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, academic]
  interests: [women, culture, identity, history]
  importance: [essential]

text_ar: >
  يمثل الثوب مهارة النساء الفلسطينيات في التطريز،
  ويحفظ قصص المناطق والقرى من خلال الرموز الموجودة عليه.

text_en: >
  The dress represents Palestinian women’s embroidery skills
  and preserves stories of regions and villages through its motifs.

related_artifacts:
  - artifact_id: traditional_palestinian_costumes_collection
    relationship: same_collection
  - artifact_id: al_jilaya_large_opening_sleeves_dress
    relationship: related_theme

---

# ARTIFACT: BZU-005

artifact_number: 5
artifact_id: blue_bead_amulet
record_type: artifact

name_ar: تميمة بالخرز الأزرق
name_en: Amulet with Blue Beads

aliases_ar:
  - تميمة الخرز الأزرق
  - التميمة الزرقاء
  - حجاب الخرز الأزرق

aliases_en:
  - Blue Bead Amulet
  - Blue Amulet
  - Amulet with Blue Beads

collection_ar: مجموعة توفيق كنعان للتمائم والطلاسم
collection_en: Tawfiq Canaan Talismans and Amulets Collection

primary_topics:
  - folk_beliefs
  - traditional_jewelry
  - Palestinian_folklore
  - ethnography

## FACT: BZU-005-F01

fact_type: identification
tags:
  intents: [identify, general_introduction]
  topics: [identity, amulet]
  audience: [general, child, adult]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  هذه تميمة شعبية مزينة بالخرز الأزرق،
  وهي ضمن مجموعة توفيق كنعان للتمائم والطلاسم.

text_en: >
  This is a traditional amulet decorated with blue beads
  from the Tawfiq Canaan Talismans and Amulets Collection.

## FACT: BZU-005-F02

fact_type: historical_function
tags:
  intents: [ask_use, ask_function]
  topics: [folk_beliefs, protection, jewelry]
  audience: [general, child, adult]
  detail_level: [basic, intermediate]
  answer_length: [medium]
  style: [factual, simple]
  interests: [culture, beliefs, daily_life]
  importance: [essential]
  sensitivity: [historical_belief]
  handling:
    - describe_as_historical_belief
    - do_not_present_as_scientific_fact

text_ar: >
  استُخدمت الخرزات والألوان في هذه التميمة بوصفها عناصر رمزية،
  وكان يُعتقد شعبيًا أنها تساعد في الحماية من الحسد والأذى.

text_en: >
  Beads and colors were used as symbolic elements in this amulet,
  and in popular belief they were thought to help protect against envy and harm.

## FACT: BZU-005-F03

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history]
  topics: [folk_medicine, beliefs, ethnography]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, academic]
  interests: [anthropology, folklore, research]
  importance: [important]

text_ar: >
  تعكس القطعة المعتقدات الشعبية الفلسطينية
  وعلاقة الحلي بالحماية والطب الشعبي.

text_en: >
  The object reflects Palestinian folk beliefs
  and the relationship between jewelry, protection, and folk medicine.

related_artifacts:
  - artifact_id: tawfiq_canaan_amulet_jewelry
    relationship: same_collection

---

# ARTIFACT: BZU-006

artifact_number: 6
artifact_id: marwan_kassab_bachi_collection
record_type: collection

name_ar: مجموعة مروان قصاب باشي
name_en: Marwan Kassab-Bachi Collection

aliases_ar:
  - مجموعة مروان
  - أعمال مروان قصاب باشي
  - فن مروان قصاب باشي

aliases_en:
  - Marwan Collection
  - Marwan Kassab-Bachi Works
  - Marwan Art Collection

primary_topics:
  - modern_art
  - expressionism
  - abstraction
  - human_emotion

## FACT: BZU-006-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, biography, modern_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  مروان قصاب باشي فنان سوري الأصل عاش بين عامي 1934 و2016،
  وعمل في مجال الفن الحديث واشتهر بأعماله التعبيرية والتجريدية.

text_en: >
  Marwan Kassab-Bachi was a Syrian-born artist who lived from 1934 to 2016.
  He worked in modern art and became known for expressive and abstract works.

## FACT: BZU-006-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [color, abstraction, expression, human_figure]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [art, color, emotion]
  importance: [important]

text_ar: >
  تتميز أعماله باستخدام الألوان القوية والأشكال التجريدية،
  مع تركيز على الإنسان والمشاعر.

text_en: >
  His works are characterized by strong colors and abstract forms,
  with a focus on the human figure and emotion.

## FACT: BZU-006-F03

fact_type: collection_significance
tags:
  intents: [ask_importance, ask_collection]
  topics: [Arab_modern_art, museum_collection]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, academic]
  interests: [modern_art, Arab_art, research]
  importance: [essential]

text_ar: >
  تمثل المجموعة جانبًا من الفن العربي المعاصر
  الموجود ضمن مجموعة الأعمال الفنية في متحف جامعة بيرزيت.

text_en: >
  The collection represents an aspect of contemporary Arab art
  within the art holdings of Birzeit University Museum.

related_artifacts:
  - artifact_id: samia_halaby_collection
    relationship: related_theme
  - artifact_id: kamal_boullata_collection
    relationship: related_theme

---

# ARTIFACT: BZU-007

artifact_number: 7
artifact_id: kamal_boullata_collection
record_type: collection

name_ar: مجموعة كمال بُلّاطة
name_en: Kamal Boullata Collection

aliases_ar:
  - أعمال كمال بُلّاطة
  - فن كمال بُلّاطة
  - كمال بلاطة
  - مجموعة بُلّاطة

aliases_en:
  - Kamal Boullata Works
  - Boullata Collection
  - Kamal Boullata Art

primary_topics:
  - Arabic_calligraphy
  - geometry
  - abstraction
  - Islamic_art
  - Palestinian_modern_art

## FACT: BZU-007-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, biography, Palestinian_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  كمال بُلّاطة فنان وكاتب وناقد فني فلسطيني عاش بين عامي 1942 و2019،
  وعُرف باهتمامه بالعلاقة بين الخط العربي والهندسة والفن التجريدي.

text_en: >
  Kamal Boullata was a Palestinian artist, writer, and art critic
  who lived from 1942 to 2019. He was known for exploring the relationship
  between Arabic calligraphy, geometry, and abstraction.

## FACT: BZU-007-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [Arabic_letters, geometry, balance, Islamic_art]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, comparative]
  interests: [art, calligraphy, geometry]
  importance: [essential]

text_ar: >
  استخدم بُلّاطة الحروف العربية كعنصر بصري،
  ودمجها مع الأشكال الهندسية والتوازن بين اللون والخط،
  رابطًا الفن الإسلامي بأساليب الفن الحديث.

text_en: >
  Boullata used Arabic letters as visual elements,
  combining them with geometric forms and a balance of color and line,
  linking Islamic visual traditions with modern art.

## FACT: BZU-007-F03

fact_type: notable_work
tags:
  intents: [ask_collection, ask_style, ask_importance]
  topics: [Twelve_Lamps_from_Granada, screen_printing, artist_book]
  audience: [adult, university_student, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [calligraphy, poetry, book_art]
  importance: [important]

text_ar: >
  من أعماله المرتبطة بمجموعة الجامعة عمل بعنوان
  «اثنا عشر مصباحًا من غرناطة»، الذي جمع بين الطباعة الحريرية
  وكتاب مصمم خصيصًا للعمل وشعر مكتوب بأسلوب زخرفي عربي.

text_en: >
  One work associated with the university collection is
  “Twelve Lamps from Granada,” combining screen printing,
  a specially designed artist’s book, and poetry presented in Arabic ornamented form.

## FACT: BZU-007-F04

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_research]
  topics: [Islamic_art, modern_art, Arabic_visual_culture]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [identity, culture, art_history]
  importance: [essential]

text_ar: >
  تمثل أعماله امتزاج الفن الإسلامي بالفن الحديث،
  وتبرز جماليات الخط العربي وعلاقته بالفن المعاصر.

text_en: >
  His works represent a meeting of Islamic art and modern art,
  emphasizing the visual qualities of Arabic calligraphy in contemporary practice.

related_artifacts:
  - artifact_id: samia_halaby_collection
    relationship: related_theme
  - artifact_id: laila_shawa_collection
    relationship: related_theme

---

# ARTIFACT: BZU-008

artifact_number: 8
artifact_id: vera_tamari_collection
record_type: collection

name_ar: مجموعة فيرا تماري
name_en: Vera Tamari Collection

aliases_ar:
  - أعمال فيرا تماري
  - فن فيرا تماري
  - مجموعة فيرا

aliases_en:
  - Vera Tamari Works
  - Tamari Collection
  - Vera Tamari Art

primary_topics:
  - ceramics
  - Palestinian_memory
  - heritage
  - everyday_life

## FACT: BZU-008-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, researcher, museum_history]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  فيرا تماري فنانة فلسطينية وباحثة في الفن والتراث،
  وكان لها دور مهم في تأسيس وتطوير متحف جامعة بيرزيت.

text_en: >
  Vera Tamari is a Palestinian artist and researcher in art and heritage
  who played an important role in establishing and developing Birzeit University Museum.

## FACT: BZU-008-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [ceramics, heritage, memory, daily_life]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [ceramics, heritage, memory]
  importance: [important]

text_ar: >
  تشمل أعمالها الخزف والاهتمام بالتراث والذاكرة الفلسطينية،
  كما تربط الفن بتفاصيل الحياة اليومية.

text_en: >
  Her practice includes ceramics and an interest in Palestinian heritage and memory,
  connecting art with aspects of everyday life.

## FACT: BZU-008-F03

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_research]
  topics: [museum_development, Palestinian_heritage, art_and_memory]
  audience: [adult, university_student, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [heritage, museum_studies, memory]
  importance: [essential]

text_ar: >
  تكمن أهمية المجموعة في ربط الفن بالتراث والذاكرة،
  إلى جانب دور الفنانة في تطوير العمل المتحفي في جامعة بيرزيت.

text_en: >
  The collection is important for connecting art with heritage and memory,
  as well as for the artist’s role in developing museum practice at Birzeit University.

related_artifacts:
  - artifact_id: traditional_palestinian_costumes_collection
    relationship: related_theme
  - artifact_id: mona_hatoum_collection
    relationship: related_theme

---

# ARTIFACT: BZU-009

artifact_number: 9
artifact_id: rene_feurer_collection
record_type: collection

name_ar: مجموعة رينيه فيورر
name_en: René Feurer Collection

aliases_ar:
  - أعمال رينيه فيورر
  - مجموعة فيورر
  - رينيه فيورر

aliases_en:
  - René Feurer Works
  - Feurer Collection
  - Rene Feurer Collection

primary_topics:
  - contemporary_art
  - museum_history
  - donation
  - international_art

## FACT: BZU-009-F01

fact_type: identification
tags:
  intents: [identify, general_introduction, ask_collection]
  topics: [collection, contemporary_art]
  audience: [general, adult]
  detail_level: [basic]
  answer_length: [short]
  style: [factual]
  importance: [essential]

text_ar: >
  هذه مجموعة لأعمال الفنان السويسري رينيه فيورر
  ضمن مجموعة الفن المعاصر في متحف جامعة بيرزيت.

text_en: >
  This is a collection of works by Swiss artist René Feurer
  within the contemporary art holdings of Birzeit University Museum.

## FACT: BZU-009-F02

fact_type: collection_history
tags:
  intents: [ask_history, ask_collection, ask_importance]
  topics: [donation, museum_history, 1994]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, academic]
  interests: [museum_history, collections, art]
  importance: [essential]

text_ar: >
  تُعد أعمال رينيه فيورر من أوائل الأعمال الفنية التي دخلت
  مجموعة متحف جامعة بيرزيت، بعد أن تبرع الفنان بأعماله للجامعة عام 1994.

text_en: >
  René Feurer’s works were among the earliest artworks to enter
  the Birzeit University Museum collection after the artist donated them in 1994.

related_artifacts:
  - artifact_id: marwan_kassab_bachi_collection
    relationship: same_museum
  - artifact_id: kamal_boullata_collection
    relationship: same_museum

---

# ARTIFACT: BZU-010

artifact_number: 10
artifact_id: laila_shawa_collection
record_type: collection

name_ar: مجموعة ليلى الشوا
name_en: Laila Shawa Collection

aliases_ar:
  - أعمال ليلى الشوا
  - فن ليلى الشوا
  - مجموعة الشوا

aliases_en:
  - Laila Shawa Works
  - Shawa Collection
  - Laila Shawa Art

primary_topics:
  - Palestinian_identity
  - women
  - politics
  - contemporary_art

## FACT: BZU-010-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, biography, Gaza, contemporary_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  ليلى الشوا فنانة فلسطينية معاصرة من غزة عاشت بين عامي 1940 و2022،
  وعُرفت بأعمال تجمع بين الفن والسياسة والهوية الفلسطينية.

text_en: >
  Laila Shawa was a contemporary Palestinian artist from Gaza
  who lived from 1940 to 2022. Her work combined art, politics,
  and Palestinian identity.

## FACT: BZU-010-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [visual_symbols, strong_colors, women, society]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [color, women, politics, identity]
  importance: [important]

text_ar: >
  تتميز أعمالها باستخدام الصور والرموز البصرية والألوان القوية،
  مع تركيز على المرأة والمجتمع الفلسطيني.

text_en: >
  Her works use imagery, visual symbols, and strong colors,
  often focusing on women and Palestinian society.

## FACT: BZU-010-F03

fact_type: collection_history
tags:
  intents: [ask_collection, ask_history]
  topics: [donation, Framed_Unframed, 2011]
  audience: [adult, university_student, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, academic]
  importance: [important]

text_ar: >
  تضم مجموعة المتحف أعمالًا تبرعت بها الفنانة
  بعد مشاركتها في معرض Framed / Unframed عام 2011.

text_en: >
  The museum collection includes works donated by the artist
  after her participation in the exhibition “Framed / Unframed” in 2011.

## FACT: BZU-010-F04

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_research]
  topics: [women, society, politics, Palestinian_identity]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [women, politics, identity, human_issues]
  importance: [essential]
  sensitivity: [political_context]
  handling:
    - remain_neutral
    - separate_fact_from_interpretation

text_ar: >
  تكشف أعمالها دور الفن في مناقشة قضايا المرأة والمجتمع والهوية،
  وتوضح كيف يمكن للصورة الفنية أن تحمل معاني إنسانية وسياسية.

text_en: >
  Her works show how art can address women, society, and identity,
  and how visual art can carry human and political meanings.

related_artifacts:
  - artifact_id: ismail_shammout_collection
    relationship: related_theme
  - artifact_id: mona_hatoum_collection
    relationship: related_theme

---

# ARTIFACT: BZU-011

artifact_number: 11
artifact_id: ismail_shammout_collection
record_type: collection

name_ar: مجموعة إسماعيل شموط
name_en: Ismail Shammout Collection

aliases_ar:
  - أعمال إسماعيل شموط
  - فن إسماعيل شموط
  - مجموعة شموط

aliases_en:
  - Ismail Shammout Works
  - Shammout Collection
  - Ismail Shammout Art

primary_topics:
  - Palestinian_memory
  - national_art
  - daily_life
  - land_and_identity

## FACT: BZU-011-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, biography, Palestinian_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  إسماعيل شموط فنان فلسطيني عاش بين عامي 1930 و2006،
  ويُعد من أبرز رواد الفن التشكيلي الفلسطيني.

text_en: >
  Ismail Shammout was a Palestinian artist who lived from 1930 to 2006
  and is regarded as one of the leading pioneers of Palestinian visual art.

## FACT: BZU-011-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [Palestinian_people, daily_life, land, symbols]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [people, history, land, identity]
  importance: [important]

text_ar: >
  تميز أسلوبه برسم الشخصيات الفلسطينية وتصوير الحياة اليومية،
  واستخدام رموز مرتبطة بالأرض والوطن والهوية.

text_en: >
  His style featured Palestinian figures, scenes of everyday life,
  and symbols connected to land, homeland, and identity.

## FACT: BZU-011-F03

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_history, ask_research]
  topics: [memory, history, national_art, generations]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [history, memory, identity]
  importance: [essential]

text_ar: >
  استخدم شموط الفن لحفظ الذاكرة الفلسطينية ونقل القصص للأجيال القادمة،
  كما وثقت أعماله مراحل من التاريخ الفلسطيني وعلاقة الإنسان بالأرض.

text_en: >
  Shammout used art to preserve Palestinian memory and transmit stories
  to future generations. His works documented stages of Palestinian history
  and the relationship between people and land.

related_artifacts:
  - artifact_id: laila_shawa_collection
    relationship: related_theme
  - artifact_id: mona_hatoum_collection
    relationship: related_theme

---

# ARTIFACT: BZU-012

artifact_number: 12
artifact_id: samia_halaby_collection
record_type: collection

name_ar: مجموعة سامية حلبي
name_en: Samia Halaby Collection

aliases_ar:
  - أعمال سامية حلبي
  - فن سامية حلبي
  - مجموعة حلبي

aliases_en:
  - Samia Halaby Works
  - Halaby Collection
  - Samia Halaby Art

primary_topics:
  - abstraction
  - color
  - movement
  - geometric_forms
  - Palestinian_modern_art

## FACT: BZU-012-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, Palestinian_art, international_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  سامية حلبي فنانة فلسطينية عالمية عُرفت بأسلوبها التجريدي
  واستخدامها للألوان والحركة في اللوحات.

text_en: >
  Samia Halaby is an internationally recognized Palestinian artist
  known for abstraction and her use of color and movement.

## FACT: BZU-012-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [geometry, movement, rhythm, color]
  audience: [general, child, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [color, geometry, movement]
  importance: [essential]

text_ar: >
  تعتمد أعمالها على الأشكال الهندسية والحركة والإيقاع والألوان المتداخلة.
  وهي لا ترسم الأشياء بصورة واقعية، بل تستخدم اللون والشكل للتعبير عن الإحساس والطاقة.

text_en: >
  Her works rely on geometric forms, movement, rhythm, and overlapping colors.
  Rather than representing objects realistically, she uses color and form
  to express feeling and energy.

## FACT: BZU-012-F03

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_research]
  topics: [global_presence, Arab_abstraction, personal_experiment]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [modern_art, abstraction, Palestinian_art]
  importance: [essential]

text_ar: >
  تمثل أعمالها حضور الفن الفلسطيني عالميًا،
  وتوضح تطور الفن التجريدي العربي وتجربة الفنانة مع اللون والشكل.

text_en: >
  Her works represent the global presence of Palestinian art
  and demonstrate the development of Arab abstraction
  through her exploration of color and form.

related_artifacts:
  - artifact_id: kamal_boullata_collection
    relationship: related_theme
  - artifact_id: marwan_kassab_bachi_collection
    relationship: related_theme

---

# ARTIFACT: BZU-013

artifact_number: 13
artifact_id: mona_hatoum_collection
record_type: collection

name_ar: مجموعة منى حاطوم
name_en: Mona Hatoum Collection

aliases_ar:
  - أعمال منى حاطوم
  - فن منى حاطوم
  - مجموعة حاطوم

aliases_en:
  - Mona Hatoum Works
  - Hatoum Collection
  - Mona Hatoum Art

primary_topics:
  - contemporary_art
  - installation_art
  - memory
  - exile
  - politics_and_daily_life

## FACT: BZU-013-F01

fact_type: artist_profile
tags:
  intents: [identify, ask_artist, general_introduction]
  topics: [artist, Palestinian_art, contemporary_art]
  audience: [general, adult, researcher]
  detail_level: [basic, intermediate]
  answer_length: [short, medium]
  style: [factual]
  importance: [essential]

text_ar: >
  منى حاطوم فنانة فلسطينية عالمية عُرفت بأعمالها المعاصرة
  التي تستخدم التركيبات الفنية والصور والمواد المختلفة.

text_en: >
  Mona Hatoum is an internationally recognized Palestinian artist
  known for contemporary works using installations, images, and varied materials.

## FACT: BZU-013-F02

fact_type: artistic_style
tags:
  intents: [ask_style, describe]
  topics: [place, memory, exile, daily_life, politics]
  audience: [general, adult, researcher]
  detail_level: [intermediate]
  answer_length: [medium]
  style: [factual, emotional]
  interests: [memory, identity, contemporary_art]
  importance: [essential]

text_ar: >
  تركز أعمالها على الإنسان والمكان والذاكرة والمنفى،
  وعلى العلاقة بين الحياة اليومية والسياسة.

text_en: >
  Her works focus on people, place, memory, exile,
  and the relationship between everyday life and politics.

## FACT: BZU-013-F03

fact_type: notable_work
tags:
  intents: [ask_collection, ask_style, ask_date]
  topics: [Over_My_Dead_Body, photogravure, 2005]
  audience: [adult, university_student, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  importance: [important]

text_ar: >
  من الأعمال الموجودة ضمن مجموعة المتحف عمل
  «Over My Dead Body»، وهو حفر ضوئي على الورق أُنتج عام 2005.

text_en: >
  One work in the museum collection is “Over My Dead Body,”
  a photogravure on paper produced in 2005.

## FACT: BZU-013-F04

fact_type: cultural_significance
tags:
  intents: [ask_importance, ask_research]
  topics: [identity, human_experience, contemporary_issues]
  audience: [general, adult, researcher]
  detail_level: [intermediate, advanced]
  answer_length: [medium]
  style: [factual, academic]
  interests: [identity, memory, politics, human_issues]
  importance: [essential]
  sensitivity: [political_context]
  handling:
    - remain_neutral
    - separate_fact_from_interpretation

text_ar: >
  توضح أعمالها كيف يمكن للفن أن يناقش الهوية والتجربة الإنسانية
  وقضايا العالم المعاصر من خلال مواد وصور مألوفة تُقدَّم بطرق غير متوقعة.

text_en: >
  Her works show how art can examine identity, human experience,
  and contemporary issues by presenting familiar materials and images
  in unexpected ways.

related_artifacts:
  - artifact_id: laila_shawa_collection
    relationship: related_theme
  - artifact_id: ismail_shammout_collection
    relationship: related_theme
  - artifact_id: vera_tamari_collection
    relationship: related_theme

---

# RETRIEVAL GUIDANCE

retrieval_steps:
  - Resolve the requested artifact using artifact_number, name_ar, name_en, aliases_ar, or aliases_en.
  - Restrict retrieval to the resolved artifact_id before ranking facts.
  - Infer the visitor's current intent from the current utterance.
  - Rank facts first by intent match, then by topic relevance, importance, audience fit, detail level, and requested answer length.
  - Use essential facts before important or optional facts when the answer must be short.
  - Use visitor-profile signals only as soft preferences.
  - Prefer text matching the visitor's language.
  - For Arabic input, answer in Arabic even when internal tags are English.
  - For English input, answer in English.
  - Combine facts only when they answer the same current request.
  - Do not include biography, materials, history, and significance together unless the visitor asks for a general introduction.
  - If the visitor asks for a comparison, retrieve facts from both explicitly named records.
  - If the artifact number or name is missing, ask the visitor to provide one.
  - If two aliases match different records, ask one concise clarification question.
  - Never use related_artifacts as proof of a factual relationship beyond the declared relationship tag.

response_generation_rules:
  - Answer the direct question first.
  - Do not mention internal tags, profile fields, fact IDs, or retrieval scores.
  - Do not say that the visitor was classified as a child, expert, or technology lover.
  - Keep historical belief clearly separated from scientific fact.
  - Do not invent an artist, date, material, location, or symbolism not present in the selected facts.
  - Prefer one coherent answer instead of listing every retrieved fact.
  - Use at most three sentences unless the visitor asks for detail.
  - A general introduction may combine identification, one key description, and one significance fact.
  - A material question should prioritize material and construction facts.
  - A function question should prioritize function facts.
  - An importance question should prioritize cultural-significance facts.
  - A child-oriented answer should simplify vocabulary without changing the facts.
  - A researcher-oriented answer may use intermediate and advanced facts.
  - Return one final response only.
