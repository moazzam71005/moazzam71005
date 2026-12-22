<div align="center">

<img src="./assets/hero.svg" width="100%" alt="Muhammad Moazzam Imran. I build medical AI that reads heart MRI, explains its answer and checks its own reasoning. Deep learning and agentic AI for healthcare, NUST and TUKL Deep Learning Lab. Paper accepted at IEEE FIT 2026." />

<p><a href="https://linkedin.com/in/m-moazzam-imran-4a3a20293">LinkedIn</a> &nbsp;·&nbsp; <a href="mailto:m.moazzamimran@gmail.com">Email</a> &nbsp;·&nbsp; <a href="https://github.com/moazzam71005/cinescout">CineScout</a> &nbsp;·&nbsp; <a href="https://github.com/moazzam71005/Clinically_Explainable_Skin_Lesion_Classification_Using_SAM2_HAM10000/blob/main/paper.pdf">IEEE FIT 2026 paper</a></p>

</div>

```text
$ dcmdump moazzam.dcm
(0010,0010) PN  PatientName ............ Imran^Muhammad Moazzam
(0008,0080) LO  InstitutionName ........ NUST SEECS · TUKL Deep Learning Lab
(0008,0060) CS  Modality ............... MRI \ X-ray \ dermoscopy \ clinical text
(0018,0087) DS  MagneticFieldStrength .. 3.0
(0008,1030) LO  StudyDescription ....... deep learning + agentic AI for diagnosis
(0018,1030) LO  ProtocolName ........... measure → reason → verify → explain
(0020,0011) IS  SeriesNumber ........... 2027   (BE Software Engineering)
(0032,4000) LT  StudyComments .......... football · swimming · gaming · food
```

<img src="./assets/monitor.svg" width="100%" alt="Live GitHub activity monitor: contributions in the last 7 days, last 12 months, streaks and a 52-week contribution scan. Refreshed every day." />

<sub>The monitor above redraws itself every day from my GitHub activity. The more I commit in a week, the faster the heartbeat.</sub>

## Research

<table>
<tr>
<td width="50%" valign="top">

**[CineScout](https://github.com/moazzam71005/cinescout)** · final-year project<br>
<sub>3.0T cardiac MRI · U-Net · agentic LLM · FastAPI · React</sub>

Picks the clearest image from a heart MRI frequency scout and explains the pick. The LLM sees measurements only, never images, and any sentence it writes that doesn't match the numbers is removed.

`48% exact picks vs 28% for a fixed guess`

</td>
<td width="50%" valign="top">

**[Explainable skin lesion classifier](https://github.com/moazzam71005/Clinically_Explainable_Skin_Lesion_Classification_Using_SAM2_HAM10000)** · IEEE FIT 2026, first author<br>
<sub>SAM 2 · EfficientNet · concept bottleneck · HAM10000</sub>

Classifies 7 lesion types and scores asymmetry, border, colour and diameter, the ABCD rule dermatologists use.

`0.980 macro AUC · 87.6% accuracy`

</td>
</tr>
<tr>
<td width="50%" valign="top">

**[Chest X-ray report agent](https://github.com/moazzam71005/Agentic_Document_Reasoning_for_evidence-grounded_chest_X-ray_report_generation)** · TUKL-DLL<br>
<sub>multi-step LLM reasoning · RAG · IU X-Ray</sub>

Collects image evidence, looks up radiology guidelines, then writes the report. Adapts the ADRE framework (Masood et al.) from EEG to chest X-ray.

`BERTScore F1 0.91`

</td>
<td width="50%" valign="top">

**Early Alzheimer's detection** · TUKL-DLL<br>
<sub>EfficientNet · Sentence Transformers · Grad-CAM · SHAP · ADNI</sub>

Fuses MRI with clinical text to separate healthy, mild cognitive impairment and Alzheimer's, with saliency maps a clinician can check.

`96% accuracy across 3 stages · ISBI manuscript in preparation`

</td>
</tr>
<tr>
<td width="50%" valign="top">

**DermSight** · edge-AI skin screening<br>
<sub>PyTorch · on-device computer vision</sub>

Skin lesion screening that runs on the device.

`Grade 1 finalist, Alibaba Cloud AI Hackathon Pakistan 2026`

</td>
<td width="50%" valign="top">

**ISIC 2024 skin cancer challenge** · Murabbi Lab<br>
<sub>EVA02 · Conv-ViT · LightGBM · XGBoost · CatBoost</sub>

An image and tabular ensemble for finding malignant lesions in a heavily imbalanced dataset.

`40k+ dermoscopic images`

</td>
</tr>
</table>

## Publications

- **Clinically Explainable Skin Lesion Classification: A Hybrid Concept Bottleneck Model with SAM 2 Segmentation.** IEEE FIT 2026, accepted.
- *In preparation:* Multimodal Deep Learning Framework for Explainable Early Detection of Alzheimer's Disease. Target: ISBI.
- *In preparation:* Agentic Reasoning for Enhanced Automatic Frequency Offset Selection in bSSFP CINE MRI at 3.0T. Target: journal.

<details>
<summary><b>Awards and leadership</b> &nbsp;<sub>(click to open)</sub></summary>
<br>

- Highest score in the NUST Entrance Test (Engineering), Balochistan, 2023
- One of 8 research interns selected from 150+ applicants, TUKL Deep Learning Lab, 2025
- BEEF fully funded merit scholarship, 2024 to present
- Grade 1 finalist, Alibaba Cloud AI Hackathon Pakistan, 2026 (DermSight)
- Nominated by NUST for Applied AI on AWS, Indus AI Week, 2026
- One of 60 STEM students selected for the International MIND Summer School, Austria, 2023
- Core team, Google Developer Student Club NUST · Press Secretary, HackClub NUST · Team Lead, ACM NUST

</details>

<details>
<summary><b>Toolbox</b> &nbsp;<sub>(click to open)</sub></summary>
<br>

<img src="https://skillicons.dev/icons?i=py,pytorch,tensorflow,sklearn,opencv,fastapi,flask,docker,gcp,linux,git,ts,react,nextjs,tailwind,postgres,cpp,java,matlab,latex&perline=10" alt="Python, PyTorch, TensorFlow, scikit-learn, OpenCV, FastAPI, Flask, Docker, Google Cloud, Linux, Git, TypeScript, React, Next.js, Tailwind, PostgreSQL, C++, Java, MATLAB, LaTeX" />

Also Hugging Face, LoRA fine-tuning, RAG, Qwen, Llama, Gemini and Claude, LightGBM, XGBoost and CatBoost. Certified in Generative AI Engineering with LLMs (IBM), Deep Learning and Machine Learning (DeepLearning.AI, Stanford).

</details>

<br>

<div align="center">

**I'm looking for research internships and graduate positions in medical imaging and agentic AI.**<br>
<a href="mailto:m.moazzamimran@gmail.com">m.moazzamimran@gmail.com</a>

</div>
