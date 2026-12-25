# -*- coding: utf-8 -*-
import json
from openai import OpenAI
from config.settings import AI_ASSERT_CONFIG

client = OpenAI(api_key=AI_ASSERT_CONFIG["api_key"], base_url=AI_ASSERT_CONFIG["base_url"])


def ai_assert(actual, expected):
    """语义断言：用于返回内容不稳定的场景，返回 (是否通过, 原因)"""
    prompt = f"""接口测试断言：
    实际返回：{json.dumps(actual, ensure_ascii=False)}
    期望：{expected}
    返回JSON格式：{{"result": "通过/不通过", "reason": "原因"}}
    """
    resp = client.chat.completions.create(
        model=AI_ASSERT_CONFIG["model"],
        messages=[{"role": "user", "content": prompt}]
    )
    result = json.loads(resp.choices[0].message.content)
    return result["result"] == "通过", result["reason"]
