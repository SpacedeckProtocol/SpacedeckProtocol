from setuptools import setup, find_packages

setup(
    name="spacedeck-sdk",
    version="6.0.0",
    description="Execution SDK for the Spacedeck Protocol. Submits typed intents through the 4-gate pipeline (Auth → Oracle → Jupiter → Jito) with PDA Budget Delegation.",
    author="Spacedeck Protocol",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "pydantic>=2.0.0",
        "httpx>=0.25.0",
    ],
)
