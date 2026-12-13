import json
import tempfile

from azure_config import create_ml_client, endpoint_name


# Connect to the existing Azure ML workspace.
ml_client = create_ml_client()

endpoint_name_value = endpoint_name()

# One Iris flower: sepal length, sepal width, petal length, petal width.
payload = {
    "input_data": [
        [5.1, 3.5, 1.4, 0.2],
    ]
}

# The invoke API reads the request from a file.
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as request_file:
    json.dump(payload, request_file)
    request_path = request_file.name

response = ml_client.online_endpoints.invoke(
    endpoint_name=endpoint_name_value,
    deployment_name="blue",
    request_file=request_path,
)

print(f"Endpoint name: {endpoint_name_value}")
print(f"Response: {response}")

# Validate the prediction result.
prediction = json.loads(response)

expected_prediction = [0]

if prediction != expected_prediction:
    raise RuntimeError(
        f"Prediction mismatch. "
        f"Expected: {expected_prediction}, "
        f"Actual: {prediction}"
    )

print("Inference smoke test passed.")
