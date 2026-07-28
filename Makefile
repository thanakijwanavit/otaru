# Otaru Akaiwa climbing guide — static site build
#
#   make install   one-time setup
#   make topos     regenerate cropped topo diagrams  (slow: OCR per crag)
#   make site      regenerate the HTML/CSS/JS into docs/
#   make serve     preview at http://localhost:8000
#   make test      browser tests against docs/
#   make all       topos + site

PY ?= python3

.PHONY: all install topos site serve test clean app-data app-project app-build

all: topos site

install:
	$(PY) -m pip install -r src/requirements.txt
	$(PY) -m playwright install chromium
	@echo "Also required for 'make topos': tesseract-ocr and tesseract-ocr-jpn"

topos:
	$(PY) src/make_topos.py

site:
	$(PY) src/build.py

serve:
	@echo "http://localhost:8000"
	@cd docs && $(PY) -m http.server 8000

test:
	$(PY) tests/test_site.py

app-data:
	$(PY) -c "import sys;sys.path.insert(0,'src');import build;build.annotate(build.ZONES);build.export_app_json()"
	$(PY) src/app_assets.py

app-project:
	cd app && xcodegen generate

app-build: app-project
	xcodebuild -project app/AkaiwaGuide.xcodeproj -scheme AkaiwaGuide \
	  -destination 'generic/platform=iOS Simulator' -quiet build

clean:
	rm -rf build
