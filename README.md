# COUNTRIES DATA PIPELINE

## 1. PROJECT OVERVIEW

The Countries Data Pipeline is a A small end-to-end ETL project developed to practice Data Engineering concepts using Python and the REST Countries API. designed to extract, transform, and analyze global country data. Built using Python, this project implements a complete ETL (Extract, Transform, Load/Analyze) architecture, strictly adhering to industry best practices, clean code principles, and modular design. 

This repository serves as the foundational artifact of a comprehensive Data Engineering roadmap, demonstrating proficiency in Python programming, REST API integration, data manipulation using Pandas, and software architecture. The primary objective is not merely to generate a flat file, but to architect a scalable, maintainable, and highly decoupled pipeline that mirrors production-level systems.

---

## 2. ARCHITECTURE AND PIPELINE DESIGN

The architecture of this project is strictly divided into three isolated, highly cohesive modules. Each module is completely independent, possessing a single, well-defined responsibility. This architectural decision guarantees that failures in one stage do not cascade to others, and allows individual components to be scaled, modified, or replaced without side effects.

### 2.1. High-Level Architecture Diagram

```text
+-----------------------------------------------------------------------------------------+
|                                  COUNTRIES DATA PIPELINE                                |
+-----------------------------------------------------------------------------------------+
       |                                      |                                      |
       V                                      V                                      V
+-------------+                        +-------------+                        +-------------+
|   EXTRACT   |                        |  TRANSFORM  |                        |   ANALYZE   |
| (Raw Data)  |                        | (Processed) |                        | (Insights)  |
+-------------+                        +-------------+                        +-------------+
       |                                      |                                      |
       | 1. Authenticate via Bearer Token     | 1. Read Raw JSON                     | 1. Load Clean CSV
       | 2. Fetch Paginated Data (API)        | 2. Flatten Nested Structures         | 2. Apply Aggregations
       | 3. Accumulate JSON Objects           | 3. Select Relevant Attributes        | 3. Calculate Metrics
       | 4. Write Immutable Raw JSON          | 4. Write Processed CSV               | 4. Output to Terminal
       |                                      |                                      |
+-------------+                        +-------------+                        +-------------+
|  data/raw/  |                        |data/processed|                       | Read-Only   |
+-------------+                        +-------------+                        +-------------+
```

### 2.2. Separation of Concerns
In Data Engineering, pipeline stages must be decoupled:
1. **Extract**: Operates exclusively in the ingestion layer. It has no knowledge of business logic or data cleaning. Its sole purpose is to reliably fetch data and persist it exactly as received.
2. **Transform**: Operates in the processing layer. It reads the raw data, applies deterministic transformations, handles type casting, flattens structures, and outputs a normalized dataset.
3. **Analyze**: Operates in the analytical layer. It strictly reads the processed data in an immutable fashion. No data modification occurs here; it is purely for descriptive analytics and metric generation.

---

## 3. DIRECTORY STRUCTURE

The repository is structured to separate source code, data layers, exploratory environments, and configuration files, adhering to standard Python project layouts.

```text
countries-data-pipeline/
│
├── data/                               # Data lake simulation (local storage)
│   ├── raw/                            # Immutable raw data landing zone
│   │   └── countries_raw.json          # Raw output from Extract phase
│   └── processed/                      # Clean, structured data zone
│       └── countries_processed.csv     # Transformed tabular data
│
├── notebooks/                          # Jupyter Notebooks for Data Exploration
│   ├── exploration.ipynb               # Initial API payload analysis
│   ├── transform_exploration.ipynb     # Prototyping data flattening strategies
│   └── analyze_exploration.ipynb       # Designing analytical queries
│
├── scripts/                            # Core ETL source code
│   ├── extract.py                      # Ingestion module
│   ├── transform.py                    # Processing module
│   └── analyze.py                      # Analytical module
│
├── .env.example                        # Template for environment variables
├── .gitignore                          # Git tracking exclusions
├── LICENSE                             # MIT License declaration
├── requirements.txt                    # Python dependency specifications
└── README.md                           # Official project documentation
```

