"""Check cited identifiers without guessing between uploaded files."""
import re
ID = r'(?:[A-Za-z][\w-]*:)?(?:\d+(?:\.\d+)*|¶\d+|\([A-Za-z0-9]{1,3}\))'
NUMBERED = r'(?:[A-Za-z][\w-]*:)?(?:\d+\.\d+(?:\.\d+)*|¶\d+)'
CITATION = re.compile(r'\b(?:clause|section)\s+('+ID+r')|[\[(]('+NUMBERED+r')[\])]', re.I)


def cited_ids(answer):
    return [a or b for a, b in CITATION.findall(answer)]


def citation_ok(answer, clauses):
    ids = [str(c['id']) for c in clauses]
    return all(ref in ids or (':' not in ref and sum(i.rsplit(':', 1)[-1] == ref for i in ids) == 1)
               for ref in cited_ids(answer))
