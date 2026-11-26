# Host COVID Tracker on AWS (shareable URL)

Your app is **not** in Docker until you build the image below. It does **not** use Amazon RDS today — it reads `src/data.csv`. You can add RDS later; for sharing, a container with the CSV bundled is enough.

**Region:** `eu-north-1` (your project region).

## 0. Prerequisites

1. Re-authenticate AWS CLI (session was expired):
   ```powershell
   aws login
   ```
2. Docker Desktop running.
3. Confirm region:
   ```powershell
   aws configure get region
   ```
   If empty: `aws configure set region eu-north-1`

## 1. Test locally in Docker

```powershell
cd "C:\Users\Nex-c\prepa-jedha\Fullstack\M08-ML_engineering\D02-Web_Dashboard"
docker build -t covid-tracker:local .
docker run --rm -p 8501:8501 covid-tracker:local
```

Open http://localhost:8501

## 2. Push image to Amazon ECR

Replace `ACCOUNT_ID` with output of `aws sts get-caller-identity --query Account --output text`.

```powershell
$REGION = "eu-north-1"
$ACCOUNT_ID = aws sts get-caller-identity --query Account --output text
$REPO = "covid-tracker"

aws ecr create-repository --repository-name $REPO --region $REGION 2>$null
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"

docker tag covid-tracker:local "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/${REPO}:latest"
docker push "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/${REPO}:latest"
```

## 3. Run on AWS App Runner (public HTTPS URL)

Create `apprunner-trust.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "build.apprunner.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Create role and service (first time only — adjust image URI):

```powershell
$IMAGE = "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/${REPO}:latest"

aws apprunner create-service `
  --service-name covid-tracker `
  --region $REGION `
  --source-configuration "ImageRepository={ImageIdentifier=$IMAGE,ImageRepositoryType=ECR,ImageConfiguration={Port=8501}},AuthenticationConfiguration={AccessRoleArn=arn:aws:iam::${ACCOUNT_ID}:role/AppRunnerECRAccessRole}" `
  --instance-configuration "Cpu=1024,Memory=2048"
```

App Runner needs an **IAM role** `AppRunnerECRAccessRole` with ECR pull policy (AWS console: App Runner → Create service → wizard creates this for you if you prefer UI).

When the service is **Running**, copy **Default domain** (e.g. `xxxxx.eu-north-1.awsapprunner.com`) — that is your share link.

## Cheaper / coursework alternatives

| Option | Effort | Cost |
|--------|--------|------|
| **Streamlit Community Cloud** | Push repo to GitHub, connect [share.streamlit.io](https://share.streamlit.io) | Free |
| **Hugging Face Spaces** | Like Jedha demo `*.hf.space` | Free tier |
| **AWS App Runner** | Above | Low while idle; check [AWS Settings billing](https://settings.aws.com/) |

## Using “Amazon DB” later

To use **RDS** or data in **S3** instead of the bundled CSV:

1. Upload `data.csv` to a bucket in `eu-north-1`.
2. In `covid.py`, set `DATA` to the HTTPS S3 URL or load via `boto3` + IAM role on App Runner.
3. RDS only matters if you switch to SQL tables — not required for this dashboard.

## Tear down (avoid charges)

```powershell
aws apprunner delete-service --service-arn <SERVICE_ARN> --region eu-north-1
aws ecr delete-repository --repository-name covid-tracker --force --region eu-north-1
```