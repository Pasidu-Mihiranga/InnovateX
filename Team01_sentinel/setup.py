from setuptools import setup, find_packages

setup(
    name="project-sentinel",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pandas^>=2.0.0",
        "numpy^>=1.24.0",
        "streamlit^>=1.28.0",
        "plotly^>=5.17.0",
        "matplotlib^>=3.7.0",
        "python-dateutil^>=2.8.0"
    ]
)
