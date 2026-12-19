# Azure ML Pipeline

This project submits an Azure ML training pipeline from Python.
It registers the trained model and deploys that model to an online endpoint.

1. Create a compute cluster.
2. Submit one training job.
3. Submit a pipeline that trains a model and evaluates the model.
4. Register the trained model.
5. Deploy the model to an online endpoint.
6. Invoke the online endpoint.
7. Delete the online endpoint and the compute cluster.

## Prerequisites

- Python 3.10 or later
  `.github/workflows/python-ci.yml` at the repository root checks Python syntax in this directory.
  It uses Python 3.10.
  It runs when files in `mlops-pipeline` change.
  It compiles the files and does not install packages, run the scripts, or call Azure.
- An [Azure Machine Learning](https://learn.microsoft.com/azure/machine-learning/) workspace
- Permission to create a compute cluster and submit a job in that workspace
- Permission to create, invoke, and delete a managed online endpoint in that workspace
- Quota for one `Standard_D4as_v4` instance (8 DASv4 cores)
- An Azure CLI login for `DefaultAzureCredential`

The scripts use `DefaultAzureCredential`.
Run `az login` before you run the scripts.
Use an account that can access the workspace.

## Installation

Go to the `mlops-pipeline` directory.
Create a virtual environment.
Activate the virtual environment.
Install the required packages.

```bash
cd mlops-pipeline
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The prompt shows `(.venv)` after activation.
Then `python` and `pip` use that environment.

Leave the virtual environment with this command:

```bash
deactivate
```

In a new terminal, go to `mlops-pipeline` again.
Activate the virtual environment before you run a script.

Run each script from `mlops-pipeline`.
Do not set `PYTHONPATH`.

`requirements.txt` installs the packages that submit a job.
It also installs MLflow and scikit-learn.
`train.py` and `evaluate.py` run on the compute cluster.
The local virtual environment does not supply those packages to the job.
The compute environment supplies scikit-learn and MLflow.
The environment name is `sklearn-1.5`, version 53.

## Configuration

Copy the example file to `.env`.
Set your subscription, resource group, and workspace in `.env`.

```bash
cp .env.example .env
```

Do not commit `.env`.
`.gitignore` already lists `.env`.

Set every variable in the tables.
Each script reads only the variables it uses.
A script stops when one of those variables is missing.
The error message names that variable.

### Workspace variables

Use the subscription GUID.
Do not use the subscription display name.

| Variable                 | Description            |
| ------------------------ | ---------------------- |
| `AZURE_SUBSCRIPTION_ID`  | Subscription GUID      |
| `AZURE_RESOURCE_GROUP`   | Resource group name    |
| `AZURE_WORKSPACE_NAME`   | Workspace name         |

### Compute and job variables

`.env.example` gives an example for each variable.
Keep the example value.
Set a different value when the example does not fit your workspace.

| Variable                    | Example                                                                      | Description                          |
| --------------------------- | ---------------------------------------------------------------------------- | ------------------------------------ |
| `AZURE_COMPUTE_NAME`        | `cpu-cluster`                                                                | Compute name                         |
| `AZURE_COMPUTE_SIZE`        | `Standard_DS11_v2`                                                           | Compute size                         |
| `AZURE_COMPUTE_MIN_INSTANCES` | `0`                                                                        | Minimum node count                   |
| `AZURE_COMPUTE_MAX_INSTANCES` | `1`                                                                        | Maximum node count                   |
| `AZURE_COMPUTE_IDLE_SECONDS`  | `120`                                                                      | Idle seconds before scale-down       |
| `AZURE_ML_ENVIRONMENT`      | `azureml://registries/azureml/environments/sklearn-1.5/versions/53`         | Curated environment for the job      |
| `AZURE_EXPERIMENT_NAME`     | `sdk-v2-training`                                                            | Experiment name                      |
| `AZURE_JOB_DISPLAY_NAME`    | `sdk-v2-mlflow-artifact-test`                                                | Display name for the single job      |

`01_create_compute.py`, `11_submit_jobs.py`, `13_submit_pipeline.py`, and `21_del_compute.py` read `AZURE_COMPUTE_NAME`.
`01_create_compute.py` reads the compute size, the node counts, and the idle seconds.
`11_submit_jobs.py` and `13_submit_pipeline.py` read `AZURE_ML_ENVIRONMENT` and `AZURE_EXPERIMENT_NAME`.
`14_register_model.py` reads the three workspace variables.
`14_register_model.py` reads `AZURE_EXPERIMENT_NAME` when you omit `--train-job-name`.
`15_deploy_endpoint.py`, `16_invoke_endpoint.py`, and `23_del_deploy.py` read the three workspace variables.
Those three scripts do not read compute variables or job variables.
`11_submit_jobs.py` is the only script that reads `AZURE_JOB_DISPLAY_NAME`.

### GitHub Actions configuration

Repository secrets:

- `AZURE_CLIENT_ID`
- `AZURE_TENANT_ID`

Repository variables:

- `AZURE_SUBSCRIPTION_ID`
- `AZURE_RESOURCE_GROUP`
- `AZURE_WORKSPACE_NAME`

The endpoint name is generated dynamically:

`iris-ci-${{ github.run_id }}-${{ github.run_attempt }}`

The deployment workflow passes the generated name
to the Python scripts through `AZURE_ENDPOINT_NAME`.

## Usage

Run the commands from `mlops-pipeline`.
Activate the virtual environment first.

### 1. Create the compute cluster

This script creates an Azure ML compute cluster.

```bash
python 01_create_compute.py
```

The example compute name is `cpu-cluster`.
The example compute size is `Standard_DS11_v2`.
The example minimum node count is 0.
The example maximum node count is 1.
Azure ML scales the cluster down after 120 idle seconds.

### 2. Submit one training job

This script submits one command job.
The job uses `AZURE_JOB_DISPLAY_NAME`.
The job runs this command:

```text
python train.py --model_output ${{outputs.model_output}}
```

`train.py` requires `--model_output`.
The job writes a model folder.
The folder type is `uri_folder`.

```bash
python 11_submit_jobs.py
```

The script prints the job name.
The script prints the Studio URL.
The script waits until the job ends.

Open the job in Azure ML Studio.
Check the `accuracy` metric.
Check the model artifact.

### 3. Submit the pipeline

This script submits a pipeline with two steps.

```bash
python 13_submit_pipeline.py
```

The train component name is `iris_train`.
The train step display name is `train_step`.
The display name comes from the Python variable in the pipeline function.
`14_register_model.py` looks for `train_step`.
The script prints the pipeline job name.
That name is the parent job name.
The train step runs this command:

```text
python train.py --model_output ${{outputs.model_output}}
```

The train step writes a model folder.
The folder type is `uri_folder`.

The evaluate step name is `iris_evaluate`.
The evaluate step runs this command:

```text
python evaluate.py --model_input ${{inputs.model_input}}
```

The evaluate step reads the model folder from the train step.

The script prints the pipeline name.
The script prints the Studio URL.
The script waits until the pipeline ends.
The script prints the status of each step.

Open the train step in Azure ML Studio.
Check the `accuracy` metric.
Check the model artifact.
Open the evaluate step in Azure ML Studio.
Check the `eval_accuracy` metric.

The training code uses the Iris data set.
The model is a `RandomForestClassifier`.
The train step logs `n_estimators` in MLflow.
The train step logs the `accuracy` metric in MLflow.
The evaluate step logs the `eval_accuracy` metric in MLflow.

The code saves the model with `mlflow.sklearn.save_model`.
The code logs that model artifact with `mlflow.log_artifacts`.
The code does not call `mlflow.sklearn.log_model`.
Azure ML tracking does not support that API.

### 4. Register the model

Run this script after the pipeline ends.

```bash
python 14_register_model.py
```

The script reads `AZURE_EXPERIMENT_NAME`.
The script selects the latest completed pipeline in that experiment.
The script selects the completed step whose display name is `train_step`.

Pass a training step job name when you do not want the latest step.

```bash
python 14_register_model.py --train-job-name <train-step-job-name>
```

The script downloads the `model_output` folder to `downloaded_model/`.
`.gitignore` already lists `downloaded_model/`.
The script finds the folder that contains `MLmodel`.
The script adds `azureml-ai-monitoring` to `conda.yaml` in that folder.
The script adds `azureml-inference-server-http` to `conda.yaml` in that folder.
The script adds the same two packages to `requirements.txt` in that folder.
The online scoring script imports `azureml.ai.monitoring`.
The training output does not include that package.
The script registers that folder.
The model name is `iris-random-forest`.
The script prints the model name and the model version.
The same model name creates a new version.

### 5. Automated deployment with GitHub Actions

The Azure ML deployment workflow is manually triggered
using `workflow_dispatch`.

The workflow uses:

- GitHub Actions OIDC authentication
- A workspace-scoped AzureML Data Scientist role
- Registered model `iris-random-forest`, version `4`
- A unique endpoint name for each workflow run
- Deployment name `blue`
- One `Standard_D4as_v4` instance

Workflow: [azure-deploy.yml](../.github/workflows/azure-deploy.yml)

The workflow performs the following steps:

1. Install Python dependencies.
2. Authenticate to Azure using OIDC.
3. Create the online endpoint and deployment.
4. Run an inference smoke test.
5. Delete the endpoint and verify cleanup.

### 6. Deployment verification

The first workflow execution on December 19, 2026
completed successfully.

| Step | Duration |
|------|----------|
| Azure OIDC login | 10s |
| Endpoint deployment | 20m 38s |
| Inference smoke test | 4s |
| Endpoint deletion and verification | 7m 20s |
| Total workflow duration | 29m 28s |

Inference result:

```text
Response: [0]
Inference smoke test passed.
```

The endpoint list was empty after cleanup.

This workflow validates the deployment lifecycle
of a previously registered model.

## Project layout

```text
mlops-pipeline/
  .env.example
  README.md
  requirements.txt
  azure_config.py            # Loads .env and creates the Azure ML client
  01_create_compute.py       # Creates the compute cluster
  11_submit_jobs.py          # Submits one training job
  13_submit_pipeline.py      # Submits the train step and the evaluate step
  14_register_model.py       # Registers the model from the train step
  15_deploy_endpoint.py      # Deploys the model to an online endpoint
  16_invoke_endpoint.py      # Sends one sample to the online endpoint
  21_del_compute.py          # Deletes the compute cluster
  23_del_deploy.py           # Deletes the online endpoint
  src/
    train.py                 # Trains the Iris model
    evaluate.py              # Evaluates the saved model
```

## Pipeline overview

```mermaid
flowchart LR
  Create[01_create_compute] --> Compute[compute]
  Job[11_submit_jobs] --> Compute
  Pipeline[13_submit_pipeline] --> Train[iris_train]
  Train --> ModelFolder[model folder]
  ModelFolder --> Evaluate[iris_evaluate]
  ModelFolder --> Register[14_register_model]
  Register --> RegisteredModel[iris-random-forest]
  RegisteredModel --> Deploy[15_deploy_endpoint]
  Deploy --> Endpoint[online endpoint]
  Endpoint --> Invoke[16_invoke_endpoint]
  DeleteEndpoint[23_del_deploy] --> Endpoint
  Delete[21_del_compute] --> Compute
```

## Monitoring

Azure Monitor metrics were inspected after sample inference requests.

The monitoring notes include:

- Endpoint request latency
- Requests split by HTTP status code class
- Deployment CPU and memory utilization
- Screenshots, observations, and measurement limitations

See [Online Endpoint Monitoring](docs/monitoring.md)
for the recorded results.

This exercise verifies basic metric inspection.
It does not establish production capacity or complete
operational monitoring.

## Cleanup

The GitHub Actions workflow automatically attempts
to delete the endpoint after deployment and testing.

The cleanup script verifies endpoint ownership
using GitHub Actions run tags before deletion.

Verify that no online endpoints remain:

```bash
az ml online-endpoint list \
  -g MLOps-Training \
  -w MLops-training \
  -o json
```

Expected result: `[]`

If you created a training compute cluster,
delete it after completing your experiments.

```bash
python 21_del_compute.py
```

If automated cleanup fails, inspect Azure ML Studio
and remove only the resources created by that run.

Check Azure Cost Management for actual charges.

## Troubleshooting

**Missing environment variable**

The error names the missing variable.
Copy `.env.example` to `.env`.
Set the missing variable.

**Azure login failed**

Run `az login`.
Use an account that can access the workspace.
Confirm the subscription, resource group, and workspace name in `.env`.

