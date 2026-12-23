# Otaru Akaiwa climbing guide — static site build
#
#   make install   one-time setup
#   make topos     regenerate cropped topo diagrams  (from the scans)
#   make site      regenerate the HTML/CSS/JS into docs/
#   make serve     preview at http://localhost:8000
#   make test      browser tests against docs/
#   make all       topos + site

# Python packages come through uv, nothing is installed into the system
PY ?= uv run -q --with pillow python

.PHONY: all install topos site serve test clean app-data

all: topos site

install:
	uv run -q --with playwright python -m playwright install chromium

topos:
	uv run -q --with opencv-python-headless --with numpy python src/make_topos.py

site:
	$(PY) src/build.py

serve:
	@echo "http://localhost:8000"
	@cd docs && $(PY) -m http.server 8000

test:
	uv run -q --with playwright python tests/test_site.py

app-data:
	$(PY) -c "import sys;sys.path.insert(0,'src');import build;build.annotate(build.ZONES);build.export_app_json()"

clean:
	rm -rf build
