from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="cloud-infra-platform",
    version="0.1.0",
    author="Ramana S",
    author_email="ramanasu780@gmail.com",
    description="Cloud Infrastructure Monitoring & Automation Platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ramana26-2005/cloud-infra-platform",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "cimp=cli.main:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: System :: Systems Administration",
        "Environment :: Console",
    ],
)