### Directory Roles:
*   **`data/`**: Simulates a data lake. It is ignored by version control (except `.gitkeep`) to prevent committing large datasets or sensitive information.
*   **`notebooks/`**: Houses the exploratory phase. Code here is meant for human analysis and prototyping, never for production execution.
*   **`scripts/`**: Contains the organized following common Data Engineering practices Python modules.

---

## 4. TECHNOLOGIES AND DEPENDENCIES

The project relies on a carefully selected stack of modern Python libraries, ensuring efficiency and readability.

| Technology | Role and Justification |
| :--- | :--- |
| **Python 3.12+** | Core programming language. Chosen for its dominant ecosystem in Data Engineering and advanced typing features. |
| **Pandas** | The primary data manipulation engine. Utilized in the Transform and Analyze phases for in-memory DataFrame operations, grouping, and aggregations. |
| **Requests** | Synchronous HTTP client used in the Extract phase to interface with the REST API. Chosen for its simplicity and robust error handling capabilities. |
| **Pathlib** | Standard library module used for cross-platform file system path operations, ensuring compatibility between Windows, macOS, and Linux environments. |
| **python-dotenv** | Manages environment variables. Used to load the `.env` file into the application's environment, keeping secrets (like API keys) out of the source code. |
| **JSON & CSV** | Standard library modules for data serialization. JSON is used for raw nested data, and CSV for the flattened, analytical-ready dataset. |
| **Conda** | Environment and package management system used to isolate project dependencies and guarantee reproducibility. |

---

## 5. DATA SOURCE: REST COUNTRIES API

The dataset is sourced from a mock REST Countries API, which provides extensive demographic, geographic, and political information for all nations.

### 5.1. Authentication and Security
The API requires authentication via a **Bearer Token**. 
*   **Implementation**: The token is injected into the HTTP header: `{"Authorization": f"Bearer {api_key}"}`.
*   **Best Practice**: The API key is strictly maintained in a local `.env` file and loaded dynamically via `python-dotenv`. The `.env` file is excluded via `.gitignore`. An `.env.example` file is provided to guide setup without exposing credentials. This prevents credential leakage, a critical vulnerability in software engineering.

### 5.2. Pagination Strategy
The API enforces pagination to prevent payload overloads.
*   **Limit**: Controls the maximum number of records per request (set to 100).
*   **Offset**: Dictates the starting point for the data fetch.
*   **`meta.more`**: A boolean flag returned by the API indicating if further pages exist. The extraction script utilizes a `while True` loop, incrementing the offset based on this flag, ensuring complete data ingestion regardless of dataset growth.

---

## 6. EXPLORATORY NOTEBOOKS

In Data Engineering, writing production code without prior data exploration leads to brittle pipelines. This project enforces a strict "Explore First, Implement Later" methodology. 

Three Jupyter Notebooks were created to understand the data before any `.py` script was written:

1.  **`exploration.ipynb`**: Analyzes the raw JSON response from the API. It identifies the payload structure (the separation of `data` and `meta`), inspects the 34 available keys per country, and maps the deeply nested dictionaries.
2.  **`transform_exploration.ipynb`**: Prototypes the flattening logic. It maps out missing values (e.g., countries without borders), identifies list structures (e.g., multiple languages), and defines the transformation rules for the final tabular format.
3.  **`analyze_exploration.ipynb`**: Acts as the drafting board for business questions. It utilizes the processed CSV to prototype Pandas queries (e.g., aggregations, sorting) ensuring the data supports the required analytics before formalizing them in the final script.

---

## 7. EXTRACT MODULE (`extract.py`)

The extraction module is responsible for safely and completely downloading the dataset from the REST Countries API.

