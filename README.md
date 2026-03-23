# Smart Ingredient Scanner

An integrated web application for scanning product ingredients and analyzing their safety using OCR and machine learning.

## Features

- **OCR Integration**: Extracts text from product ingredient images
- **Hybrid Prediction**: Uses both database lookup and ML models (integrated from hybrid_predict.py)
- **Product-Level Risk Assessment**: Shows overall product risks for:
  - Diabetes
  - Hypertension
  - Heart Disease
  - Obesity
  - Kidney Disease
- **Individual Ingredient Analysis**: Detailed breakdown of each ingredient's contributions
- **Web Interface**: Clean, responsive frontend for easy use
- **API Backend**: FastAPI-based REST API

## Project Structure

```
smart_scanner/
├── data/
│   └── ingredients_dataset.csv    # Training data
├── models/                        # Trained ML models
├── epics/
│   ├── backend/
│   │   ├── main.py               # FastAPI server
│   │   ├── requirements.txt      # Python dependencies
│   │   ├── ingredient_db.json    # Legacy safety DB
│   │   └── utils/
│   │       ├── ocr.py           # OCR functionality
│   │       ├── parser.py        # Text parsing
│   │       └── classify.py      # Hybrid classification (integrated from hybrid_predict.py)
│   └── frontend/
│       ├── index.html           # Main web page
│       ├── script.js            # Frontend logic
│       └── styles.css           # Styling
├── train_model.py                # Model training script
├── hybrid_predict.py             # Original standalone prediction script (integrated into backend)
└── README.md
```

## Setup and Installation

### Prerequisites

- Python 3.8+
- Tesseract OCR installed and in PATH
- Trained models in `models/` directory

### Installation

1. **Install Python dependencies:**
   ```bash
   cd epics/backend
   pip install -r requirements.txt
   ```

2. **Train models (if needed):**
   ```bash
   python train_model.py
   ```

### Running the Application

1. **Start the server:**
   ```bash
   cd epics/backend
   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Open your browser:**
   Navigate to `http://localhost:8000`

3. **Test the application:**
   - Click "Choose Image" to select an image of product ingredients
   - The image will be previewed
   - Click "Analyze Ingredients" to process
   - View the OCR text and safety analysis results

## How It Works

1. **Frontend:** User uploads image through web interface
2. **Backend:** Receives image, saves temporarily, runs OCR to extract text
3. **Parser:** Extracts individual ingredients from OCR text
4. **Hybrid Classification:** Uses hybrid_predict.py logic:
   - First checks against ingredient database for known ingredients
   - Falls back to ML models for unknown ingredients
   - Counts risky ingredients for each health condition
   - Provides product-level risk assessment based on proportion of risky ingredients
5. **Results:** Displays product-level risk assessment for each disease with individual ingredient details

## API Endpoints

- `GET /` - Serves the frontend
- `POST /scan` - Scan and analyze ingredients from uploaded image

## How It Works

1. User uploads an image of product ingredients
2. OCR extracts text from the image
3. Parser extracts individual ingredients
4. Classifier checks against database and ML models
5. Results displayed with safety ratings

## Development & Debugging

The application includes comprehensive logging:
- **Frontend:** Console logs show the upload and API request flow
- **Backend:** Server logs show OCR, parsing, and classification steps
- **Model:** Classification logs show database hits vs ML predictions

Open browser developer tools (F12) to see frontend logs, and check the server terminal for backend logs.