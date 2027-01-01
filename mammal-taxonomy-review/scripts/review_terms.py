"""Reader and workbook terminology. Historical research and decision codes stay read-only."""
import json
import re
from pathlib import Path

TERMS = Path(__file__).with_suffix('.json')
WORDS = json.loads(TERMS.read_text(encoding='utf-8-sig'))
PATTERN = re.compile('|'.join(map(re.escape, WORDS)))
DECISION = WORDS['Approved']
RECOMMENDATION = WORDS['Recommend approval']


def display(value):
    """Translate controlled phrases, never a case-insensitive rewrite of sources."""
    if isinstance(value, str):
        return PATTERN.sub(lambda match: WORDS[match.group()], value)
    if isinstance(value, list):
        return [display(item) for item in value]
    if isinstance(value, dict):
        return {key: display(item) for key, item in value.items()}
    return value


def reader(data):
    # Do not relabel published titles, museum strings, IDs or occurrence data.
    for key in ('groups', 'opinions', 'individual', 'other', 'priorityReview',
                'separateCheck', 'priorAssessments', 'independentReview'):
        data[key] = display(data[key])
    return data


def workbook(data):
    for key in ('review', 'choices', 'otherRecords'):
        data[key] = display(data[key])
    return data
