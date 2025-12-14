# Nova Finance ML Service

Stock price prediction service using LSTM neural networks.

## Project Structure
- `data/`: Raw and processed datasets
- `models/`: Trained ML models
- `src/`: Source code
  - `api/`: FastAPI endpoints
  - `data/`: Data collection & processing
  - `features/`: Feature engineering
  - `models/`: ML models (LSTM)
  - `training/`: Training scripts
  - `serving/`: Model serving & inference
  - `utils/`: Utilities (config, logging)
- `scripts/`: Utility scripts
- `tests/`: Test suite
- `notebooks/`: Jupyter notebooks

## Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Setup environment
cp .env.example .env
```

## Development Workflow
This project follows iterative development:
1. Features tracked in Jira
2. Each feature developed in separate branch
3. PR review → merge to main

## Status
🚧 **Foundation Complete** - Features coming via Jira tasks

## Tech Stack
- **ML**: TensorFlow/Keras (LSTM), scikit-learn
- **API**: FastAPI, Uvicorn
- **Data**: yfinance, pandas, numpy
- **Features**: ta (technical analysis)
- **Tracking**: MLflow
