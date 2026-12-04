"""Summarize public Tor Metrics observations without imputing gaps."""
from calendar import monthrange
from collections import defaultdict
import csv
from datetime import date, timedelta
import math
from statistics import median

SIZES = {'51200': 'small', '1048576': 'medium', '5242880': 'large'}


def performance(payload, first, end, rates=False):
    reader = csv.DictReader(line for line in payload.splitlines() if line and not line.startswith('#'))
    required = {'source','server','date'} | ({'timeouts','failures'} if rates else {'filesize','md'})
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('Missing performance fields')
    matched = defaultdict(lambda: defaultdict(dict))
    for row in reader:
        day = date.fromisoformat(row['date'])
        if not first <= day <= end or row['server'] not in ('public','onion') or not row['source']:
            continue
        fields = [('timeouts','timeouts'),('failures','failures')] if rates else [('md',SIZES.get(row['filesize']))]
        for field,key in fields:
            if not key or row[field] in ('','NA','NaN'):
                continue
            n = float(row[field])
            if not math.isfinite(n) or n<0 or (rates and n>1):
                raise ValueError('Invalid performance value')
            pair = matched[key, (day-first).days][row['source']]
            if row['server'] in pair:
                raise ValueError('Duplicate performance source')
            pair[row['server']] = n*100 if rates else n
    result = {}
    for (key,index),sources in matched.items():
        pairs = [pair for pair in sources.values() if len(pair)==2]
        if not pairs:
            continue
        for side in ('public','onion','count'):
            series = result.setdefault(key+'_'+side,[None]*((end-first).days+1))
            series[index] = len(pairs) if side=='count' else round(median(p[side] for p in pairs),6)
    return result


def monthly(all_series,first,end):
    result={}
    month=first
    while True:
        length=monthrange(month.year,month.month)[1]
        following=month+timedelta(days=length)
        if following>end:
            break
        offset=(month-first).days
        groups={}
        for metric in ('relay','bridge'):
            entries={}
            for code,series in all_series.items():
                if code=='world' or metric not in series:
                    continue
                values=[n for n in series[metric][offset:offset+length] if n is not None]
                if len(values)>=math.ceil(.8*length):
                    entries[code]=[median(values),len(values)]
            if entries:
                groups[metric]=entries
        if groups:
            result[month.isoformat()[:7]]=groups
        month=following
    return result
