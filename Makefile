.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara106 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara106 demo

grafico:
	./bin/ara106 grafico assets/grafico.svg

serve:
	./bin/ara106 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara106 grafico /tmp/ara106-grafico-check.svg
	diff assets/grafico.svg /tmp/ara106-grafico-check.svg
	./bin/ara106 demo > /dev/null
	./bin/ara106 executar exemplo/comandos-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
