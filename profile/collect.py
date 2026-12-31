"""Collect only public GitHub data, using the repository-scoped Actions token."""
from collections import Counter
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

USER = 'RayaSatriatama'

def github(path, query=None):
    headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
               'Content-Type': 'application/json', 'User-Agent': 'Raya-Profile'}
    payload = json.dumps({'query':query}).encode() if query else None
    with urlopen(Request('https://api.github.com/'+path, headers=headers, data=payload), timeout=40) as response:
        return json.load(response)

def collect():
    date = datetime.now(timezone.utc).date()
    repos = {}
    languages = Counter()
    page = 1
    while True:
        batch = github(f'users/{USER}/repos?type=owner&sort=full_name&per_page=100&page={page}')
        for repo in batch:
            name = repo['name']
            if repo['private'] or repo['fork'] or repo['owner']['login'] != USER or name in repos:
                continue
            repos[name] = {'stars': repo['stargazers_count'], 'language': repo['language']}
            if name.casefold() != USER.casefold():
                languages.update(github(f'repos/{USER}/{quote(name)}/languages'))
        if len(batch) < 100:
            break
        page += 1
    query = '''{user(login:"RayaSatriatama"){contributionsCollection{
      contributionCalendar{weeks{contributionDays{date contributionCount}}}
    }}}'''
    response = github('graphql',query)
    if response.get('errors'):
        raise RuntimeError('Incomplete contribution calendar')
    weeks = response['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    calendar = {d['date']:d['contributionCount'] for week in weeks for d in week['contributionDays']}
    # A missing date must fail the run, never invent a zero.
    daily = [calendar[(date-timedelta(days=i)).isoformat()] for i in reversed(range(365))]
    if USER not in repos or not sum(languages.values()) or min(daily)<0:
        raise ValueError('Incomplete public data, keeping previous render')
    return dict(date=date.isoformat(),repos=repos,bytes=dict(languages),daily=daily)

if __name__ == '__main__':
    data=collect()
    print('Public non-forks:',len(data['repos']),'stars:',sum(r['stars'] for r in data['repos'].values()))
    print('Language bytes:',Counter(data['bytes']).most_common(5),'total:',sum(data['bytes'].values()))
    print('365-day contributions:',sum(data['daily']))
    Path('public-data.json').write_text(json.dumps(data,sort_keys=True))