### 7.1. Objectives
*   Connect to the API securely.
*   Handle pagination dynamically.
*   Extract the nested `objects` array.
*   Save the exact, unmodified response to local storage as `countries_raw.json`.

### 7.2. Extraction Internal Flow

```text
[ START ]
    |
    v
[ Load Environment Variables ] -> Reads API Key from .env
    |
    v
[ Loop Initiated: offset = 0 ] <--------------------------------------+
    |                                                                 |
    v                                                                 |
[ HTTP GET Request ] -> /countries/v5?limit=100&offset={offset}       |
    |                                                                 |
    v                                                                 |
[ Exception Handling ] -> `response.raise_for_status()`               |
    |                     Catches Timeout / 4xx / 5xx errors          |
    v                                                                 |
[ Payload Validation ] -> Asserts 'data', 'objects', 'meta.more'      |
    |                                                                 |
    v                                                                 |
[ Accumulate Records ] -> Appends `objects` to main list              |
    |                                                                 |
    v                                                                 |
[ Check Pagination ] -> If `meta["more"]` == True --------------------+
    |                   (Increment offset by 100)
    v (If False)
[ Save Immutable JSON ] -> Writes to data/raw/countries_raw.json
    |
    v
[ END ]
```

### 7.3. Core Functions

*   **`obter_dados_da_api(url, api_key)`**:
    *   **Parameters**: Target endpoint URL and the Bearer token.
    *   **Execution**: Manages the `while True` loop for pagination. Uses the `requests` library with a defined `timeout` to prevent infinite hanging on network failure.
    *   **Resilience**: Implements `response.raise_for_status()` to instantly fail on HTTP errors. Explicitly checks for the existence of required keys (`data`, `objects`, `meta`) and raises a `RuntimeError` if the API contract changes.
    *   **Return**: A unified list of all country dictionaries.

*   **`salvar_json(dados, caminho_arquivo)`**:
    *   Uses `Pathlib` to ensure the parent directory (`data/raw/`) exists (`mkdir(parents=True, exist_ok=True)`).
    *   Serializes the list of dictionaries to JSON using `json.dump` with `ensure_ascii=False` and `indent=4` to maintain human-readable UTF-8 encoding.

*   **`main()`**:
    *   The orchestrator. Instantiates variables, calls the extraction, handles high-level exceptions, and prints standard output logs indicating success or failure.

---

## 8. TRANSFORM MODULE (`transform.py`)

The transform module bridges the gap between raw, nested NoSQL-style data and structured, tabular analytical data. 

### 8.1. Transformation Strategy
The raw JSON contains 34 attributes per country, many of which are deeply nested dictionaries or lists of dictionaries (e.g., translations, regional flags). The objective is to filter this down to 13 high-value analytical columns and flatten lists into semicolon-separated strings to maintain a two-dimensional DataFrame structure.

### 8.2. Detailed Field Transformations

| Original Field | Found Type | Transformation Applied | Final Column(s) | Architectural Motivation |
| :--- | :--- | :--- | :--- | :--- |
| `names` | `dict` | Extracted `common` and `official` keys. Discarded `native` and `translations`. | `common_name`, `official_name` | Translations add excessive width to the dataset without analytical value for general geographic profiling. |
| `codes` | `dict` | Extracted ISO standard `alpha_2` and `alpha_3`. Discarded `fifa`, `cioc`, etc. | `alpha2_code`, `alpha3_code` | ISO codes are universal foreign keys for joining with external datasets. |
| `capitals` | `list[dict]` | Extracted the `name` key from each dictionary in the list and joined them with `; `. | `capital` | Some countries have multiple capitals. Joining them into a string preserves the 2D tabular requirement without losing data. |
| `population` | `int` | None. Carried over directly. | `population` | Raw integer format is already optimal for numerical analysis. |
| `region` | `str` | None. Carried over directly. | `region` | Core categorical variable for grouping. |
| `subregion` | `str` | None. Carried over directly. Handles missing values seamlessly. | `subregion` | Granular categorical variable. |
| `languages` | `list[dict]` | Extracted `name` key from nested dictionaries, joined with `; `. | `languages` | Preserves multilingual capabilities in a single searchable string column. |
| `currencies` | `list[dict]` | Extracted `name` key, joined with `; `. | `currencies` | Standardizes multiple currencies per nation. |
| `borders` | `list[str]` | Joined list of ISO codes with `; `. | `borders` | Transforms an array of strings into a single delimiter-separated string. |
| `coordinates` | `dict` | Split the single dictionary into two distinct float columns: `lat` and `lng`. | `latitude`, `longitude` | Essential for BI tools (e.g., PowerBI, Tableau). Separating them enables direct spatial mapping. |

