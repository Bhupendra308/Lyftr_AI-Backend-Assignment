from collections import defaultdict

http_requests_total = defaultdict(int)
webhook_requests_total = defaultdict(int)

def inc_http(path: str, status: int):
    http_requests_total[(path, status)] += 1

def inc_webhook(result: str):
    webhook_requests_total[result] += 1

def render_metrics() -> str:
    lines = []

    for (path, status), count in http_requests_total.items():
        lines.append(
            f'http_requests_total{{path="{path}",status="{status}"}} {count}'
        )

    for result, count in webhook_requests_total.items():
        lines.append(
            f'webhook_requests_total{{result="{result}"}} {count}'
        )

    return "\n".join(lines)
