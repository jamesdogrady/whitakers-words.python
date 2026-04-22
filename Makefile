# Makefile for Whitaker's words

.PHONY: all

all: data

# Executable targets are phony (see above), so we tell Make to only
# check that they exist but ignore the timestamp.  This is not
# perfect, but at least Make
# * updates the output data if the input data changes
# * builds the generator if it does not exist yet

DICTFILE.GEN: DICTLINE.GEN 
	echo g | bin/wakedict $<
	mv STEMLIST.GEN STEMLIST_generated.GEN

STEMLIST.GEN: DICTLINE.GEN 
	rm -f -- $@
	bin/sorter < stemlist-sort.txt
	mv -f -- STEMLIST_new.GEN $@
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

.PHONY: clean_data

clean_data:
	rm -f $(GENERATED_DATA_FILES) CHECKEWD.

.PHONY: clean

