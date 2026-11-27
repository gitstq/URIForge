.PHONY: test build install clean smoke help

PYTHON ?= python3

help:
	@echo "URIForge targets: test | build | install | smoke | clean"

test:
	$(PYTHON) -m unittest discover -s tests -v

# 纯标准库，打包产物为零依赖 wheel/sdist
build:
	$(PYTHON) -m build --sdist --wheel

install:
	$(PYTHON) -m pip install -e .

smoke:
	$(PYTHON) -m uriforge.cli --version
	$(PYTHON) -m uriforge.cli resolve "http://a/b/c" "../g"

clean:
	rm -rf build dist *.egg-info __pycache__ uriforge/__pycache__ tests/__pycache__
