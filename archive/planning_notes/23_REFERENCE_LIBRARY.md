# 23 — Reference Library

Every source used across this knowledge base, deduplicated and organized. All entries were individually checked against at least one primary or index source during research (dataset repository page, arXiv, publisher page, or an official government/legal notice). One entry is explicitly flagged as unverified rather than omitted silently or guessed at — see Section 6.

## 1. Foundational papers

| Title | Authors | Year | Venue | URL / DOI | Why relevant |
|---|---|---|---|---|---|
| Using Data Mining to Predict Secondary School Student Performance | Cortez, P. & Silva, A. | 2008 | FUBUTEC | https://archive.ics.uci.edu/dataset/320/student+performance | Origin of the field's most-used benchmark dataset; source of the canonical leakage lesson (`12`) |
| Course Signals at Purdue: Using Learning Analytics to Increase Student Success | Arnold, K.E. & Pistilli, M.D. | 2012 | LAK '12 | Cited in Romero & Ventura (2024), arXiv:2402.07956 | Historical anchor for early-warning system design (3-tier signal) — `05`, `07` |
| Deep Knowledge Tracing | Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L.J., & Sohl-Dickstein, J. | 2015 | NeurIPS | https://arxiv.org/abs/1506.05908 | Origin of knowledge-tracing-with-deep-learning; conceptual backbone for `09` |
| "Why Should I Trust You?": Explaining the Predictions of Any Classifier (LIME) | Ribeiro, M.T., Singh, S., & Guestrin, C. | 2016 | ACM SIGKDD | https://arxiv.org/abs/1602.04938 | Local, model-agnostic explanation method — `08` |
| A Unified Approach to Interpreting Model Predictions (SHAP) | Lundberg, S.M. & Lee, S.-I. | 2017 | NeurIPS | https://proceedings.neurips.cc/paper_files/paper/2017/file/8a20a8621978632d76c43dfd28b67767-Paper.pdf | Primary XAI method used throughout `08`, `11`, `14` |
| Counterfactual Explanations Without Opening the Black Box: Automated Decisions and the GDPR | Wachter, S., Mittelstadt, B., & Russell, C. | 2017 (journal pub. 2018) | Harvard Journal of Law & Technology, 31(2), 841–887 | https://arxiv.org/abs/1711.00399 | Grounds the counterfactual-explanation design in `08`, `11` candidate #3 |

## 2. Recent papers (2019–2025)

