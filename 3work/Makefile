PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test examples clean

test:
	$(PYTHON) -m unittest discover -s tests -v

examples:
	mkdir -p out
	$(PYTHON) src/__main__.py -o out/server.toml < examples/server.conf
	$(PYTHON) src/__main__.py -o out/greenhouse.toml < examples/greenhouse.conf
	$(PYTHON) src/__main__.py -o out/physics.toml < examples/physics.conf

clean:
	rm -rf out