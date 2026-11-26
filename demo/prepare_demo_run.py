"""Stage the NyxTrace demo run in one command.

Uploads demo/demo-dataset/*.csv, trains the models, builds the graph, scores a
spread of transactions across all risk bands, and prints a cheat sheet of IDs
to use during the presentation.

Requires the backend to be running (default http://127.0.0.1:8001).

    python demo/prepare_demo_run.py
    python demo/prepare_demo_run.py --base http://127.0.0.1:8001/api
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent / "demo-dataset"
FILES = ["txs_features.csv", "txs_classes.csv", "txs_edgelist.csv"]


def request(method: str, url: str, payload: dict | None = None, body: bytes | None = None,
            content_type: str | None = None, timeout: int = 300) -> dict:
    data = body
    headers: dict[str, str] = {}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def upload_dataset(base: str) -> dict:
    boundary = f"----nyxtrace{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for name in FILES:
        path = DATASET_DIR / name
        if not path.exists():
            raise SystemExit(f"Missing dataset file: {path}. Run generate_demo_dataset.py first.")
        mime = mimetypes.guess_type(name)[0] or "text/csv"
        chunks.append(f"--{boundary}\r\n".encode())
        chunks.append(f'Content-Disposition: form-data; name="files"; filename="{name}"\r\n'.encode())
        chunks.append(f"Content-Type: {mime}\r\n\r\n".encode())
        chunks.append(path.read_bytes())
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode())
    return request("POST", f"{base}/analysis/upload", body=b"".join(chunks),
                   content_type=f"multipart/form-data; boundary={boundary}")


def wait_for_training(base: str, timeout: float = 300) -> dict:
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        status = request("GET", f"{base}/ml/status")["data"]
        line = f"{status['status']} {status.get('progress', 0)}% · {status.get('message', '')}"
        if line != last:
            print(f"  {line}")
            last = line
        if status["status"] in {"completed", "failed", "error", "stale"}:
            return status
        time.sleep(2)
    raise SystemExit("Training did not finish in time.")


def collect_ids(base: str, sort: str, pages: int, size: int = 50) -> list[str]:
    ids: list[str] = []
    for page in range(1, pages + 1):
        data = request("GET", f"{base}/ml/suspicious?page={page}&page_size={size}"
                               f"&sort_by=illicit_probability&sort_order={sort}")["data"]
        ids.extend(item["transaction_id"] for item in data["items"])
    return ids


def assess(base: str, transaction_ids: list[str]) -> int:
    done = 0
    for index in range(0, len(transaction_ids), 50):
        chunk = transaction_ids[index:index + 50]
        result = request("POST", f"{base}/risk/assess/bulk", {"transaction_ids": chunk})
        done += result["data"]["assessed_count"]
    return done


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage the NyxTrace demo dataset run.")
    parser.add_argument("--base", default="http://127.0.0.1:8001/api")
    args = parser.parse_args()
    base = args.base.rstrip("/")

    print("1/5 Uploading demo dataset …")
    upload = upload_dataset(base)["data"]
    print(f"    batch {upload['batch_id']} · {upload['total_transactions']} transactions · "
          f"{upload['total_edges']} edges · {upload['label_counts']}")

    print("2/5 Training models …")
    request("POST", f"{base}/ml/train", {"threshold": 0.5})
    status = wait_for_training(base)
    if status["status"] != "completed":
        raise SystemExit(f"Training failed: {status.get('error') or status.get('message')}")

    evaluation = request("GET", f"{base}/ml/evaluation")["data"]
    metrics = evaluation["metrics"]
    print(f"    best model: {evaluation['best_model']} · accuracy {metrics['accuracy']:.3f} · "
          f"precision {metrics['precision']:.3f} · recall {metrics['recall']:.3f} · "
          f"F1 {metrics['f1']:.3f} · ROC-AUC {metrics['roc_auc']:.3f}")

    print("3/5 Building graph …")
    graph = request("POST", f"{base}/graph/build")["data"]
    print(f"    {graph['nodes']} nodes · {graph['edges']} edges")

    print("4/5 Scoring risk across the suspicious range …")
    high = collect_ids(base, "desc", 1, 60)
    borderline = collect_ids(base, "asc", 1, 30)
    lowest = [item["transaction_id"] for item in
              request("GET", f"{base}/ml/predictions?page=1&page_size=20"
                             "&sort_by=illicit_probability&sort_order=asc")["data"]["items"]]
    assessed = assess(base, list(dict.fromkeys(high + borderline + lowest)))
    print(f"    {assessed} assessments stored")

    print("5/5 Summary")
    distribution = request("GET", f"{base}/risk/distribution")["data"]["distribution"]
    print(f"    risk bands: {distribution}")

    top = request("GET", f"{base}/risk/assessments?page=1&page_size=5"
                          "&sort_by=risk_score&sort_order=desc")["data"]["items"]
    flagged = request("GET", f"{base}/ml/suspicious?page=1&page_size=5"
                              "&sort_by=illicit_probability&sort_order=desc")["data"]["items"]

    cheat_sheet = DATASET_DIR / "demo-ids.txt"
    lines = ["NyxTrace demo cheat sheet (synthetic demo dataset)", "=" * 52, ""]
    lines.append("Highest-risk transactions")
    for row in top:
        lines.append(f"  {row['transaction_id']:>10}  {row['combined_risk_score']:>6}/100  "
                     f"{row['risk_category']:<8}  ML probability {row['ml_probability'] * 100:.1f}%")
    lines.append("")
    lines.append("Top model flags (good for Transaction Analysis + SHAP)")
    for row in flagged:
        lines.append(f"  {row['transaction_id']:>10}  {row['illicit_probability'] * 100:.1f}%  "
                     f"ground truth: {row['ground_truth_label']}")
    if top:
        lines.append("")
        lines.append(f"Graph tracing: search {top[0]['transaction_id']}, then Trace upstream / downstream")
        lines.append(f"Path example: {top[0]['transaction_id']} -> {top[1]['transaction_id'] if len(top) > 1 else top[0]['transaction_id']}")
    cheat_sheet.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n" + "\n".join(lines))
    print(f"\nSaved cheat sheet to {cheat_sheet}")


if __name__ == "__main__":
    main()
