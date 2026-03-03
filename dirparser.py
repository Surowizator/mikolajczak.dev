#!/usr/bin/python3

import json
import argparse
from pathlib import Path
import re

def get_element(link, name, dir, abs=False, desc=None):
    lines = [
            '<a href="{{ \''+link+'\' | relative_url }}">' if abs else f'<a href="{link}">',
            '<li>',
            '<div class="file-name">',
            f'<i class="fa-regular fa-{ 'folder' if dir else 'file'}"></i>',
            name,
            '</div>',
            f'<div class="file-desc">{desc if desc is not None else ''}</div>'
            '</li>',
            '</a>',
    ]

    return '\n'.join(lines)

def get_content(name, files, desc=None):
    lines = [
            '---',
            '---',
            f'<h2>{name}</h2>',
            f'<p>{desc}</p>' if desc is not None else '',
            '<ul class="file-list">',
    ]

    lines.append(get_element('..', '../', True))
    for file in files:
        lines.append(get_element(file['src'], file['name'], file['dir'], file['abs'], file['desc']))

    lines.append('</ul>')

    return '\n'.join(lines)

def transform_name(name):
    lowercase = ["i", "and", "z", "do"]
    return ' '.join([re.sub(r'(?<=\D)(\d+)$', r' \1', y if y in lowercase else y.capitalize()) for y in name.replace('_', '-').split('-')])

def handle_directory(dir, dest, name, config, desc=None):
    Path.mkdir(dest, exist_ok=True)

    files = []
    for x in sorted(dir.iterdir()):
        if not x.is_dir():
            continue
        conf = config.get(x.name, {})
        files.append({
                'name': conf.get("name", x.name),
                'dir': True,
                'src': x.name,
                'abs': False,
                'desc': conf.get("description", None)
        })

    for x in sorted(dir.iterdir()):
        if x.is_dir():
            continue
        conf = config.get(x.name, {})
        files.append({
            'name': conf.get("name", transform_name(x.stem)),
            'dir': False,
            'src': '/'+str(x),
            'abs': True,
            'desc': conf.get("description", None)
        })

    (dest / 'index.html').write_text(get_content(name,files,desc))

    for x in dir.iterdir():
        if x.is_dir():
            handle_directory(x, dest/x.name, name+'/'+x.name,config.get(x.name, {}).get("config", {}))


parser = argparse.ArgumentParser()
parser.add_argument('-c', '--config', default='dirparser.conf.json')
args = parser.parse_args()

config_path = Path(args.config)
config = None

try:
    if config_path.exists():
        config = json.load(config_path.open())
    else:
        config = json.loads('[]')
except:
    print("Unable to load configuration from file " + args.config)

if not isinstance(config, list):
    print('Configuration file does not start with a list, configuration file: ' + args.config)
    exit(1)

for num, obj in enumerate(config):
    if not isinstance(obj, dict):
        print(f'Configuration instance {num+1} is not an object')
        continue

    keys = obj.keys()
    if 'name' not in keys:
        print(f'No name provided for configuration instance {num+1}')
        continue
    if 'path' not in keys:
        print(f'No path provided for configuration instance {num+1}')
        continue

    name = obj['name']
    path = Path(obj['path'])
    conf  = obj.get('config', {})
    desc = obj.get('description', None)
    if not path.exists():
        continue

    handle_directory(path, Path(name), '/'+name, conf, desc)

