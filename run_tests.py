# -*- coding: utf-8 -*-
import os
import pytest
from allure_combine import combine_allure

pytest_args = [
    '-s', '-v',
    '--capture=sys',
    '--clean-alluredir',
    '--alluredir=allure-results',
    'tests'
]
pytest.main(pytest_args)
os.system("allure generate -c -o allure-report")
combine_allure("allure-report")