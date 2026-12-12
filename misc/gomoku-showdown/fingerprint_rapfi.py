import subprocess, sys
moves=[(1,7,7),(2,7,6),(1,6,5),(2,6,7),(1,5,8),(2,5,6),(1,7,8),(2,8,6),(1,9,6),(2,6,9),(1,8,8),(2,6,6),(1,4,6),(2,6,8),(1,6,10),(2,7,5),(1,7,9),(2,9,7),(1,6,4),(2,8,4),(1,9,3),(2,5,11),(1,7,3),(2,5,5),(1,8,3),(2,6,3),(1,9,4),(2,5,4),(1,9,2),(2,9,5),(1,9,1),(2,9,0),(1,5,3),(2,4,8),(1,5,7),(2,10,8),(1,11,9),(2,10,5),(1,8,2),(2,10,0),(1,8,1),(2,11,5),(1,8,5),(2,12,5),(1,13,5),(2,11,1),(1,10,2),(2,7,2),(1,11,3),(2,12,4),(1,10,3)]
def ask(prefix, side, info):
    inp="START 15\nINFO thread_num 1\n"+info+"INFO timeout_match 100000000\nINFO rule 0\nBOARD\n"
    for c,x,y in prefix: inp+="%d,%d,%d\n"%(x,y,1 if c==side else 2)
    inp+="DONE\n"
    p=subprocess.run(["./pbrain-rapfi-macos-apple-silicon"],input=inp,capture_output=True,text=True,cwd="/tmp/gk/rapfi",timeout=120)
    l=[s for s in p.stdout.splitlines() if "," in s and s.replace(",","").isdigit()]
    return tuple(map(int,l[-1].split(","))) if l else None
targets=[i for i,(c,x,y) in enumerate(moves) if c==1 and i>0 and i<=40]
for name,info in [("depth6","INFO max_depth 6\nINFO timeout_turn 60000\n"),("depth10","INFO max_depth 10\nINFO timeout_turn 60000\n"),("depth14","INFO max_depth 14\nINFO timeout_turn 60000\n"),("t1s","INFO timeout_turn 1000\n")]:
    same=0;tot=0;miss=[]
    for i in targets:
        r=ask(moves[:i],1,info); tot+=1
        if r==(moves[i][1],moves[i][2]): same+=1
        else: miss.append((i,r,(moves[i][1],moves[i][2])))
    print(name,"일치",same,"/",tot,"불일치:",miss[:6],flush=True)
