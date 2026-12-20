#!/usr/bin/env python3
"""Assemble ww2/index.html from src/: template + style.css + JS modules inline (like the Civil War page)."""
import pathlib,hashlib
R=pathlib.Path(__file__).resolve().parent.parent;S=R/'src'
tpl=(S/'index.tpl.html').read_text()
css='\n'.join((S/f).read_text() for f in ['style.css','compare.css','society.css','occupation.css'] if (S/f).exists())
js='\n'.join((S/f).read_text() for f in ['core.js','charts.js','map.js','views.js','pages.js','units.js','equip.js','politics.js','moves.js','tactical.js','fleet.js','convoys.js','raids.js','stories.js','fronts.js','economy.js','awards.js','subs.js','casualties.js','society.js','occupation.js','compare.js','main.js'] if (S/f).exists())
out=tpl.replace('/*CSS*/',css).replace('/*JS*/',js)
(R/'index.html').write_text(out);print('index.html',len(out))
