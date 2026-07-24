from __future__ import annotations
from typing import Final, List, Optional, TextIO
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import  (
    NullStemType,
    MAX_STEM_SIZE,
    DecnRecord,
    MAX_MEANING_SIZE
)
from ..dictionary_package import (
    DictionaryKind, 
    VerbEntry,
    PartEntry, 
    PartEntryIOService,
)
from ..support_utils import LineStuffService
from ..latin_utils import StringsPackage
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord,TranslationRecordIOService
from ..inflections_package.latin_utils_inflections_package_stem_type_io import StemTypeIOService

# --- Constants & Offsets ---
# Precise character offsets derived from the Ada fixed-width parsing logic
START_STEM_1: Final[int] = 0
START_STEM_2: Final[int] = START_STEM_1 + MAX_STEM_SIZE + 1
START_STEM_3: Final[int] = START_STEM_2 + MAX_STEM_SIZE + 1
START_STEM_4: Final[int] = START_STEM_3 + MAX_STEM_SIZE + 1
START_PART: Final[int] = START_STEM_4 + MAX_STEM_SIZE + 1

# --- Custom Exceptions ---

class MakeDictError(Exception):
    """Base exception for MAKEDICT processing errors."""
    pass

# --- Migration Service ---

class MakeDictService:
    """
    Expert migration of the Ada MAKEDICT procedure to Python 3.12+.
    Converts DICTLINE text files into binary DICTFILE records and STEMLIST text indexes.
    """

    def __init__(self, porting: bool = True):
        # Maps to the PORTING boolean constant in the Ada body
        self.porting: bool = porting 
        #self.fn_manager = LatinFileNameManager()
        self.dict_file=None
        self.strings_service = StringsPackage()
        self.line_service = LineStuffService()

    def run(self) -> None:
        """
        Main execution logic for the MAKEDICT procedure.
        Handles interactive selection, file management, and record processing.
        """
        #
        print("Takes a DICTLINE.D_K and produces a STEMLIST.D_K and DICTFILE.D_K")
        print("This version inserts ESSE when D_K = GEN")
        
        # Interactive selection mapping to the Choice variable logic
        choice = input("What dictionary to list, GENERAL or SPECIAL (Reply G or S) => ").strip().upper()
        suffix = ""
        if choice.startswith('G'):
            d_k = DictionaryKind.General
            suffix="GEN"
        elif choice.startswith('S'):
            d_k = DictionaryKind.Special
            suffix="SPECIAL"
        else:
            print("No such dictionary")
            return

        # System-dependent file naming
        #input_name = self.fn_manager.add_file_name_extension("DICTLINE", d_k.name)
        #dict_file_name = self.fn_manager.add_file_name_extension("DICTFILE", d_k.name)
        #stem_list_name = self.fn_manager.add_file_name_extension("STEMLIST", d_k.name)
        input_name = "DICTLINE." + suffix
        dict_file_name = "DICTFILE." + suffix
        stem_list_name = "STEMLIST." + suffix

        j: int = 0  # Record counter (DICT_IO.COUNT)

        try:
            if not Path(input_name).exists():
                print(f"File {input_name} not found.")
                return

            with open(input_name, "r", encoding="utf-8") as input_file:
                # Open binary DICTFILE for direct record writing
                #async with self.dict_io.open_for_write(dict_file_name) as dict_file:
                with open(dict_file_name,"w") as dict_file:
                    
                    stem_list: Optional[TextIO] = None
                    if not self.porting:
                        # Only open STEMLIST if porting is False
                        stem_list = open(stem_list_name, "w", encoding="utf-8")

                    # --- Main Record Processing Loop ---
                    for line in input_file:
                        if not self.strings_service.trim(line):
                            continue

                        j += 1
                        try:
                            entry = self._parse_line(line)
                            
                            # Ada: DICT_IO.WRITE(DICT_FILE(D_K), DE, J);
                            #await dict_file.write(entry, j)
                            print("Got Entry:",entry);
                            dict_file.write(DictionaryEntryIOService.put_to_string(entry)+ "\n")

                            if stem_list:
                                self._write_to_stem_list(stem_list, entry, j)

                        except Exception as e:
                            print(f"Exception at record {j}: {e}")
                            print(f"Line content: {line.strip()}")

                    # --- Special Logic for ESSE (Verb 'to be') ---
                    print("Starting to create esse")
                    if d_k == DictionaryKind.General:
                        j += 1
                        esse_entry = self._create_esse_entry()
                        #await dict_file.write_record(esse_entry, j)
                        dict_file.write(DictionaryEntryIOService.put_to_string(esse_entry))
                        if stem_list:
                            self._write_to_stem_list(stem_list, esse_entry, j)

                    if stem_list:
                        stem_list.close()

            print(f"Finished processing {j} records.")

        except Exception as e:
            raise MakeDictError(f"MAKEDICT failed: {e}")

    def _parse_line(self, line: str) -> DictionaryEntry:
        """
        Parses a fixed-width DICTLINE into a DictionaryEntry.
        Uses the exact offsets defined by the Ada START_STEM constants.
        """
        # Slicing logic to capture stems and parts
        stem1,last = StemTypeIOService.get_from_string(line[START_STEM_1 : START_STEM_1 + MAX_STEM_SIZE])
        stem2,last= StemTypeIOService.get_from_string(line[START_STEM_2 : START_STEM_2 + MAX_STEM_SIZE])
        stem3,last =  StemTypeIOService.get_from_string(line[START_STEM_3 : START_STEM_3 + MAX_STEM_SIZE])
        stem4,last =     StemTypeIOService.get_from_string(line[START_STEM_4 : START_STEM_4 + MAX_STEM_SIZE])
        stems = [ stem1,stem2,stem3,stem4 ]
        print("HERE",line)

        (part,last) = PartEntryIOService.get_from_string(line[START_PART:])
        last=last+START_PART
        print("HERE:  getting translation from",line[last:],last)
        (tran,last) = TranslationRecordIOService.get_from_string(line[last:])
        last=last+START_PART
        meaning = line[last:].strip()[:MAX_MEANING_SIZE]
        print("HERE",type(part),type(tran));

        print("Got stems", type(stems))
        return DictionaryEntry(stems=stems, part=part, tran=tran, mean=meaning)

    def _create_esse_entry(self) -> DictionaryEntry:
        tran=TranslationRecord(freq=FrequencyType.A),
        """Manually constructs the ESSE entry for the GENERAL dictionary."""
        stem1,_rem = StemTypeIOService.get_from_string("s".ljust(18))
        stem2, rem,= StemTypeIOService.get_from_string(" ".ljust(18))
        stem3,rem  = StemTypeIOService.get_from_string("fu".ljust(18))
        stem4,rem  = StemTypeIOService.get_from_string("fut".ljust(18))
        return DictionaryEntry(
            stems=[stem1,stem2,stem3,stem4],
            part=PartEntry(Pofs=PartOfSpeecType.V, v=VerbEntry(con=DecnRecord(which=5, var=1), kind="TO_BE")),
            tran=TranslationRecord(freq=FrequencyType.A),
            mean="be; exist; (also used to form verb perfect passive tenses) with NOM PERF PPL"
        )

    def _write_to_stem_list(self, f: TextIO, de: DictionaryEntry, index: int) -> None:
        """
        Writes valid stems to the STEMLIST index file.
        Implements the conditional logic for nouns, adjectives, and verbs.
        """
        for i, stem_value in enumerate(de.stems, start=1):
            stem= StemTypeIOService.put_to_string(stem_value)
            if stem.strip() and stem != NullStemType:
                # Mirroring the formatting for the secondary index file
                line = f"{stem:<19} {de.part.pofs.name:<5} {i:>2} {index:>6}\n"
                f.write(line)

# --- Public API Stubs ---

def run_makedict() -> None:
    """Entry point for the MAKEDICT service logic."""
    pass
