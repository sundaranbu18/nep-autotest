PY ?= .venv/bin/python
PYTEST = $(PY) -m pytest

.PHONY: chrome install smoke regression test headed parallel feature collect report clean-auth

install:            ## create venv, install deps and browsers
	python3 -m venv .venv
	$(PY) -m pip install -U pip
	$(PY) -m pip install -r requirements.txt
	$(PY) -m playwright install --with-deps chromium   # CI; local runs use installed Chrome

chrome:             ## everything, in visible Google Chrome windows
	./run_tests.sh $(ARGS)

collect:            ## list every scenario without running it
	$(PYTEST) --collect-only -q

smoke:              ## critical path (every PR)
	$(PYTEST) -m smoke

regression:         ## everything except data-mutating scenarios
	$(PYTEST) -m "not destructive" -n auto --reruns 1

test:               ## full run, single worker
	$(PYTEST)

headed:             ## watch it run, with element highlighting
	NEP_HIGHLIGHT=true $(PYTEST) --headed --slowmo 300 $(ARGS)

parallel:
	$(PYTEST) -n auto $(ARGS)

feature:            ## make feature F=buyers  (runs tests with that marker)
	$(PYTEST) -m $(F)

report:             ## open the Allure report (needs the allure CLI)
	allure serve reports/allure-results

clean-auth:         ## force fresh logins next run
	rm -rf .auth
