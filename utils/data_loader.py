# -*- coding: utf-8 -*-
import yaml

def load_yaml_data():
    with open("data/login_data.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)