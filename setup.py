from os.path import abspath, dirname, exists, join

from setuptools import setup

long_description = None
if exists("README.md"):
    with open("README.md", encoding="utf-8") as file:
        long_description = file.read()

def parse_requirements(path):
    with open(abspath(join(dirname(__file__), path)), encoding="utf-8") as f:
        return [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]

install_reqs = parse_requirements("requirements.txt")

setup(
    name="m3u8",
    author="Globo.com",
    version="6.0.0",
    license="MIT",
    zip_safe=False,
    include_package_data=True,
    install_requires=install_reqs,
    packages=["m3u8"],
    url="https://github.com/globocom/m3u8",
    description="Python m3u8 parser",
    long_description=long_description,
    long_description_content_type="text/markdown",
    python_requires=">=3.9",
)
