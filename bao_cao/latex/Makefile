# Biên dịch báo cáo LaTeX. Cần TeX Live (xelatex, bibtex, latexmk).
#   make        -> main.pdf
#   make xem    -> biên dịch rồi mở PDF
#   make sach   -> xóa file trung gian
TEN = main

all: $(TEN).pdf

$(TEN).pdf: FORCE
	latexmk $(TEN).tex

xem: all
	xdg-open $(TEN).pdf >/dev/null 2>&1 || wslview $(TEN).pdf

sach:
	latexmk -C $(TEN).tex
	rm -f *.bbl *.run.xml *.synctex.gz

FORCE:
.PHONY: all xem sach FORCE