### 8.3. Core Functions

*   **`carregar_json(caminho_arquivo)`**:
    *   Responsible strictly for file I/O. Reads the raw JSON and parses it into a Python list of dictionaries. Raises `FileNotFoundError` or `json.JSONDecodeError` to catch data corruption early.
    
*   **`transformar_dados(paises)`**:
    *   The functional core. Iterates through the raw list.
    *   Utilizes list comprehensions and `.join()` methods to flatten arrays inline.
    *   Constructs a new dictionary per country containing only the finalized schema.
    *   Returns a fully instantiated Pandas `DataFrame`.
    
*   **`salvar_csv(dataframe, caminho_arquivo)`**:
    *   Creates directories if necessary.
    *   Uses `df.to_csv()` with `index=False` (to prevent arbitrary row numbers from polluting the schema) and `encoding="utf-8"`.

*   **`main()`**:
    *   Orchestrates the sequence, manages paths using `Pathlib`, catches specific exceptions, and prints execution metrics (row counts).

---

## 9. ANALYZE MODULE (`analyze.py`)

The analyze module simulates an analytical engine. It reads the processed CSV and executes a series of descriptive statistical queries to answer specific business questions. 

**Architectural Principle:** The data is strictly immutable during this phase. The script only reads the CSV; it does not write or modify it.

### 9.1. Analytical Functions and Pandas Implementation

*   **`panorama_geral()`**:
    *   **Questions:** What is the shape of the dataset? Are there missing values or duplicates?
    *   **Pandas functions:** `len()`, `df.columns`, `nunique()`, `duplicated().sum()`, `isna().sum()`.
    *   **Notes:** Provides a high-level data quality overview.

*   **`analisar_populacao()`**:
    *   **Questions:** Which are the top 10 most and least populous countries? What is the global average and median population?
    *   **Pandas functions:** `nlargest(10, 'population')`, `nsmallest(10, 'population')`, `mean()`, `median()`.

*   **`analisar_regioes()`**:
    *   **Questions:** How are countries distributed geographically? Which region holds the most countries? What is the total and average population per region?
    *   **Pandas functions:** `value_counts()`, `head(1)`, `tail(1)`, `groupby('region')`, `agg()`, `sort_values()`.

*   **`analisar_idiomas()`**:
    *   **Questions:** How many distinct languages exist? What are the top 20 most spoken languages across nations?
    *   **Pandas functions:** `str.split('; ')`, `explode()`, `nunique()`, `value_counts()`.
    *   **Notes:** `explode()` is heavily utilized here to reverse the string flattening done in the Transform phase, turning a row with "English; French" into two separate rows for accurate frequency counting.

*   **`analisar_moedas()`**:
    *   **Questions:** What are the most globally utilized currencies?
    *   **Pandas functions:** `str.split()`, `explode()`, `value_counts()`.

*   **`analisar_fronteiras()`**:
    *   **Questions:** How many island/isolated nations exist? Which country has the most neighbors?
    *   **Pandas functions:** `isna().sum()`, `fillna()`, `apply(lambda)`.
    *   **Notes:** Creates a temporary column `num_borders` by splitting the string and measuring list length, accounting for empty strings.

