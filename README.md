# SmartResolve - AI-Powered Customer Complaint Classification System

SmartResolve is a web application where customers submit complaints and an administrator reviews and resolves them. A machine learning model reads each complaint and **suggests a category** (Billing, Technical, Delivery, Product Quality or Customer Service) so the administrator can route it faster.

The prediction is a **suggestion, not a guarantee**. If the ML service is down, or the model is not confident, the complaint is still saved and flagged as **"Needs review"**.

> **Project status:** all planned features are implemented and were tested manually with Postman and the browser. See [Limitations](#limitations) for what this version does *not* do.

---

## Features

| Area | What it does |
|---|---|
| Customer page | Submit a complaint (name, email, text) and receive a reference number |
| Validation | Input is validated on the server, and each field returns a clear error message |
| ML classification | A Python Flask service predicts the category using TF-IDF and Logistic Regression |
| Admin dashboard | Lists complaints (newest first) with predicted category, status, date and actions |
| Status management | Admin moves a complaint through `OPEN`, `IN_PROGRESS` and `RESOLVED` |
| Details and delete | View full complaint text in a pop-up, or delete a complaint |
| Resilience | The complaint is saved even when the ML service is unreachable (category left empty) |

---

## Architecture

```
┌──────────────────────────────┐
│ Browser (HTML, CSS, JS)      │   index.html (customer)  /  admin.html (admin)
└──────────────┬───────────────┘
               │  HTTP + JSON (Fetch API)
               ▼
┌────────────────────────────────────────────────┐
│ Spring Boot backend (port 8080)                │
│   Controller -> Service -> Repository          │
└───────┬────────────────────────────┬───────────┘
        │ JPA / Hibernate (JDBC)     │ HTTP + JSON (RestClient, 3 s timeout)
        ▼                            ▼
┌────────────────┐        ┌───────────────────────────────────┐
│ MySQL 8        │        │ Flask ML service (port 5000)      │
│ smartresolve_db│        │ TF-IDF + Logistic Regression      │
└────────────────┘        └───────────────────────────────────┘
```

### Request flow: submitting a complaint

1. The customer fills in the form, and JavaScript sends `POST /api/complaints` with JSON.
2. `ComplaintController` converts the JSON to a DTO and validates it (`@Valid`). Invalid input returns **400**.
3. `ComplaintService` calls `MlServiceClient`, which sends the text to Flask (`POST /predict`).
4. Flask cleans the text, applies TF-IDF, and the model returns a category and a confidence value.
5. The service keeps the category only if it is one of the five known categories **and** the confidence is at or above the configured minimum; otherwise it stays `null`.
6. `ComplaintRepository.save()` stores the complaint in MySQL (Hibernate generates the `INSERT`).
7. The API returns **201 Created** with the saved complaint, and the page shows a confirmation.

---

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Java 21, Spring Boot 4.2.0, Spring Web MVC, Spring Data JPA, Hibernate, Bean Validation, Maven |
| Database | MySQL 8 |
| ML | Python, pandas, NumPy, scikit-learn (TF-IDF, Logistic Regression), Joblib |
| ML API | Flask |
| Frontend | HTML, CSS, JavaScript (Fetch API), served by Spring Boot as static files |
| Tools | IntelliJ IDEA, VS Code, Postman, MySQL Workbench, Git |

---

## Project structure

```
smartresolve/
├── pom.xml
├── src/main/java/com/smartresolve/
│   ├── SmartresolveApplication.java
│   ├── client/MlServiceClient.java        # calls the Flask service, handles failures
│   ├── controller/ComplaintController.java
│   ├── service/ComplaintService.java
│   ├── repository/ComplaintRepository.java
│   ├── model/Complaint.java               # JPA entity
│   ├── dto/                               # ComplaintRequest, StatusUpdateRequest
│   └── exception/                         # custom 404 + global exception handler
├── src/main/resources/
│   ├── application.properties
│   ├── application-local.properties.example
│   └── static/                            # index.html, admin.html, css/, js/
└── ml-service/
    ├── generate_dataset.py                # builds the synthetic dataset
    ├── prepare_data.py                    # train/test split
    ├── text_utils.py                      # shared text cleaning
    ├── train_model.py                     # trains and saves the model
    ├── evaluate_model.py                  # metrics on the held-out test set
    ├── app.py                             # Flask prediction API
    ├── requirements.txt
    ├── data/                              # complaints.csv, train.csv, test.csv
    └── models/complaint_classifier.joblib
```

---

## Getting started

### Prerequisites

- Java 21 (JDK)
- MySQL 8 (server running on port 3306)
- Python 3 (developed with Python 3.13)
- Git

### 1. Clone

```
git clone https://github.com/ruddhuresh/SmartResolve.git
cd SmartResolve
```

### 2. Create the database

Run this in MySQL (for example in MySQL Workbench):

```sql
CREATE DATABASE IF NOT EXISTS smartresolve_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE smartresolve_db;

CREATE TABLE complaints (
    id                 BIGINT       NOT NULL AUTO_INCREMENT,
    customer_name      VARCHAR(100) NOT NULL,
    customer_email     VARCHAR(150) NOT NULL,
    complaint_text     TEXT         NOT NULL,
    predicted_category VARCHAR(50)  NULL,
    status             VARCHAR(20)  NOT NULL DEFAULT 'OPEN',
    created_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
);
```

The application uses `spring.jpa.hibernate.ddl-auto=validate`, so it **checks** that the table matches the entity but never changes your schema.

### 3. Configure your database credentials

Credentials are **not** stored in the repository. Copy the example file and put in your own MySQL username and password:

```
copy src\main\resources\application-local.properties.example src\main\resources\application-local.properties
```

Then edit `src/main/resources/application-local.properties`. This file is listed in `.gitignore` and must never be committed.

### 4. Start the ML service

```
cd ml-service
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Flask listens on `http://127.0.0.1:5000`. Check it with `GET http://127.0.0.1:5000/health`, which returns `{"status": "ok"}`.

A trained model is included in `ml-service/models/`. To rebuild it from scratch (run these inside `ml-service` with the environment active):

```
python generate_dataset.py
python prepare_data.py
python train_model.py
python evaluate_model.py
```

### 5. Start the Spring Boot backend

Open the project in IntelliJ IDEA and run `SmartresolveApplication`, or from the project root:

```
mvnw.cmd spring-boot:run
```

### 6. Open the application

| Page | URL |
|---|---|
| Submit a complaint | http://localhost:8080/ |
| Admin dashboard | http://localhost:8080/admin.html |

### Configuration

| Property (`application.properties`) | Default | Meaning |
|---|---|---|
| `ml.service.url` | `http://127.0.0.1:5000` | Address of the Flask service |
| `ml.service.timeout-ms` | `3000` | Connect and read timeout for the ML call |
| `ml.service.min-confidence` | `0.30` | Predictions below this confidence are not saved (starting value, adjustable) |

---

## REST API

Base URL: `http://localhost:8080`

| Method | Endpoint | Purpose | Success | Errors |
|---|---|---|---|---|
| POST | `/api/complaints` | Create a complaint | 201 | 400 |
| GET | `/api/complaints` | List complaints, newest first | 200 | - |
| GET | `/api/complaints/{id}` | Get one complaint | 200 | 404 |
| PUT | `/api/complaints/{id}/status` | Update the status | 200 | 400, 404 |
| DELETE | `/api/complaints/{id}` | Delete a complaint | 204 | 404 |

### Create a complaint

`POST /api/complaints`

```json
{
  "customerName": "Asha Raman",
  "customerEmail": "asha@example.com",
  "complaintText": "I was charged two times for the same order and want my money back"
}
```

Validation: name required (max 100 characters), email valid (max 150), complaint text 10 to 5000 characters.

Response `201 Created`:

```json
{
  "id": 1,
  "customerName": "Asha Raman",
  "customerEmail": "asha@example.com",
  "complaintText": "I was charged two times for the same order and want my money back",
  "predictedCategory": "Billing",
  "status": "OPEN",
  "createdAt": "2026-12-10T10:00:00"
}
```

`predictedCategory` is `null` when the ML service is unavailable or not confident enough.

### Update the status

`PUT /api/complaints/{id}/status`

```json
{ "status": "IN_PROGRESS" }
```

Allowed values: `OPEN`, `IN_PROGRESS`, `RESOLVED` (case-sensitive).

### Error format

```json
{
  "timestamp": "2026-12-10T10:00:00",
  "status": 400,
  "error": "Bad Request",
  "message": "Validation failed",
  "errors": {
    "customerEmail": "Customer email must be a valid email address"
  }
}
```

### ML service (Flask)

| Method | Endpoint | Request | Response |
|---|---|---|---|
| GET | `/health` | - | `{"status": "ok"}` |
| POST | `/predict` | `{"text": "..."}` | `{"category": "Billing", "confidence": 0.4942}` |

Invalid input returns `400` with `{"error": "..."}`.

---

## Machine learning

### Pipeline

```
complaint text -> clean (lowercase, letters only) -> TF-IDF (1-2 word n-grams)
               -> Logistic Regression -> category + confidence
```

- **TF-IDF** converts text into numbers: words that are frequent in one complaint but rare across all complaints get a higher weight.
- **Logistic Regression** learns a weight for each word and category, scores all five categories, and converts the scores into probabilities.
- The same `clean_text` function is used for training and for live predictions.

### Dataset

The dataset is **synthetic**: 1,000 complaints (200 per category) generated by `generate_dataset.py` from phrase templates, including shared sentences, overlapping topics, and some complaints that mention a second problem. It was split 80/20 into 800 training and 200 test complaints, stratified by category.

### Results (held-out test set, 200 complaints)

| Metric | Value |
|---|---|
| Accuracy | 0.930 |
| Macro precision / recall / F1 | 0.932 / 0.930 / 0.930 |

| Category | Precision | Recall | F1 |
|---|---|---|---|
| Billing | 0.947 | 0.900 | 0.923 |
| Customer Service | 0.973 | 0.900 | 0.935 |
| Delivery | 0.860 | 0.925 | 0.892 |
| Product Quality | 0.950 | 0.950 | 0.950 |
| Technical | 0.929 | 0.975 | 0.951 |

**Read these numbers with care.** The data is synthetic and the test set comes from the same templates as the training set, so the scores show that the pipeline works. They are **not** an estimate of accuracy on real customer complaints. Average confidence was 0.69 on correct predictions and 0.47 on wrong ones.

In a small manual check with five newly worded complaints, four were classified as expected and one refund complaint ("My refund has not come even after three weeks") was labeled Delivery. This is a spot check, not a measured accuracy.

---

## Design decisions

| Decision | Reason |
|---|---|
| Layered architecture (controller, service, repository) | Each layer has one job, so changes stay local |
| DTOs for input | Clients can send only the fields they should and cannot set `id`, `status` or `predictedCategory` |
| Global exception handler | Every error has the same JSON shape, and controllers stay clean |
| `ddl-auto=validate` | The schema is controlled by SQL, and Hibernate only checks it |
| Credentials in a git-ignored profile file | Passwords never reach GitHub |
| ML service is separate | Python holds the ML libraries, and the model can be retrained or replaced without touching Java |
| `predicted_category` is nullable | A complaint is never lost because the ML service failed |
| `textContent` instead of `innerHTML` in the frontend | Complaint text is displayed as plain text, which prevents script injection |

---

## Limitations

- **Synthetic training data.** Real complaints would be more varied, and a real labeled dataset is needed to measure true performance.
- **English only.** The text cleaning keeps only English letters.
- **Mixed complaints** that describe several problems are ambiguous, and the label is the first problem mentioned in the generated data.
- **No authentication.** The admin page and API are open. A real deployment needs login and roles (for example Spring Security).
- **No pagination or search** on the dashboard.
- **Statuses and categories are stored as plain strings**, validated in code, not as enums.
- **No automated tests yet.** The endpoints were tested manually with Postman and the browser.
- **Flask development server.** Not suitable for production; a production WSGI server would be needed.

## Future enhancements

- Authentication and an admin role (Spring Security, JWT)
- A larger, real, labeled dataset and periodic retraining
- Show confidence on the dashboard and let the admin correct the category
- Pagination, search and filtering on the server
- Automated unit and integration tests
- Docker setup for the three services

---

## Screenshots

<img width="1917" height="866" alt="Screenshot 2026-12-10 144719" src="https://github.com/user-attachments/assets/ea7f3db1-fbf9-4fcf-a1a1-73799236f5db" />

<img width="1917" height="807" alt="Screenshot 2026-12-10 144708" src="https://github.com/user-attachments/assets/2cbedcb8-c5c4-4a20-9682-1d48c7277809" />
<img width="1917" height="816" alt="Screenshot 2026-12-10 144640" src="https://github.com/user-attachments/assets/154efef7-7b20-4566-8837-0bdbf5e701c5" />
<img width="1908" height="862" alt="Screenshot 2026-12-10 144632" src="https://github.com/user-attachments/assets/3e6ee228-ddca-4ae4-a101-5cfa023a5205" />





---

## Author

Built by [ruddhuresh](https://github.com/ruddhuresh) as a final-year project.
