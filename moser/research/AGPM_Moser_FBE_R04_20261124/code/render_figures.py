"""Optional plotting utility (matplotlib only). Proof does not depend on figures."""
import json,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
cert=json.loads((root/'certificates/CERTIFICATE_FBE_R04.json').read_text('utf-8'))
new=json.loads((root/'certificates/PLACEMENT_FBE_R04.json').read_text('utf-8'))
parpath=root/'parent/AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip'
with zipfile.ZipFile(parpath) as z:
  old=json.loads(z.read('AGPM_Moser_FBE_R03_SelfContained_Reply_20261124/FBE_R03_SELFCONTAINED_BUNDLE.json'))
xy=lambda p:[[float(F(x)),float(F(y))] for x,y in p]
fig,ax=plt.subplots(figsize=(10.5,6.5),dpi=180)
old_h=xy(old['hull_vertices_exact']);new_h=xy(new['new_hull_vertices']);
ax.add_patch(Polygon(new_h,closed=True,facecolor='skyblue',alpha=.18,edgecolor='none'))
ax.plot(*zip(*(old_h+[old_h[0]])),linestyle='--',linewidth=1.5,color='#666666',label='FBE-R03 exact 19-worm hull')
ax.plot(*zip(*(new_h+[new_h[0]])),linestyle='-',linewidth=2.6,color='#123b63',label='FBE-R04 exact 21-worm hull')
colors=['#e56b25','#6b42b8'];
for i,r in enumerate(new['new_worm_placements']):
  v=xy(r['placed_vertices_exact']);ax.plot(*zip(*v),linewidth=3.0,marker='o',markersize=4.2,color=colors[i],label='New 4-seg worm' if i==0 else 'Mirror 4-seg worm')
ax.set_aspect('equal',adjustable='box');ax.set_xlabel('x (length units)');ax.set_ylabel('y (length units)')
ax.grid(alpha=.15);ax.set_title('FBE-R04 | Certified finite-family extension (19 + 2 curves)',loc='left',fontsize=12,weight='bold');ax.legend(loc='upper right',fontsize=8)
ax.set_xlim(-.58,.60);ax.set_ylim(-.22,.42)
fig.text(.12,.03,'Area: FBE-R03 0.2566458691  ->  FBE-R04 0.2575582564    |    NOT a global universal covering certificate',fontsize=8)
fig.tight_layout(rect=[0,0.06,1,1]);fig.savefig(root/'figures/fbe_r04_parent_to_extended_hull.png',dpi=180);plt.close(fig)

fig,ax=plt.subplots(figsize=(10.2,5.2),dpi=180)
ch=[(1,1),(1,-1),(-1,1),(-1,-1)]
for i,(mu,sigma) in enumerate(ch):
  leafs=[lf for lf in cert['leaves'] if lf['mirror']==mu and lf['chart']==sigma]
  for lf in leafs:
    a=float(F(lf['orientation_interval'][0]));b=float(F(lf['orientation_interval'][1]));
    ax.plot([a,b],[i,i],linewidth=7,solid_capstyle='butt',color=plt.get_cmap('tab10')((i+len(lf['binary_path']))%10))
    ax.plot([a,a],[i-.11,i+.11],color='black',linewidth=.65)
  ax.plot([1,1],[i-.11,i+.11],color='black',linewidth=.65)
ax.set_yticks(range(4),['mirror +1, sigma +1','mirror +1, sigma -1','mirror -1, sigma +1','mirror -1, sigma -1']);ax.set_xlabel('Cayley parameter t in [-1, 1]')
ax.set_title('39 exact dyadic Farkas leaves | complete O(2) coverage',loc='left',fontsize=12,weight='bold')
ax.set_xlim(-1.05,1.05);ax.set_ylim(3.45,-.45);ax.grid(axis='x',alpha=.25);fig.tight_layout()
fig.savefig(root/'figures/fbe_r04_dyadic_proof_partition.png',dpi=180);plt.close(fig)
print('figure generation PASS')
