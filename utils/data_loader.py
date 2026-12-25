# -*- coding: utf-8 -*-
import yaml

DATA_DIR = "data"


def load_yaml_data(file_path="data/test_data.yaml"):
    """加载 YAML 测试数据，路径相对项目根目录"""
    with open(file_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_interface(name):
    """加载单个接口的 YAML 用例数据：data/<name>.yaml"""
    return load_yaml_data(f"{DATA_DIR}/{name}.yaml")


def render(value, context):
    """递归替换 YAML 中的 {{ 占位符 }}，context 形如 {"唯一用户名": "at_xxx"}"""
    if isinstance(value, dict):
        return {key: render(item, context) for key, item in value.items()}
    if isinstance(value, list):
        return [render(item, context) for item in value]
    if isinstance(value, str):
        for key, replacement in context.items():
            value = value.replace("{{ " + key + " }}", str(replacement))
    return value


def case_id(case):
    """参数化用例 id：标题-用例编号前 8 位，便于追溯到用例文档"""
    return f"{case['title']}-{case['case_id'][:8]}"
