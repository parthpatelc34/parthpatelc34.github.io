#!/usr/bin/env python3
"""Assemble ww2/index.html from src/: template + style.css + JS modules inline (like the Civil War page)."""
import pathlib,hashlib
R=pathlib.Path(__file__).resolve().parent.parent;S=R/'src'
tpl=(S/'index.tpl.html').read_text()
css=(S/'style.css').read_text()
js='\n'.join((S/f).read_text() for f in ['core.js','charts.js','map.js','views.js','pages.js','units.js','equip.js','politics.js','moves.js','tactical.js','fleet.js','convoys.js','raids.js','stories.js','main.js'])
out=tpl.replace('/*CSS*/',css).replace('/*JS*/',js)
(R/'index.html').write_text(out);print('index.html',len(out))
