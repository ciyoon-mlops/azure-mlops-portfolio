# Online Endpoint Monitoring

## Purpose

Verify that Azure Monitor collects service metrics after sample
inference requests are sent to an Azure ML online endpoint.

## Test setup

- Endpoint: `iris-thomas-20261024`
- Deployment: `blue`
- Request script: `16_invoke_endpoint.py`
- Workload: repeated requests with one Iris sample
- Time zone: Korea Standard Time (UTC+09:00)

This is a small functional check, not a load test.

## Request latency

- Metric: Request Latency
- Aggregation: Average
- Unit: milliseconds

The chart shows average latency values of approximately 9–12 ms
during the visible request periods.

![Average request latency](images/request-latency.png)

These values represent the Azure Monitor endpoint metric.
They do not measure the full execution time of the local Python script.

## Deployment resource utilization

The following metrics were checked for the `blue` deployment.
Both metrics use Average aggregation and percentage units.

![Deployment CPU and memory utilization](images/deployment-resources.png)

The chart legend displays:

- CPU utilization: 0.0529%
- CPU memory utilization: 1.9948%

An earlier visible period shows CPU utilization near 20%.
Later CPU values are close to zero, while memory utilization
remains near 2%.

The chart alone does not explain the earlier CPU activity.
These observations do not establish production capacity
or performance under concurrent requests.

## Measurement context and limitations

The request script sends one Iris sample per execution.
It was executed repeatedly during the monitoring exercise.
The exact execution count and request timestamps were not recorded.

The latency chart shows the endpoint metric without a deployment
split. The CPU and memory chart shows the `blue` deployment.

The flat 0 ms sections are not evidence that requests completed
with zero latency. Request activity must be checked against
the request metric for the same period.

The CPU and memory legend values are displayed chart values.
They are not identified here as averages for the request periods.

No clear resource utilization increase associated with the
inference requests is visible in this chart.
The cause of the earlier CPU activity was not investigated.

These screenshots demonstrate metric inspection.
They do not establish request-level resource usage,
maximum throughput, or production capacity.

The request and latency charts do not align at every visible
request period. The reason for this difference was not verified.

These screenshots record separate metric observations.
They do not prove that every successful request has a matching
latency measurement in the captured charts.

## Requests by HTTP status code class

- Metric: Requests Per Minute
- Aggregation: Average
- Split by: Status Code Class

![Requests by status code class](images/request-status-codes.png)

The chart shows 2xx responses during the request periods.
The displayed 4xx value is zero.
No 5xx series is visible in this chart.

The legend value is not a total request count.
An exact error rate was not calculated from this screenshot.

## Remaining checks

- Record the resource cleanup result.