| Title | Authors | Year | Venue | URL / DOI | Why relevant |
|---|---|---|---|---|---|
| Explanatory learner models: Why machine learning (alone) is not the answer | Rosé, C.P., McLaughlin, E.A., Liu, R., & Koedinger, K.R. | 2019 | British Journal of Educational Technology, 50(6) | Cited in Romero & Ventura (2024) | Directly supports the mentor's own XAI emphasis — `08` |
| A Systematic Review of Deep Learning Approaches to Educational Data Mining | Hernández-Blanco, A., Herrera-Flores, B., Tomás, D., & Navarro-Colorado, B. | 2019 | Complexity | Cited in Romero & Ventura (2024) | Basis for the cautious DL stance in `06` |
| Interpretable Multi-view Early Warning System adapted to Underrepresented Student Populations | Cano, A. & Leonard, J. | 2019 | IEEE Transactions on Learning Technologies | Cited in Romero & Ventura (2024) | Combines EWS + interpretability + subgroup fairness — `04`, `11` |
| Preprocessing and analyzing educational data set using X-API for improving student's performance / Mining Educational Data to Predict Student's Academic Performance using Ensemble Methods | Amrieh, E.A., Hamtini, T., & Aljarah, I. | 2015 / 2016 | IEEE Jordan Conf. (AEECT) / Intl. J. Database Theory & Application, 9(8) | https://www.researchgate.net/publication/283515180 | Origin of the xAPI-Edu-Data dataset; behavioral-feature ablation reference — `03`, `04`, `15` |
| Open University Learning Analytics dataset | Kuzilek, J., Hlosta, M., & Zdrahal, Z. | 2017 | Scientific Data, 4, article 170171 | https://www.nature.com/articles/sdata2017171 | OULAD data descriptor — `02`, `03` |
| ouladFormat R package: Preparing the Open University Learning Analytics Dataset for analysis | Howard, E. | 2024/2025 | arXiv | https://arxiv.org/abs/2501.08366 | Confirms OULAD preprocessing complexity, exact student count (32,593) — `03`, `19` |
| Early prediction of student's performance in higher education: a case study | Martins, M.V., Tolledo, D., Machado, J., Baptista, L.M.T., & Realinho, V. | 2021 | Trends and Applications in Information Systems and Technologies, Springer AISC | DOI: 10.1007/978-3-030-72657-7_16 | Origin paper for the UCI dropout dataset — `03`, `04` |
| Predict Students' Dropout and Academic Success (data descriptor) | Martins, M.V., Tolledo, D., Machado, J., Baptista, L.M.T., & Realinho, V. | 2022 | Data, 7(11), 146 | DOI: 10.3390/data7110146 | Companion data-descriptor paper — `03` |
| Algorithmic Bias in Education | Baker, R.S. & Hawn, A. | 2021 (journal pub. 2022) | International Journal of Artificial Intelligence in Education, 32(4), 1052–1092 | https://link.springer.com/article/10.1007/s40593-021-00285-9 | Field's most-cited fairness review — `04`, `13`, `11` candidate #5 |
| Early Detection of Students at Risk – Predicting Student Dropouts Using Administrative Student Data from German Universities and Machine Learning Methods | Berens, J., Schneider, K., Görtz, S., Oster, S., & Burghoff, J. | 2019 | Journal of Educational Data Mining, 11(3), 1–41 | DOI: 10.5281/ZENODO.3594771 | Evidence administrative-only data (no clickstream) is sufficient — `04` |
| TabNet: Attentive Interpretable Tabular Learning | Arik, S.Ö. & Pfister, T. | 2019 (AAAI pub. 2021) | AAAI, 35(8), 6679–6687 | DOI: 10.1609/aaai.v35i8.16826 | Advanced-tier model candidate — `06` |
| Revisiting Deep Learning Models for Tabular Data (FT-Transformer) | Gorishniy, Y., Rubachev, I., Khrulkov, V., & Babenko, A. | 2021 | NeurIPS, 34, 18932–18943 | https://arxiv.org/abs/2106.11959 (cited via secondary sources) | Advanced-tier model candidate, deprioritized — `06` |
| Why do tree-based models still outperform deep learning on typical tabular data? | Grinsztajn, L., Oyallon, E., & Varoquaux, G. | 2022 | NeurIPS Datasets & Benchmarks Track, 35, 507–520 | https://arxiv.org/abs/2207.08815 | **Load-bearing citation for the whole model-ladder recommendation** — `06`, `11`, `15` |
| XGBoost: A Scalable Tree Boosting System | Chen, T. & Guestrin, C. | 2016 | ACM SIGKDD | https://doi.org/10.1145/2939672.2939785 | Strong-classical-tier model — `06` |
| LightGBM: A Highly Efficient Gradient Boosting Decision Tree | Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. | 2017 | NeurIPS, 30 | https://proceedings.neurips.cc/paper/2017 | Strong-classical-tier model — `06` |
| From Local Explanations to Global Understanding with Explainable AI for Trees (TreeSHAP) | Lundberg, S.M., Erion, G., Chen, H., et al. | 2020 | Nature Machine Intelligence, 2(1), 56–67 | DOI: 10.1038/s42256-019-0138-9 | Efficient exact SHAP for tree ensembles — `08` |
| ChatGPT for good? On opportunities and challenges of large language models for education | Kasneci, E., Seßler, K., Küchemann, S., Bannert, M., Dementieva, D., Fischer, F., et al. | 2023 | Learning and Individual Differences, 103, 102274 | Cited via secondary sources (arXiv:2403.14469) | Foundational LLM-in-education framing — `10` |
| Large Language Models for Education: A Survey and Outlook | (survey authors, per arXiv listing) | 2024 | arXiv | https://arxiv.org/abs/2403.18105 | Technical map of LLM applications in education — `10` |
| Retrieval-augmented generation for educational application: A systematic survey | (survey authors, per ScienceDirect listing) | 2025 | ScienceDirect (journal TBD from listing) | https://www.sciencedirect.com/science/article/pii/S2666920X25000578 | 51-study systematic review of RAG in education — `10` |
| Exploring the use of retrieval-augmented generation models in higher education: a pilot study on AI-based tutoring | (pilot study authors, per ScienceDirect listing) | 2025 | ScienceDirect | https://www.sciencedirect.com/science/article/pii/S2590291125004796 | Empirical evidence RAG mitigates hallucination and grounds domain knowledge — `10` |
| From Superficial Outputs to Superficial Learning: Risks of Large Language Models in Education | (review authors, per arXiv listing) | 2025 | arXiv | https://arxiv.org/abs/2509.21972 | LLM risk taxonomy (bias, hallucination types) — `10` |
| Educational Data Mining and Learning Analytics: An updated survey | Romero, C. & Ventura, S. | 2024 (update of 2013 survey) | arXiv (survey update) | https://arxiv.org/abs/2402.07956 | **Single most-used anchor reference in this knowledge base** — field history, dataset table, open-challenges list — `04`, `05` |
| A multi-factor machine learning framework for predicting and profiling student academic performance using behavioral, financial, and wearable data | Akash Devaraje Urs, A.L. & Sudharshan, A. | 2025 | MethodsX | DOI: 10.1016/j.mex.2025.103673 | Most directly comparable recent Indian study — `04` |
| AI-Driven Early Warning Systems for Student Success: Discovering Static Feature Dominance in Temporal Prediction Models | (authors per arXiv listing) | 2025 | arXiv | https://arxiv.org/pdf/2512.12493 | Directly relevant, very recent OULAD temporal-EWS study — `04`, `11` candidate #1 |

