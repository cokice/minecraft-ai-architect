"""Write portable room annotations and merge adjacent equal states."""
from pathlib import Path
import json
def write_spec():
    from showcase.build_kaede import blocks, rooms
    remaining=blocks.copy()
    runs=[]
    for x,y,z in sorted(blocks,key=lambda xyz:(xyz[1],xyz[2],xyz[0])):
        if (x,y,z) not in remaining: continue
        value=remaining[x,y,z]
        X,Y,Z=x,y,z
        while remaining.get((X+1,y,z))==value: X+=1
        while all(remaining.get((i,y,Z+1))==value for i in range(x,X+1)): Z+=1
        while all(remaining.get((i,Y+1,j))==value for i in range(x,X+1) for j in range(z,Z+1)): Y+=1
        for i in range(x,X+1):
            for j in range(z,Z+1):
                for h in range(y,Y+1):
                    remaining.pop((i,h,j))
        run=dict(pos=[x,y,z],state=value[0])
        if (x,y,z)!=(X,Y,Z):run["to"]=[X,Y,Z]
        if value[1]!="block":run["tag"]=value[1]
        runs.append(run)
    header={"name":"kaede","description":"枫隐御殿 · 四层和风生存宅，三重飞檐与贯顶信标","mc_version":"26.2","ground_y":0,"rooms":rooms}
    data=json.dumps(header,indent=2,ensure_ascii=False)[:-2]+',\n  "blocks": [\n    '
    data+=',\n    '.join(json.dumps(entry,ensure_ascii=False) for entry in runs)+'\n  ]\n}\n'
    (Path(__file__).resolve().parents[1]/"specs/kaede.json").write_text(data,encoding="utf-8")
if __name__=="__main__":
    write_spec()
