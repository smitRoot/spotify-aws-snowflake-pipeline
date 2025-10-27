

#  Spotify ETL Pipeline – AWS Lambda → S3 → Snowflake (Production-Grade)

![AWS](https://img.shields.io/badge/Cloud-AWS-orange?logo=amazonaws)
![Snowflake](https://img.shields.io/badge/Data%20Warehouse-Snowflake-blue?logo=snowflake)
![Python](https://img.shields.io/badge/Language-Python-yellow?logo=python)
![Spotify](https://img.shields.io/badge/API-Spotify-green?logo=spotify)
![Status](https://img.shields.io/badge/Architecture-Serverless-success)

This project implements a **fully automated, cloud-native ETL pipeline** to extract data from the **Spotify Web API**, process it using **AWS Lambda**, store it in **Amazon S3 (Raw + Curated zones)**, and load curated data into **Snowflake using Snowpipe** for analytics and BI dashboards.

This repository is structured using **real-world data engineering best practices** such as:

* Raw → Curated → Warehouse data lake zoning
* Serverless orchestration
* Automated warehouse ingestion with Snowpipe
* Maintainability and scalability as first-class design goals

---

## 🔷 Architecture Overview

### 🌐 AWS Extraction & Transformation Flow

![AWS ETL Flow](./images/awsetl.png)

### ❄ AWS to Snowflake Load Flow

![AWS Snowflake ETL](./images/aws_snow_ETL.png)

---

## 📂 Project Structure

```
final-spotify-pipe/
├─ src/
│  ├─ lambda_extraction/
│  │  └─ spotify_extraction_lambda.py
│  ├─ lambda_transformation/
│  │  └─ spotify_transformation_load_function.py
├─ snowflake/
│  └─ snowflake_code.sql
├─ images/
│  ├─ awsetl.png
│  └─ aws_snow_ETL.png
└─ README.md
```

---

## 🚀 Pipeline Workflow

### ✅ 1. Extract (AWS Lambda)

* Triggered via CloudWatch on schedule (e.g., daily at 6 AM UTC).
* Authenticates using the Spotify API Client Credentials Flow.
* Extracts metadata (tracks, artists, albums, playlists).
* Writes raw JSON into:

```
s3://<bucket>/raw_data/to_processed/spotify_raw_YYYY-MM-DD.json
```

### ✅ 2. Transform (AWS Lambda)

* Reads raw Spotify JSON files.
* Normalizes nested API responses using Python & Pandas.
* Writes curated CSV files to:

```
s3://<bucket>/transformed_data/<entity>/dt=YYYY-MM-DD/<entity>.csv
```

* Moves processed raw files to:

```
s3://<bucket>/raw_data/processed/
```

### ✅ 3. Load (Snowpipe → Snowflake)

* Files landing in the curated zone automatically trigger Snowpipe ingestion.
* Data is loaded into Snowflake staging tables.
* Ready for analytical querying and BI dashboards (e.g., Power BI, Tableau, Looker).

---

## 🛠 Technology Stack

| Component           | Technology           |
| ------------------- | -------------------- |
| API Source          | Spotify Web API      |
| Data Extraction     | AWS Lambda (Python)  |
| Scheduling          | Amazon CloudWatch    |
| Storage             | Amazon S3            |
| Data Transformation | AWS Lambda + Pandas  |
| Data Warehouse      | Snowflake + Snowpipe |
| Visualization       | Power BI (Optional)  |

---

## 📊 Data Flow Summary

| Stage     | Service        | Format | Destination         |
| --------- | -------------- | ------ | ------------------- |
| Extract   | AWS Lambda     | JSON   | S3 - Raw Zone       |
| Transform | AWS Lambda     | CSV    | S3 - Curated Zone   |
| Load      | Snowflake Pipe | Tables | Snowflake Warehouse |

---

## 🔧 Deployment Overview

### ▶ AWS Lambda Setup

1. Create **two Lambda functions**:

   * `spotify_extraction_lambda.py`
   * `spotify_transformation_load_function.py`
2. Assign IAM roles with access to S3 and CloudWatch.
3. Add environment variables in Lambda:

   ```
   SPOTIFY_CLIENT_ID=<your-client-id>
   SPOTIFY_CLIENT_SECRET=<your-client-secret>
   RAW_BUCKET=<your-s3-bucket>
   RAW_PREFIX=raw_data/to_processed
   ```
4. Create CloudWatch Scheduled Event (CRON) to trigger extraction Lambda.

### ▶ Snowflake Setup

1. Open `snowflake/snowflake_code.sql` in Snowflake Worksheet.
2. Execute all statements to create:

   * Database, Schema, File Format
   * Stage mapped to S3
   * Tables (songs, artists, albums)
   * Snowpipe with auto-ingest enabled

---

## 📈 Business Use Cases Enabled

* Track popularity analytics
* Artist performance monitoring
* Playlist insights & user engagement trends
* Foundation for building ML recommendation systems

---

## 🏗 Engineering Best Practices Applied

✅ Event-driven orchestration (no servers to maintain)
✅ Scalable ELT architecture
✅ Data Lake zoning for governance
✅ Automated ingestion via Snowpipe
✅ Production-ready modular design

---

## 📄 License

This repository is intended for educational and professional portfolio purposes. Extend or productionalize with CI/CD, Terraform, and secret management in enterprise environments.

---

### ⭐ If you find this project valuable, please consider starring the repository.

It demonstrates modern data engineering practices aligned with real-world industry standards.

---
As part of my commitment to staying current with modern data engineering practices, I regularly explore industry content to refine my skills and accelerate implementation. I would like to acknowledge Darshil Parmar for publishing high-quality, production-oriented content on cloud data pipelines. His video served as a strategic resource for validating architectural decisions and enhancing this project further.

