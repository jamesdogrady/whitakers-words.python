#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import asyncio
import sys

# --- Dependencies (Imported from previously migrated modules) ---
from .words_main import WordsMainService
from .latin_utils_config import ConfigurationMode

async def main() -> None:
    """
    Main entry point for the MEANINGS utility.
    Maps to 'procedure Meanings'.
    """
    try:
        # The Ada procedure delegates execution to the core Words_Main logic.
        # It specifically sets the configuration to 'Only_Meanings'.
        # This mode prioritizes dictionary definitions over full grammatical parsing.
        
        words_service = WordsMainService()
        
        # As noted in the source, language shifts in arguments must be handled at this stage 
        # because subsequent parsing ignores non-letter characters.
        await words_service.run(ConfigurationMode.ONLY_MEANINGS) #

    except Exception as e:
        print(f"MEANINGS utility terminated on exception: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    # Standard entry point for the standalone MEANINGS utility
    asyncio.run(main())
