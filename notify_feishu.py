# -*- coding: utf-8 -*-
"""构建结束后汇总 allure-results 并推送到 Lark/飞书群自定义机器人。

依赖环境变量：
- FEISHU_WEBHOOK：群机器人 webhook 地址（由 Jenkins 凭据注入）
- PYTEST_EXIT_CODE：pytest 退出码，决定构建结论
- BUILD_URL / JOB_NAME / BUILD_NUMBER：Jenkins 内置变量
"""
import glob
import json
import os
import sys
import urllib.request

STATUS_KEYS = ("passed", "failed", "broken", "skipped")


def collect(result_dir="allure-results"):
    """统计 allure 结果文件里的用例状态分布"""
    stats = dict.fromkeys(STATUS_KEYS, 0)
    for path in glob.glob(os.path.join(result_dir, "*-result.json")):
        try:
            with open(path, encoding="utf-8") as f:
                status = json.load(f).get("status")
        except (OSError, ValueError):
            continue
        if status in stats:
            stats[status] += 1
    return stats


def build_text(stats, build_url, job_name, build_number, exit_code):
    total = sum(stats.values())
    rate = stats["passed"] / total * 100 if total else 0.0
    verdict = "成功" if exit_code == 0 else "失败"
    return (
        f"【{job_name} #{build_number}】构建{verdict}\n"
        f"通过率：{rate:.1f}%（{stats['passed']}/{total}）\n"
        f"失败：{stats['failed']}　异常：{stats['broken']}　跳过：{stats['skipped']}\n"
        f"构建页：{build_url}\n"
        f"Allure 报告：{build_url}allure"
    )


def send(webhook, text):
    payload = json.dumps({"msg_type": "text", "content": {"text": text}}).encode()
    request = urllib.request.Request(
        webhook, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read().decode()


def main():
    webhook = os.getenv("FEISHU_WEBHOOK", "").strip()
    if not webhook:
        print("[Lark] 未配置 FEISHU_WEBHOOK，跳过推送")
        return 0

    exit_code = int(os.getenv("PYTEST_EXIT_CODE", "0") or 0)
    text = build_text(
        collect(),
        os.getenv("BUILD_URL", ""),
        os.getenv("JOB_NAME", "api_test"),
        os.getenv("BUILD_NUMBER", ""),
        exit_code,
    )
    print("[Lark] 推送内容:\n" + text)
    print("[Lark] 响应:", send(webhook, text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
