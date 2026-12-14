# PlantCare AI

Plant disease image classification research prototype.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment

Deploy using Streamlit Community Cloud.
Main file: app.py

## Model

DeiT-Small trained on PlantVillage.
The model is a research prototype, not a confirmed agricultural diagnostic tool.

## Limitations

- Performance under external field-domain shift is poor.
- Softmax scores are not calibrated probabilities.
- Disease predictions require independent verification.
- Treatment information must be checked against authoritative local guidance.
