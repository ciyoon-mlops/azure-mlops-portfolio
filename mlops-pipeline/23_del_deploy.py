import os

from azure.core.exceptions import ResourceNotFoundError
from azure_config import create_ml_client, endpoint_name


endpoint_name_value = endpoint_name()

run_id = os.environ["GITHUB_RUN_ID"]
run_attempt = os.environ["GITHUB_RUN_ATTEMPT"]

# Verify the endpoint name before deletion.
expected_name = f"iris-ci-{run_id}-{run_attempt}"

if endpoint_name_value != expected_name:
    raise RuntimeError("Endpoint name mismatch. Deletion aborted.")

ml_client = create_ml_client()

# Check whether the endpoint exists.
try:
    endpoint = ml_client.online_endpoints.get(
        name=endpoint_name_value
    )
except ResourceNotFoundError:
    print("Endpoint does not exist. Nothing to delete.")
    raise SystemExit(0)

# Verify ownership before deletion.
tags = endpoint.tags or {}

if (
    tags.get("managed_by") != "github-actions"
    or tags.get("run_id") != run_id
    or tags.get("run_attempt") != run_attempt
):
    raise RuntimeError("Endpoint ownership mismatch. Deletion aborted.")

# Delete the endpoint and its deployments.
print(f"Deleting endpoint: {endpoint_name_value}")

ml_client.online_endpoints.begin_delete(
    name=endpoint_name_value
).result()

# Verify that the endpoint has been deleted.
try:
    ml_client.online_endpoints.get(
        name=endpoint_name_value
    )
except ResourceNotFoundError:
    print("Endpoint deletion verified.")
else:
    raise RuntimeError("Endpoint still exists after deletion.")