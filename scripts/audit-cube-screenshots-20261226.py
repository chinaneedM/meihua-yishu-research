#!/usr/bin/env python3
"""Finite research check of a supplied cube illustration; no production changes."""
import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BITS = {'乾':'111','兑':'110','离':'101','震':'100',
        '巽':'011','坎':'010','艮':'001','坤':'000'}
POSITIONS = ['FLU','FRU','FLD','FRD','BLU','BRU','BLD','BRD']
EDGES = [('FLU','FRU'),('FRU','FRD'),('FRD','FLD'),('FLD','FLU'),
         ('BLU','BRU'),('BRU','BRD'),('BRD','BLD'),('BLD','BLU'),
         ('FLU','BLU'),('FRU','BRU'),('FLD','BLD'),('FRD','BRD')]
DIAGONALS = [('FLU','BRD'),('FRU','BLD'),('FLD','BRU'),('FRD','BLU')]
SUPPLIED = dict(zip(POSITIONS,['乾','兑','坤','艮','巽','离','坎','震']))
CORRECTED = dict(zip(POSITIONS,['乾','兑','离','震','巽','坎','艮','坤']))

def distance(a,b):
    assert len(a)==len(b)
    return sum(x!=y for x,y in zip(a,b))

def rows(layout,edges):
    return [{'positions':[a,b],'trigrams':[layout[a],layout[b]],
             'bits':[BITS[layout[a]],BITS[layout[b]]],
             'changed_lines':distance(BITS[layout[a]],BITS[layout[b]])}
            for a,b in edges]

def calculate():
    supplied=rows(SUPPLIED,EDGES)
    corrected=rows(CORRECTED,EDGES)
    vertices=list(product((0,1),repeat=6))
    graph_edges=[(a,b) for a,b in combinations(vertices,2) if distance(a,b)==1]
    degree=Counter(v for edge in graph_edges for v in edge)
    layers=Counter(distance((1,)*6,v) for v in vertices)
    complement=lambda v:tuple(1-x for x in v)
    reverse=lambda v:v[::-1]
    mutual=lambda v:(v[1],v[2],v[3],v[2],v[3],v[4])
    fibers=Counter(mutual(v) for v in vertices)
    assert len(vertices)==64 and len(graph_edges)==192
    assert set(degree.values())=={6}
    assert [layers[k] for k in range(7)]==[1,6,15,20,15,6,1]
    assert Counter(r['changed_lines'] for r in supplied)==Counter({1:6,2:4,3:2})
    assert all(r['changed_lines']==1 for r in corrected)
    assert all(r['changed_lines']==3 for r in rows(CORRECTED,DIAGONALS))
    assert all(distance(complement(a),complement(b))==distance(a,b)
               and distance(reverse(a),reverse(b))==distance(a,b)
               for a,b in combinations(vertices,2))
    assert len(fibers)==16 and set(fibers.values())=={4}
    assert all(distance(a,b)==distance(a[:3],b[:3])+distance(a[3:],b[3:])
               for a,b in combinations(vertices,2))
    return {
        'schema':'MH-CUBE-SCREENSHOT-CHECK-20261226-V1',
        'scope':'research_side_note_not_a_new_main_batch_or_predictive_trial',
        'convention':'初爻到上爻从左至右；阳1、阴0；F/B=前/后，L/R=左/右，U/D=上/下',
        'trigram_bits':BITS,
        'supplied_trigram_diagram':{
            'positions':SUPPLIED,'edges':supplied,
            'edge_distance_counts':dict(sorted(Counter(r['changed_lines'] for r in supplied).items())),
            'body_diagonals':rows(SUPPLIED,DIAGONALS),
        },
        'corrected_trigram_diagram':{
            'positions':CORRECTED,'edges':corrected,
            'body_diagonals':rows(CORRECTED,DIAGONALS),
        },
        'other_screenshot_observations':{
            'nested_cubes':{'visible_marked_vertices':16,'claim':'six_dimensional_64_vertices',
                'limitation':'截图未交代64点及单变连线；嵌套两立方体近似常见Q4示意外形，但连接未完整显出，不排除特殊投影的重合或省略。'},
            'qian_kun_red_segment':'普通立方体画面上的左前竖棱，并非所画立方体的体对角线；抽象Q6乾坤对顶关系另行成立。',
            'full_video_reviewed':False,
        },
        'q6_finite_recheck':{
            'vertices':64,'undirected_edges':192,'degree_at_every_vertex':6,
            'distance_layers_from_qian':[layers[k] for k in range(7)],
            'complement_pairs':sum(v<complement(v) for v in vertices),
            'product_identity':'Q6 = Q3 Cartesian-product Q3',
            'complement_and_reversal_preserve_all_pair_distances':True,
            'mutual_formula':'M(x1,x2,x3,x4,x5,x6)=(x2,x3,x4,x3,x4,x5)',
            'mutual_image_size':len(fibers),'mutual_preimages_per_image':4,
            'prior_results_rechecked_not_new_discovery':['B678','B693','FORMAL-STRUCTURE-AUDIT-R1'],
        },
        'binary_order_counterexample':{
            'trigram_sequence':['乾','兑','离','震','巽','坎','艮','坤'],
            'codes':[BITS[x] for x in ['乾','兑','离','震','巽','坎','艮','坤']],
            'trigram_example':{'codes':['100','011'],'distance':distance('100','011')},
            'six_bit_example':{'codes':['011111','100000'],'distance':distance('011111','100000')},
            'conclusion':'二进制数值排序不等于单爻邻接路径，也不自动是Gray环。',
        },
        'result':'PASS_FINITE_CHECKS_WITH_SUPPLIED_DIAGRAM_ERRORS_REPORTED',
    }

