import subprocess
import sys
from pathlib import Path

base_dir = Path(__file__).resolve().parent

subprocess.run([
    sys.executable, "-m", "pytest", "./tests",
    "--alluredir=allure-results", "--clean-alluredir"
], cwd=base_dir)
subprocess.run([
    "allure", "generate", "allure-results",
    "-o", "allure-report", "--clean"
], cwd=base_dir)
subprocess.run(["allure", "open", "allure-report"], cwd=base_dir)


"""
python3 -m pytest api_test.py --alluredir=allure-results --clean-alluredir

allure generate allure-results -o allure-report --clean

allure open allure-report 

"""
