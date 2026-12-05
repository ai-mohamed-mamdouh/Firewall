# Firewall Action Classification
NOTE BOOK : https://colab.research.google.com/drive/1Az2WYFvq3bB6Y2iVVtL9IQxhjwC4ERDB?usp=sharing
A beginner-friendly Machine Learning and Cybersecurity project that predicts firewall actions from network connection data and displays the predictions in a live dashboard.

## 1. Project Overview

The project uses a trained **Random Forest Classifier** to predict one of three firewall actions:

| Action | Meaning |
| --- | --- |
| `allow` | Allow the connection. |
| `deny` | Reject the connection. |
| `drop` | Drop the connection. |

The model receives 11 numerical network features, including port numbers, bytes, packet counts, and connection duration.

The project has three main components:

- **FastAPI:** Receives requests, runs the trained model, and stores predictions in a SQLite database.
- **Locust:** Simulates network traffic by sending example requests to the API.
- **Streamlit:** Shows live statistics and detailed prediction logs in a web dashboard.

```mermaid
flowchart TD
    A[Locust: simulated network traffic] --> B[FastAPI: POST /predict]
    B --> C[Random Forest model]
    C --> D[SQLite: prediction logs]
    D --> E[FastAPI: stats and logs]
    E --> F[Streamlit dashboard]
```

> This is an educational simulation of firewall decisions. It does not intercept, allow, or block real network traffic.

## 2. Requirements (Windows 10 or 11)

This guide assumes Python is already installed. You also need an internet connection and a web browser. You will install **uv** and **GNU Make** in the next steps. No WSL or Docker is required.

Open **Windows PowerShell**:

1. Press the Windows key.
2. Type `PowerShell`.
3. Open **Windows PowerShell**.

Copy each command into PowerShell and press Enter. You do not need to run PowerShell as administrator.

Check Python:

```powershell
python --version
```

The project uses Python 3.12 or newer and prefers Python 3.12. uv can install that version if necessary.

## 3. Install uv

uv is a Python project manager that installs the project's dependencies and creates a virtual environment automatically.

Run the official Windows installation command:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

This downloads and runs the official installer. The execution policy option applies to this PowerShell process only.

Close PowerShell, open it again, and check the installation:

```powershell
uv --version
```

You should see a version number. If `uv` is not recognized, try the following command in the current PowerShell window:

```powershell
$env:Path = "$HOME\.local\bin;$env:Path"
uv --version
```

If that does not work, check the installation location printed by the installer. You can also install uv with `python -m pip install uv` if pip is available, then reopen PowerShell.