def plot(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    from matplotlib.lines import Line2D
    font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    plt.rcParams.update({'svg.fonttype':'path','axes.unicode_minus':False})
    fig,(ax,bar)=plt.subplots(1,2,figsize=(13.6,6.3),gridspec_kw={'width_ratios':[1.15,1]})
    fig.patch.set_facecolor('#f7f9fc')
    colors=['#16867a','#c47a20','#3f73b5']
    xy={'FLU':(0,1),'FRU':(1.4,1),'FLD':(0,0),'FRD':(1.4,0),
        'BLU':(.42,1.42),'BRU':(1.82,1.42),'BLD':(.42,.42),'BRD':(1.82,.42)}
    for a,b in EDGES:
        changed=next(i for i,(u,v) in enumerate(zip(BITS[CORRECTED[a]],BITS[CORRECTED[b]])) if u!=v)
        ax.plot([xy[a][0],xy[b][0]],[xy[a][1],xy[b][1]],color=colors[changed],lw=2.6,zorder=1)
    ax.plot([xy['FLU'][0],xy['BRD'][0]],[xy['FLU'][1],xy['BRD'][1]],color='#b84353',ls=(0,(4,3)),lw=2,zorder=2)
    offsets={'FLU':(-.13,.06),'FRU':(.27,-.03),'FLD':(-.13,-.06),'FRD':(.20,-.10),
             'BLU':(-.17,.18),'BRU':(.10,.21),'BLD':(-.14,-.10),'BRD':(.22,-.03)}
    for p,name in CORRECTED.items():
        x,y=xy[p];dx,dy=offsets[p]
        ax.scatter([x],[y],s=70,facecolor='white',edgecolor='#26384a',linewidth=1.4,zorder=3)
        ax.text(x+dx,y+dy,name+'\n'+BITS[name],fontproperties=font,fontsize=15,ha='center',va='center',color='#24364a',zorder=4,
                bbox={'facecolor':'#f7f9fc','edgecolor':'none','pad':1.5})
    ax.set_title('八卦的正确立方体标位',fontproperties=font,fontsize=19,pad=19,color='#24364a')
    ax.text(.91,-.29,'红色虚线：乾—坤体对角线（相差三爻）',fontproperties=font,fontsize=11,ha='center',color='#9d3343')
    handles=[Line2D([0],[0],color=c,lw=2.6,label=n) for c,n in zip(colors,['变初爻','变二爻','变上爻'])]
    ax.legend(handles=handles,prop=font,loc='lower center',bbox_to_anchor=(.5,-.13),ncol=3,frameon=False)
    ax.set_aspect('equal');ax.set_xlim(-.3,2.15);ax.set_ylim(-.2,1.68);ax.axis('off')
    values=data['q6_finite_recheck']['distance_layers_from_qian']
    bar.set_facecolor('#f7f9fc')
    bars=bar.bar(range(7),values,color=['#3f73b5']+['#16867a']*5+['#b84353'],width=.65)
    for rect,value in zip(bars,values):
        bar.text(rect.get_x()+rect.get_width()/2,value+.35,str(value),ha='center',va='bottom',fontsize=13,color='#24364a')
    bar.set_title('六十四卦：距乾卦几次单爻变',fontproperties=font,fontsize=19,pad=19,color='#24364a')
    bar.set_xticks(range(7));bar.set_ylim(0,23);bar.set_yticks([0,5,10,15,20])
    bar.set_xlabel('最少需要改变的爻数',fontproperties=font,fontsize=12,labelpad=10)
    bar.set_ylabel('卦数',fontproperties=font,fontsize=12)
    bar.grid(axis='y',alpha=.15);bar.set_axisbelow(True)
    for spine in ['top','right']:bar.spines[spine].set_visible(False)
    bar.text(0,-3.1,'乾',fontproperties=font,ha='center',color='#3f73b5',fontsize=12)
    bar.text(6,-3.1,'坤',fontproperties=font,ha='center',color='#b84353',fontsize=12)
    fig.suptitle('一条边，只变一个爻位',fontproperties=font,fontsize=24,x=.50,y=.98,color='#203349')
    fig.text(.5,.91,'阳 = 1，阴 = 0；编码从初爻读到上爻。左图是三爻结构，右图统计六爻结构。',fontproperties=font,fontsize=12,ha='center',color='#52657b')
    fig.subplots_adjust(top=.76,bottom=.18,left=.045,right=.97,wspace=.25)
    fig.text(.5,.035,'六维图 Q6：64 个顶点 · 192 条单变边 · 每卦 6 个邻卦。以上是卦画结构，不是吉凶或效验结论。',fontproperties=font,fontsize=11,ha='center',color='#52657b')
    out=ROOT/'docs/figures';out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'Q0082-CUBE-EXPLAINER-20261226.png',dpi=160,facecolor=fig.get_facecolor())
    fig.savefig(out/'Q0082-CUBE-EXPLAINER-20261226.svg',facecolor=fig.get_facecolor(),metadata={'Date':None})
    plt.close(fig)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');parser.add_argument('--plot',action='store_true');args=parser.parse_args()
    data=calculate()
    if args.write:
        p=ROOT/'docs/research/Q0082-CUBE-SCREENSHOT-CHECK-20261226.json';p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    if args.plot:plot(data)
    print(json.dumps({'result':data['result'],'supplied_edge_distance_counts':data['supplied_trigram_diagram']['edge_distance_counts'],
        'corrected_edges_all_single_change':True,'q6_vertices':64,'q6_edges':192,'q6_degree':6,
        'distance_layers':data['q6_finite_recheck']['distance_layers_from_qian'],'mutual_image_size':16,
        'main_batch_advanced':False},ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':main()
