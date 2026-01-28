from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ollama-code-cli",
    version="0.1.0",
    author="Ollama Code CLI Team",
    author_email="",
    description="A powerful command-line interface for interacting with Ollama models for coding tasks",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ollama-code-cli/ollama-code-cli",
    package_dir={"": "src"},
    packages=find_packages(where="src", include=["ollama_code_cli", "ollama_code_cli.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "ollama>=0.1.0",
        "click>=8.0.0",
        "rich>=12.0.0",
        "pygments>=2.11.0",
        "GitPython>=3.1.0",
        "prompt-toolkit>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ollama-code=ollama_code_cli.cli:main",
            "ocode=ollama_code_cli.cli:main",
        ],
    },
)