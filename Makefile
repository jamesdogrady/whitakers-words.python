# Makefile for Whitaker's words

.PHONY: all

all: data install

# Executable targets are phony (see above), so we tell Make to only
# check that they exist but ignore the timestamp.  This is not
# perfect, but at least Make
# * updates the output data if the input data changes
# * builds the generator if it does not exist yet
PYTHON_DATA_DIR="src/whitakers_package"/data

DICTFILE.GEN: DICTLINE.GEN 
	echo g | bin/wakedict $<
	mv STEMLIST.GEN STEMLIST_generated.GEN

STEMLIST.GEN: DICTLINE.GEN 
	rm -f -- $@
	bin/sorter < stemlist-sort.txt
	mv STEMLIST_new.GEN STEMLIST.GEN
	rm -f STEMLIST_generated.GEN
	rm -f WORK.

EWDSFILE.GEN: EWDSLIST.GEN 
	bin/makeefil

EWDSLIST.GEN: DICTLINE.GEN 
	echo g | bin/makeewds $<
	LC_COLLATE=C sort -o $@ $@

INFLECTS.SEC: INFLECTS.LAT
	bin/makeinfl $<

STEMFILE.GEN INDXFILE.GEN: STEMLIST.GEN 
	echo g | bin/makestem $<

GENERATED_DATA_FILES := DICTFILE.GEN STEMFILE.GEN INDXFILE.GEN EWDSLIST.GEN \
					INFLECTS.SEC EWDSFILE.GEN STEMLIST.GEN

.PHONY: data

data: $(GENERATED_DATA_FILES)
install : data
	cp $(GENERATED_DATA_FILES) $(PYTHON_DATA_DIR)
	cp ADDONS.LAT $(PYTHON_DATA_DIR)
	cp UNIQUES.LAT $(PYTHON_DATA_DIR)

.PHONY: clean_data

clean_data:
	rm -f $(GENERATED_DATA_FILES) CHECKEWD.

.PHONY: clean

