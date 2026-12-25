# -*- coding: utf-8 -*-
"""构建结束后汇总 allure-results 并推送到 Lark/飞书群自定义机器人。

webhook 来源优先级：环境变量 FEISHU_WEBHOOK > Jenkins 目录下的受限文件。
本地直接运行时可通过 PYTEST_EXIT_CODE 指定构建结论。
"""
import glob
import json
import os
import sys
import urllib.request

STATUS_KEYS = ("passed", "failed", "broken", "skipped")
WEBHOOK_FILE = "/Users/a/.jenkins/feishu_webhook"
DEFAULT_JENKINS_URL = "http://127.0.0.1:8080"


def resolve_webhook():
    webhook = os.getenv("FEISHU_WEBHOOK", "").strip()
    if webhook:
        return webhook
    if os.path.isfile(WEBHOOK_FILE):
        with open(WEBHOOK_FILE, encoding="utf-8") as f:
            return f.read().strip()
    return ""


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


def resolve_build_url():
    """优先用 BUILD_URL，缺失时用 JENKINS_URL 拼出构建页地址"""
    build_url = os.getenv("BUILD_URL", "").strip()
    if build_url:
        return build_url
    jenkins_url = (
        os.getenv("JENKINS_URL", "").strip()
        or os.getenv("JENKINS_BASE_URL", "").strip()
        or DEFAULT_JENKINS_URL
    ).rstrip("/")
    job_name = os.getenv("JOB_NAME", "").strip()
    build_number = os.getenv("BUILD_NUMBER", "").strip()
    if jenkins_url and job_name and build_number:
        return f"{jenkins_url}/job/{job_name}/{build_number}/"
    return ""


def build_payload(stats, build_url, job_name, build_number, exit_code):
    """构造飞书消息卡片：彩色标题栏 + markdown 正文，报告入口为可点击文字"""
    total = sum(stats.values())
    rate = stats["passed"] / total * 100 if total else 0.0
    verdict = "成功" if exit_code == 0 else "失败"
    title = f"【{job_name} #{build_number}】构建{verdict}"
    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "template": "green" if exit_code == 0 else "red",
            "title": {"tag": "plain_text", "content": title},
        },
        "elements": [
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**通过率：**{rate:.1f}%（{stats['passed']}/{total}）",
                },
            },
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": (
                        f"**失败：**{stats['failed']}　"
                        f"**异常：**{stats['broken']}　"
                        f"**跳过：**{stats['skipped']}"
                    ),
                },
            },
            {"tag": "hr"},
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": (
                        f"[构建页]({build_url}) ｜ "
                        f"[Allure 报告]({build_url}allure)"
                    ),
                },
            },
        ],
    }
    log_text = (
        f"{title}\n"
        f"通过率：{rate:.1f}%（{stats['passed']}/{total}）\n"
        f"失败：{stats['failed']}　异常：{stats['broken']}　跳过：{stats['skipped']}\n"
        f"构建页 / Allure 报告：卡片内可点击"
    )
    return {"msg_type": "interactive", "card": card}, log_text


def send(webhook, payload):
    body = json.dumps(payload).encode()
    request = urllib.request.Request(
        webhook, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read().decode()


def notify(exit_code=0, result_dir="allure-results"):
    """推送构建结果，返回是否已发出"""
    webhook = resolve_webhook()
    if not webhook:
        print("[Lark] 未找到 webhook，跳过推送")
        return False

    payload, log_text = build_payload(
        collect(result_dir),
        resolve_build_url(),
        os.getenv("JOB_NAME", "api_test"),
        os.getenv("BUILD_NUMBER", ""),
        exit_code,
    )
    print("[Lark] 推送内容:\n" + log_text)
    print("[Lark] 响应:", send(webhook, payload))
    return True


def main():
    notify(int(os.getenv("PYTEST_EXIT_CODE", "0") or 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
