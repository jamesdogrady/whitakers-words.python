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
from typing import NoReturn
import logging

# --- Dependencies (Imported from previously migrated modules) ---
from .banner  import BannerService
from .makedict import MakeDictService
from ..latin_utils import PrefaceService
from ..latin_utils.latin_utils_all_config  import dev_params,config
from ..support_utils.initialize_logging import initialize_logging

logger = logging.getLogger(__name__)
def main() -> NoReturn:
    """
    Main entry point for the MAKEDICT utility.
    Maps to 'procedure MAKEDICT_MAIN'.
    """
    initialize_logging()
    try:
        # 1. Initialize core infrastructure services
        # Note: PrefaceConfig would ideally be loaded from a global CONFIG package
        preface = PrefaceService()
        
        # 2. Instantiate component services
        banner_service = BannerService(preface)
        makedict_service = MakeDictService(porting=False)

        # 3. Execution flow
        # Ada: BANNER.BANNER_MAKEDICT;
        banner_service.banner_makedict()
        
        # Ada: MAKEDICT;
        makedict_service.run()

    except Exception as e:
        print(f"\nMAKEDICT_MAIN terminated on exception: {e}", file=sys.stderr)
        sys.exit(1)
    
    sys.exit(0)

if __name__ == "__main__":
    # Standard entry point for the standalone utility
    main()