---

## 10. FINAL DATASET DICTIONARY

The output of the Transform module is `countries_processed.csv`. Below is the data dictionary for the finalized schema.

| Column Name | Data Type | Description | Example Row Data |
| :--- | :--- | :--- | :--- |
| `common_name` | `string` | The commonly utilized name of the country. | United States |
| `official_name` | `string` | The full, official political name. | United States of America |
| `alpha2_code` | `string` | ISO 3166-1 alpha-2 country code. | US |
| `alpha3_code` | `string` | ISO 3166-1 alpha-3 country code. | USA |
| `capital` | `string` | Semicolon-separated list of capital cities. | Washington, D.C. |
| `population` | `integer` | Total number of inhabitants. | 341784857 |
| `region` | `string` | Macro geographic region. | Americas |
| `subregion` | `string` | Specific geographic sub-region. | North America |
| `languages` | `string` | Semicolon-separated list of official languages. | English |
| `currencies` | `string` | Semicolon-separated list of utilized currencies. | United States dollar |
| `borders` | `string` | Semicolon-separated list of neighbor alpha-3 codes. | CAN; MEX |
| `latitude` | `float` | Geographical latitude coordinate. | 38.0 |
| `longitude` | `float` | Geographical longitude coordinate. | -97.0 |

---

## 11. DATA QUALITY AND ANOMALIES

During the exploration and analysis phases, several inherent dataset anomalies were identified. **These are not pipeline errors or bugs**; they accurately reflect the real-world complexities of geopolitical data provided by the API:

*   **Missing Values (Nulls):** Expected and preserved as standard empty CSV fields (`NaN` in pandas).
*   **Countries without Capitals:** 5 entities (e.g., Antarctica, Bouvet Island) legitimately do not possess capitals.
*   **Countries without Borders:** 86 entities are islands or isolated territories and have no land borders.
*   **Optional Data:** Some territories lack defined subregions, official currencies, or official languages.
*   **Immutable Anomalies:** The pipeline enforces a rule to never fabricate or impute data (like filling a missing capital with "Unknown"). Data is presented exactly as reality dictates.

---

## 12. ENGINEERING DECISIONS & BEST PRACTICES

This project was built with a strict adherence to Software Engineering and Data Engineering best practices:

*   **Single Responsibility Principle (SRP):** Every script and function has one job. `extract.py` does not clean data. `transform.py` does not download data. This makes the code highly testable and robust.
*   **Small, Focused Functions:** Logic is broken down into small units (`carregar_json`, `transformar_dados`, etc.) rather than massive monolithic blocks.
*   **Type Hinting:** Extensive use of Python typing (`-> pd.DataFrame`, `url: str`) improves IDE autocompletion and acts as self-documenting code.
*   **Docstrings:** Every function is documented with standard docstrings detailing `Args:`, `Returns:`, and `Raises:`.
*   **Exception Handling:** Broad try-except blocks are avoided. The code explicitly catches expected errors like `FileNotFoundError`, `requests.exceptions.RequestException`, and `json.JSONDecodeError`, failing gracefully with descriptive logs.
*   **Pathlib over OS:** Utilized `pathlib.Path` for path management, ensuring the pipeline runs identically on Windows or Unix file systems without path separator issues.
*   **Data Immutability (Analytics):** The Analyze phase loads the CSV and performs calculations exclusively in memory. The source CSV is strictly treated as read-only.

---

## 13. EXECUTION EXAMPLES & EXPECTED OUTPUT

### Running the Extract Module
```bash
python scripts/extract.py
```
*Expected Output:*
```text
✓ Dados extraídos com sucesso. Total de registros: 250
✓ Arquivo salvo em: data/raw/countries_raw.json
```

### Running the Transform Module
```bash
python scripts/transform.py
```
*Expected Output:*
```text
✓ Dados transformados com sucesso.
✓ Total de registros: 250
✓ Arquivo salvo em:
data/processed/countries_processed.csv
```