Official guide: [Installing uv](https://docs.astral.sh/uv/getting-started/installation/).

## 4. Install GNU Make on Windows

Make is a command-line tool that runs the shortcuts defined in the project's `Makefile`.

In PowerShell, check that Windows Package Manager (WinGet) is available:

```powershell
winget --version
```

Install GNU Make:

```powershell
winget install --id GnuWin32.Make --exact
```

Follow the installer prompts if any appear. Close PowerShell and open it again, then check:

```powershell
make --version
```

You should see a GNU Make version number.

If `make` is not recognized, the installer may not have added it to PATH. The usual installation folder is `C:\Program Files (x86)\GnuWin32\bin`. If `make.exe` is there, run:

```powershell
$makeBin = "${env:ProgramFiles(x86)}\GnuWin32\bin"
$env:Path = "$makeBin;$env:Path"
make --version
```

To make this permanent for future PowerShell windows, search Windows for **Edit environment variables for your account**, select the user `Path` variable, click **Edit**, then **New**, and add the folder containing `make.exe`. Close and reopen PowerShell after saving. If Make is installed elsewhere, use its actual folder.

If `winget` is not recognized, install or update [App Installer](https://apps.microsoft.com/detail/9nblggh4nns1) from the Microsoft Store and reopen PowerShell.

Make installation is required for the commands in this guide. Do not use `nmake` as a substitute.

## 5. Download the Project

Choose **one** of the following methods.

### Option A: Download ZIP (easiest, no Git required)

1. Open the [GitHub repository](https://github.com/ai-mohamed-mamdouh/Firewall/).
2. Click the green **Code** button and select **Download ZIP**.
3. Open your Downloads folder in File Explorer.
4. Right-click the downloaded ZIP file and select **Extract All**.
5. Open the extracted `Firewall-main` folder that contains `app.py` and `pyproject.toml` (there may be another folder inside).
6. Click the File Explorer address bar, type `powershell`, and press Enter. This opens PowerShell in the correct folder.

### Option B: Using Git (optional)

If Git is installed, run:

```powershell
cd $HOME
git clone https://github.com/ai-mohamed-mamdouh/Firewall.git
cd Firewall
```

If Git is not installed, use Option A instead, or install [Git for Windows](https://git-scm.com/download/win).

### Check the project folder

```powershell
Get-Location
Get-ChildItem
```

You should see `app.py`, `dashboard.py`, `locustfile.py`, `pyproject.toml`, `uv.lock`, `firewall_model.joblib`, and `test_samples.json`. Run all remaining commands from this folder.

## 6. Install Project Dependencies

From the project folder, run:

```powershell
make install
```

The `install` target runs `uv sync`. This creates a virtual environment named `.venv` and installs the required packages using the existing project configuration and lockfile. You do not need to run `pip install` or create a virtual environment manually.

Check the Python version used by the project:

```powershell
uv run python --version
```

If Python 3.12 is unavailable and automatic installation fails, try:

```powershell
uv python install 3.12
make install
```

The trained model and example requests are already included in the repository. **You do not need to train the model or run the notebook to start the demo.** Only load the model from a trusted source.

## 7. Run the Project

You need **three separate PowerShell windows** because the API, dashboard, and load test must run at the same time.

For each new window, open the project folder in File Explorer, click the address bar, type `powershell`, and press Enter. Alternatively, open PowerShell and use `cd` with your project folder path in quotes, for example:

```powershell
cd "$HOME\Firewall"
```

This example path is for the Git option. If you downloaded the ZIP, use your actual extracted folder path instead. Do not close the first window when starting the second or third service.

### PowerShell 1 — Start the FastAPI Server

```powershell
make api
```

Keep this window running. The API loads the saved model and creates `requests.db` automatically.

Open these links in your browser:

- [API home](http://127.0.0.1:8000/)
- [Interactive API documentation (Swagger)](http://127.0.0.1:8000/docs)

### PowerShell 2 — Start the Streamlit Dashboard

Open a second PowerShell window in the project folder and run:

```powershell
make dashboard
```

Open [http://localhost:8501](http://localhost:8501) in your browser. If Streamlit opens it automatically, use that tab.

Keep the default API address (`http://127.0.0.1:8000`) and leave live refresh enabled. The dashboard may initially show zero requests. This is normal.

### PowerShell 3 — Start Locust

Open a third PowerShell window in the project folder and run:

```powershell
make locust
```

Open [http://localhost:8089](http://localhost:8089) in your browser.

Enter these suggested settings for your first test:

| Setting | Value | Meaning |
| --- | --- | --- |
| Number of users | `10` | Maximum simulated users |
| Ramp up / Spawn rate | `2` | New simulated users started per second |
| Host | `http://127.0.0.1:8000` | Address of the local FastAPI server |

Click **Start** (or **Start swarming**, depending on the Locust version).

Locust will randomly select examples from `test_samples.json` and send them to the API. The examples contain different firewall action labels. The actual prediction is made by the model, not by Locust.

Return to the Streamlit dashboard and watch the counters and request logs update automatically.

### Service Addresses

| Service | Browser address |
| --- | --- |
| FastAPI documentation | http://127.0.0.1:8000/docs |
| Streamlit dashboard | http://localhost:8501 |
| Locust load testing | http://localhost:8089 |

## 8. What the Dashboard Shows

The dashboard refreshes approximately every two seconds while live refresh is enabled. It displays:

- Total processed prediction requests, with separate counters for allowed, denied, and dropped connections.
- A bar chart showing the distribution of predicted actions.
- Separate tables for allowed and rejected requests (Deny / Drop).
- Request ID, timestamp, API endpoint, client IP, predicted action, and all 11 input features.
- Expected action when provided by the test data, and agreement with those labels.
- Pagination and CSV export for the currently displayed page.

Scroll horizontally in a log table to see every feature. Use the rejected-action filter to view only `deny` or only `drop` predictions.

The client IP identifies the API client (usually your local machine), not the original network connection in the dataset. Replaying test samples is a demo, not an independent evaluation of model accuracy.

## 9. Test the API Manually (Optional)

You can make a prediction without Locust:

1. Visit [Swagger UI](http://127.0.0.1:8000/docs).
2. Expand `POST /predict` and click **Try it out**.
3. Replace the example request body with the JSON below.
4. Click **Execute**.

```json
{
  "features": {
    "Source Port": 57222,
    "Destination Port": 53,
    "NAT Source Port": 54587,
    "NAT Destination Port": 53,
    "Bytes": 177,
    "Bytes Sent": 94,
    "Bytes Received": 83,
    "Packets": 2,
    "Elapsed Time (sec)": 30,
    "pkts_sent": 1,
    "pkts_received": 1
  }
}
```

The API returns a `prediction` of `allow`, `deny`, or `drop`, together with the request details. The example is an input illustration; the actual prediction depends on the trained model. The optional `expected_action` field is only used for comparison in the demo.

Other API endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Check that the API is running |
| POST | `/predict` | Classify a connection and log the result |
| GET | `/stats` | Read prediction statistics |
| GET | `/logs` | Read paginated prediction records |

## 10. Make Commands Reference

Run these commands from the project folder. Each shortcut is defined in the repository's [Makefile](https://github.com/ai-mohamed-mamdouh/Firewall/blob/main/Makefile).

| Command | What it does |
| --- | --- |
| `make install` | Installs dependencies (`uv sync`). |
| `make api` | Starts FastAPI on port 8000. |
| `make dashboard` | Starts Streamlit on port 8501 (default). |
| `make locust` | Starts Locust on port 8089 (default). |

The three services must run in separate PowerShell windows. Run `make install` once before starting them.

## 11. Stop or Restart the Demo

To stop sending requests, click **Stop** in the Locust web interface. To shut down all services, press `Ctrl + C` in each of the three PowerShell windows. 

Prediction history is saved in `requests.db`, so restarting the project does not automatically clear old statistics.

To start with empty statistics, first stop all three services. From the project folder, run the following command only if you no longer need the previous logs (it deletes the database and its SQLite sidecar files):

```powershell
Remove-Item -Path requests.db,requests.db-wal,requests.db-shm -Force -ErrorAction SilentlyContinue
```

Then start the three services again. The API will create a fresh database.

## 12. Project Structure

```text
Firewall/
├── data/                    # Dataset files
├── noteBook/                # Machine learning notebook(s)
├── src/firewall_demo/       # Python package directory
├── app.py                   # FastAPI application
├── dashboard.py             # Streamlit live dashboard
├── locustfile.py             # Load test configuration
├── firewall_model.joblib    # Saved machine learning model
├── test_samples.json        # Example requests for Locust
├── pyproject.toml           # Project configuration and dependencies
├── uv.lock                  # Locked dependency versions
├── .python-version          # Python version preference
├── Makefile                 # Project command shortcuts
├── README.md                # This guide
└── requests.db              # Created automatically when the API starts
```

## 13. Common Problems

| Problem | Solution |
| --- | --- |
| `uv` is not recognized | Reopen PowerShell or follow the PATH fix in Step 3. |
| `make` is not recognized | Install GNU Make and follow the PATH instructions in Step 4. |
| `No rule to make target` or no Makefile found | Open PowerShell in the folder containing `Makefile`. |
| `No pyproject.toml found` | Use `Get-Location` and `Get-ChildItem` to confirm you are inside the Firewall folder. |
| Model or test samples file not found | Make sure you downloaded the entire repository, not only a Python file. |
| Dashboard cannot connect to API | Start PowerShell 1 first and check the API address in the dashboard sidebar. |
| Dashboard shows zero requests | Start the Locust test in the browser, not just its PowerShell process. |
| `Address already in use` | Stop the previous instance of the service using that port, then try again. |
| Model version compatibility warning | Run `make install` and use the original locked environment; if incompatible, export a trusted model using matching scikit-learn versions. |

## 14. Dataset and Technologies

The project is based on the [UCI Internet Firewall Data dataset](https://archive.ics.uci.edu/dataset/542/internet+firewall+data), which contains network firewall logs and their recorded actions.

The training project uses a Random Forest classifier to learn historical firewall decisions for the three selected classes. High accuracy on the dataset does not establish that a connection is safe, that the system detects attacks, or that it reduces real firewall workload. Some input features are available only after a connection is processed.

Technologies: Python, scikit-learn, Pandas, Joblib, FastAPI, Uvicorn, SQLite, Locust, Streamlit, uv, and GNU Make.
