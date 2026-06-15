"""
Setup script for NutriSip package
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="nutrisip",
    version="1.0.0",
    author="NutriSip Team",
    author_email="info@nutrisip.com",
    description="Global Healthy Beverage & Soup Recommender System",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/nutrisip",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": ["pytest", "black", "isort", "flake8"],
        "ml": ["torch", "transformers"],
        "cloud": ["boto3", "google-cloud-storage"],
    },
    entry_points={
        "console_scripts": [
            "nutrisip-api=src.api.app:main",
            "nutrisip-train=scripts.train_model:main",
            "nutrisip-generate=scripts.generate_dataset:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)