### Running the Analyze Module
```bash
python scripts/analyze.py
```
*Expected Output Snippet:*
```text
==================================================
ANÁLISE DOS DADOS DOS PAÍSES
==================================================

========================================
PANORAMA GERAL
========================================

Total de países: 254
Total de colunas: 13
...
```

---

## 14. HOW TO RUN THE PIPELINE

### Prerequisites
*   Git
*   Conda (Miniconda/Anaconda)
*   An API Key from REST Countries (if applicable/required by the mock setup)

### Step-by-step Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/countries-data-pipeline.git
   cd countries-data-pipeline
   ```

2. **Create and activate the Conda environment:**
   ```bash
   conda create --name countries-pipeline python=3.12 -y
   conda activate countries-pipeline
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables Configuration:**
   Copy the example environment file and insert your API token.
   ```bash
   cp .env.example .env
   # Open .env and add: RESTCOUNTRIES_API_KEY=your_token_here
   ```

5. **Execute the ETL Pipeline:**
   Run the scripts sequentially:
   ```bash
   python scripts/extract.py
   python scripts/transform.py
   python scripts/analyze.py
   ```

---

## 15. FUTURE ROADMAP

While this project successfully demonstrates a batch ETL process, modern Data Engineering architectures require continuous evolution. Future iterations of this pipeline will include:

*   **Export to Parquet:** Transitioning from CSV to Apache Parquet format to enable columnar storage, drastically reducing file size and increasing read performance.
*   **PostgreSQL Integration:** Loading the final dataset into a relational database (Data Warehouse layer) using SQLAlchemy, moving beyond local file storage.
*   **Docker Containerization:** Packaging the application and its environment into a Docker container for absolute reproducibility across any operating system.
*   **Automated Testing:** Implementing `pytest` to write unit tests for individual functions (e.g., verifying transformation logic against mock JSON objects).
*   **Centralized Logging:** Replacing standard `print()` statements with Python's built-in `logging` module to capture execution telemetry (INFO, WARNING, ERROR).
*   **CI/CD Pipeline:** Utilizing GitHub Actions to automatically run tests and linting on every push.
*   **Apache Airflow Orchestration:** Wrapping the Python scripts in Airflow DAGs (Directed Acyclic Graphs) to schedule, monitor, and retry the ETL process automatically.
*   **Data Lake Storage:** Modifying the I/O operations to interface with AWS S3 or Google Cloud Storage (GCS) using `boto3` instead of local file paths.
*   **Power BI Visualizations:** Connecting a BI tool directly to the processed dataset/database to build interactive geospatial dashboards.
*   **Incremental Ingestion:** Upgrading the extract logic to only fetch records that have been modified since the last execution (Change Data Capture).

---

## 16. LESSONS LEARNED

This project solidified several core concepts:
*   **API Interactions:** Managing HTTP connections, handling API rate limits/pagination, and parsing deeply nested JSON responses.
*   **Data Wrangling:** Utilizing Pandas to dynamically unnest lists, map dictionaries, and handle `NaN` values without breaking aggregations.
*   **Project Architecture:** Structuring a project professionally with isolated environments, `.env` security, and clear separation of concerns (Extract vs. Transform vs. Analyze).
*   **Defensive Programming:** Writing resilient code that anticipates failure (e.g., network timeouts, missing JSON keys) rather than assuming ideal conditions.

---

## 17. LICENSE

This project is licensed under the **MIT License**.
See the [LICENSE](LICENSE) file for complete details.

---

## 18. AUTHOR

**Felipe Feitosa**
Computer Engineering student specializing in Data Science and Back-End development. Passionate about building robust, scalable data pipelines and solving complex architectural challenges.

* GitHub: [https://github.com/felipeft](#)
* LinkedIn: [https://www.linkedin.com/in/felipe-ft/](#)