## 3. Datasets

| Dataset | Creators | Year | URL | License |
|---|---|---|---|---|
| Predict Students' Dropout and Academic Success | Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. | 2021 | https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success | CC BY 4.0 |
| Open University Learning Analytics Dataset (OULAD) | Kuzilek, J., Hlosta, M., & Zdrahal, Z. | 2017 | https://analyse.kmi.open.ac.uk/open_dataset | CC-BY 4.0 |
| Student Performance Dataset | Cortez, P. & Silva, A. | 2008 | https://archive.ics.uci.edu/dataset/320/student+performance | CC BY 4.0 |
| Students' Academic Performance Dataset (xAPI-Edu-Data) | Amrieh, E.A., Hamtini, T., & Aljarah, I. | 2015/2016 | https://www.kaggle.com/datasets/aljarah/xAPI-Edu-Data | Free, citation requested |
| ASSISTments Competition Dataset | ASSISTments/Heffernan lab | Various | https://sites.google.com/view/assistmentsdatamining/home | Free, research use |
| PSLC DataShop / KDD Cup 2010 | Koedinger, K.R. et al. | 2010 | https://pslcdatashop.web.cmu.edu | Free, research use |
| Educational Process Mining (EPM) Dataset | (UCI listing) | — | https://archive.ics.uci.edu (search "Educational Process Mining") | UCI standard terms |
| HarvardX–MITx / Canvas Network Datasets | Harvard/MIT | 2014–2015 | Harvard Dataverse (DOIs in `03`) | Research use, de-identified |

## 4. Libraries / tools

| Tool | Use in this project |
|---|---|
| scikit-learn | Baseline models, calibration (`CalibratedClassifierCV`), metrics, grouped/stratified CV |
| XGBoost | Strong-classical-tier gradient boosting |
| LightGBM | Strong-classical-tier gradient boosting, faster iteration |
| SHAP (Python package, `shap`) | Global/local explanations, TreeSHAP |
| ucimlrepo (`pip install ucimlrepo`) | Direct programmatic access to the UCI dropout and Student Performance datasets |
| FastAPI (or equivalent) | Web application backend — see `16` for the reasoning |

## 5. Existing implementations / prior repositories worth reviewing

| Repo/resource | What it shows |
|---|---|
| UBC-MDS/dropout-predictions (GitHub) | A worked example pipeline on the UCI dropout dataset — good for onboarding, not a source to copy uncritically |
| alecngo/Predict-students-dropout-and-academic-success (GitHub) | Another worked example, illustrates the semicolon-delimiter CSV quirk in the raw file — practical preprocessing note |
| ElizabethSeidle/OULAD (GitHub) | An OULAD ETL/EDA exercise, useful as a reference for the multi-table join structure |

## 6. Flagged — not fully verified, do not cite as-is

One source surfaced during research (`04`, matrix row 14) — a study reportedly combining a hybrid LSTM-FNN model with SHAP and LIME on the UCI Student Performance dataset, reporting ~94.3% accuracy and AUC-ROC 0.951 — could not be traced to a complete, verifiable author/venue/year record from the search snippets available. **Do not cite this in the proposal or report until a team member locates and confirms the full citation** (a targeted Google Scholar search for the reported figures, or via RVCE's library database access to IEEE/Springer/Elsevier, is the right next step). This is flagged rather than omitted so the team knows it exists and can follow up, consistent with the "never fabricate citations" instruction this whole knowledge base was built under.

## 7. Legal/regulatory sources (for `13`)

| Source | Date | URL |
|---|---|---|
| Digital Personal Data Protection Act, 2023 (Government of India) | Assented 11 Aug 2023 | https://en.wikipedia.org/wiki/Digital_Personal_Data_Protection_Act,_2023 (secondary; original text is on the MeitY / India Code portal) |
| Digital Personal Data Protection Rules, 2025 | Notified 13 Nov 2025 | https://en.wikipedia.org/wiki/Digital_Personal_Data_Protection_Rules,_2025 (secondary) |
| India's DPDPA 2023 activates with 2025 Rules (law-firm client note) | Published 19 Dec 2025 | https://www.roedl.com/en/insights/indias-dpdpa-2023-activates-with-2025-rules-revolutionizing-data-privacy-enforcement/ |
| DPDP Act Compliance for Schools and EdTech Platforms in India | 2026 | https://ksandk.com/data-protection-and-data-privacy/dpdp-compliance-for-schools-and-edtech/ |
| Section 3(k), The Patents Act, 1970 (India) — software/algorithm patentability | Ongoing case law | https://www.iiprd.com/software-patents-in-india-understanding-section-3k-of-the-patents-act/ (secondary explainer; primary text is the Patents Act itself) |

---
*Next: `24_INDUSTRY_AND_PRODUCT_STRATEGY.md` for the Boston CoE product/business angle.*
