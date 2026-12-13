import os
from azure.core.exceptions import ResourceNotFoundError

from azure.ai.ml.entities import (
    ManagedOnlineEndpoint,
    ManagedOnlineDeployment,
)

from azure_config import create_ml_client, endpoint_name

# Connect to the existing Azure ML workspace.
ml_client = create_ml_client()

# Pin the model version for reproducible deployments.
registered_model = ml_client.models.get(
    name="iris-random-forest",
    version="4",
)

print(f"Model ID: {registered_model.id}")
print(f"Model name: {registered_model.name}")
print(f"Model version: {registered_model.version}")

# Load the endpoint name from the environment.
endpoint_name_value = endpoint_name()

# Verify the endpoint name before creation.
run_id = os.environ["GITHUB_RUN_ID"]
run_attempt = os.environ["GITHUB_RUN_ATTEMPT"]

expected_name = f"iris-ci-{run_id}-{run_attempt}"

if endpoint_name_value != expected_name:
    raise RuntimeError("Endpoint name mismatch. Deployment aborted.")

# Prevent overwriting an existing endpoint.
try:
    ml_client.online_endpoints.get(
        name=endpoint_name_value
    )
except ResourceNotFoundError:
    print("Endpoint name is available.")
else:
    raise RuntimeError("Endpoint already exists. Deployment aborted.")

endpoint = ManagedOnlineEndpoint(
    name=endpoint_name_value,
    description="Online inference endpoint for the Iris classifier.",
    auth_mode="key",
    tags={
        "managed_by": "github-actions",
        "run_id": run_id,
        "run_attempt": run_attempt,
    },
)

# Define the deployment. This does not create Azure resources yet.
deployment = ManagedOnlineDeployment(
    name="blue",
    endpoint_name=endpoint_name_value,
    model=registered_model.id,
    # Dsv6, Dsv7, and DSv4 are not online-endpoint SKUs. DSv2 is end of life.
    # D4as_v4 is supported and needs 8 DASv4 cores. This subscription's limit is 10.
    instance_type="Standard_D4as_v4",
    instance_count=1,
)

# Signal that endpoint creation is about to start.
if "GITHUB_OUTPUT" in os.environ:
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print("creation_started=true", file=output)

# Create the endpoint in Azure and wait for completion.
created_endpoint = ml_client.online_endpoints.begin_create_or_update(
    endpoint
).result()

# Print the endpoint status.
print(f"Endpoint name: {created_endpoint.name}")
print(f"Endpoint state: {created_endpoint.provisioning_state}")

# Create the deployment and wait for completion.
# Azure provisions a VM and prepares the model environment.
print("Creating deployment: blue")

created_deployment = (
    ml_client.online_deployments.begin_create_or_update(
        deployment
    ).result()
)

print(f"Deployment name: {created_deployment.name}")
print(f"Deployment state: {created_deployment.provisioning_state}")


# Route all endpoint requests to the blue deployment.
endpoint.traffic = {"blue": 100}

updated_endpoint = (
    ml_client.online_endpoints.begin_create_or_update(
        endpoint
    ).result()
)

print(f"Endpoint state: {updated_endpoint.provisioning_state}")
print(f"Traffic: {updated_endpoint.traffic}")
