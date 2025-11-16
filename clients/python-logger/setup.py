"""Setup script for llmops-farsi-logger"""
from setuptools import setup, find_packages

setup(
    name="llmops-farsi-logger",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
)
