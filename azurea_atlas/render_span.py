"""Use the same local renderer with a larger bounding box for the island and the new span."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
src=Path('showcase/preview_azurea.py').read_text('utf8')
src=src[:src.index('render([-43,')]
src=src.replace("out/azurea_scan/","out/azurea_span_scan/").replace("specs/azurea.json","specs/azurea_span.json")
src=src.replace('range(-47,48)','range(-32,29)',1).replace('range(-47,48)','range(-125,37)').replace('range(-2,4)','range(-1,(26 if x< -105 else 34 if x>=-26 else 2))')
src=src.replace('center=[3,7,-5]','center=[-45,7,-5]').replace('1/58','1/105').replace('1/90','1/160').replace('50/90','50/160').replace("out/azurea/","out/azurea_span/")
src=src.replace('color=vec4(sky(dir),1)','color=vec4(mix(vec3(.93,.96,.94),sky(dir),smoothstep(.025,.125,dir.y)),1)')
src+="""
render([-79,35,98],[-52,6,-6],48,'coast')
render([-113,23,35],[-65,8,-7],38,'crossing')
render([-44,35,55],[3,6,-5],39,'isle')
render([45,23,43],[18,11,-10],42,'tower')
render([-26,20,38],[-5,3,9],47,'garden')
"""
exec(compile(src,'span_view','exec'))
