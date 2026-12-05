# DataAssist AI

DataAssist AI is an AI-powered web application for data quality assessment, cleaning, and analytics. It enables users to transform raw datasets into actionable insights through interactive visualizations and natural-language requests without writing code.

## Features

-   **Data Upload:** Import CSV and Excel files and preview datasets.
-   **Data Quality:** Detect missing values, duplicates, empty rows and columns, and measure completeness.
-   **Data Cleaning:** Remove duplicates, handle missing values, standardize column names, and export cleaned datasets.
-   **AI-Assisted Cleaning:** Generate cleaning plans from natural-language requests, preview changes, and approve transformations before applying them. Supports iterative cleaning while preserving the original dataset.
-   **Data Analytics:** Explore descriptive statistics, grouped aggregations, distributions, and potential outliers using interactive charts.
-   **AI Assistant:** Ask questions about datasets and receive answers grounded in locally executed analytical calculations.

## Technology Stack

Python, Streamlit, Pandas, NumPy, Plotly, OpenAI API, openpyxl, and pytest.

## Getting Started

### 1. Clone the repository

``` bash
git clone <repository-url>
cd Data_assist
```

Replace `<repository-url>` with the actual GitHub repository URL and adjust the directory name if needed.

### 2. Create and activate a virtual environment

``` bash
python -m venv .venv
```

Windows (PowerShell):

``` powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

``` bash
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

``` dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=your_supported_model_name
```

Use an available model that supports structured outputs and function calling. API credentials are required for AI features, but not for local data processing. 

### 5. Run the application

``` bash
python -m streamlit run app.py
```

Open <http://localhost:8501> in your browser.

## Project Structure

``` text
Data_assist/
├── app.py              # Streamlit application
├── components/        # Reusable UI components
├── services/          # Data processing and AI services
├── tests/             # Automated tests
├── requirements.txt   # Project dependencies
├── .gitignore
└── README.md
```

## Example AI Requests

-   Remove duplicate records and fill missing numerical values using the median.
-   What is the total revenue for Calgary?
-   What is the average quantity by region?

## Data Privacy

Data transformations and analytical calculations run locally. AI cleaning sends only the user's request, while the AI Assistant uses approved dataset context and analytical results. Users must approve proposed cleaning changes before they are applied. Avoid sharing confidential information in AI requests.

## Testing

Run the automated tests from the project root:

``` bash
python -m pytest
```

Live AI integration tests may require API credentials and incur API usage charges.
