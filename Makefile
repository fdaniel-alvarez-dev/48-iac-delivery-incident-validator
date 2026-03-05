.PHONY: setup demo test lint clean

PYTHON ?= python3
PYTHONPATH := src

setup:
	@$(PYTHON) -c "import sys; assert sys.version_info >= (3, 11), sys.version"
	@mkdir -p artifacts

demo: setup
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m portfolio_proof report --examples examples/bad --out artifacts/report.md
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m portfolio_proof validate --examples examples/good
	@echo "Wrote artifacts/report.md"

test:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m unittest discover -s tests -p 'test_*.py' -q

lint:
	@$(PYTHON) -m compileall -q src tests

clean:
	@rm -rf artifacts __pycache__ src/**/__pycache__ tests/**/__pycache__
