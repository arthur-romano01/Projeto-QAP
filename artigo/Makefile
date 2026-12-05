MAIN = main

.PHONY: pdf pages clean

pdf:
	latexmk -pdf -interaction=nonstopmode -halt-on-error $(MAIN).tex

pages: pdf
	@pdfinfo $(MAIN).pdf | awk '/^Pages:/ {print $$2}'

clean:
	latexmk -C $(MAIN).tex
