#!/usr/bin/env python3
"""Recompute the ADFGVX supplement with the Python standard library."""
from pathlib import Path
from itertools import permutations, product
from collections import Counter
import argparse
import csv
import hashlib
import io
import json
import re
import string

ROOT=Path(__file__).resolve().parent
CO='ADFGVX'
ALPH=string.ascii_uppercase+string.digits
PAIRS=[a+b for a in CO for b in CO]
LATE='Nov22-24'


def require(ok,reason):
    if not ok: raise ValueError(str(reason))


def load(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))


def fmt(obj):
    return json.dumps(obj,indent=2,ensure_ascii=False)+'\n'


def tab(rows):
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows(rows)
    return buf.getvalue()


def norm(s):
    return ''.join(c if c in CO else '?' for c in s)


def mapping(f):
    # Indices in gap and exclude instructions always refer to the source.
    # Move destinations refer to the remaining model after removing the block.
    src=list(f['source'])
    idx=list(range(len(src)))
    for act,a,b,*v in f['operations']:
        if act=='glyph':
            require((f['id'],a,src[a],b) in [('p215_B1',42,'X','A'),('p213_A1',62,'D','V')],'unexpected glyph alternative')
            src[a]=b
        elif act=='exclude':
            require(set(range(a,b)).issubset(idx),'double exclusion')
            idx=[i for i in idx if i is None or not a<=i<b]
        elif act=='gap':
            j=idx.index(a)
            idx[j:j]=[None]*b
        elif act=='move':
            block=list(range(a,b))
            require(all(src[i] not in CO and i in idx for i in block),'bad mask move')
            idx=[i for i in idx if i not in block]
            idx[v[0]:v[0]]=block
        else: raise ValueError(act)
    known=[a for a in idx if a is not None]
    require(len(set(known))==len(known),'duplicate source index')
    return ''.join('?' if a is None else norm(src[a]) for a in idx),idx


def inverse(n,rank):
    # Read each physical column separately, including the ragged last row.
    w=len(rank)
    require(sorted(rank)==list(range(1,w+1)),rank)
    at=[None]*n
    j=0
    for r in range(1,w+1):
        for i in range(rank.index(r),n,w):
            at[i]=j
            j+=1
    require(j==n and None not in at,'permutation')
    return at


def transpose(coords,rank):
    return ''.join(coords[i] for i in sorted(range(len(coords)),key=lambda i:rank[i%len(rank)]))


def split(t,rank):
    at=inverse(len(t),rank)
    return [t[at[i]]+t[at[i+1]] for i in range(0,len(t)-1,2)],at


def read(pairs,square):
    return ''.join('?' if '?' in p else square[PAIRS.index(p)] for p in pairs)


def encode(word,square,rank):
    lut=dict(zip(square,PAIRS))
    lut['?']='??'
    return transpose(''.join(lut[x] for x in word),rank)


def domain(pair,sq):
    return ''.join(c for p,c in zip(PAIRS,sq) if all(i=='?' or i==j for i,j in zip(pair,p)))


def cost(t,z,sq,rank):
    expected=encode(z,sq,rank)
    return sum(a!=b and a!='?' and b!='?' for a,b in zip(t,expected)),sum(a=='?' and b!='?' for a,b in zip(t,expected))


def geometry164(f,z,sq,r):
    s=norm(f['source'])
    require(s[-1]=='?' and len(s)==177,'A5 source')
    target=encode(z,sq,r)
    check=[(i,c) for i,c in enumerate(target) if c!='?']
    hist=Counter()
    best=[]
    for i,x in enumerate(s[:-1]):
        if x=='?': continue
        retained=s[:i]+s[i+1:-1]
        for j in range(len(retained)+1):
            t=retained[:j]+'?'+retained[j:]
            n=sum(t[k]!='?' and t[k]!=c for k,c in check)
            hist[n]+=1
            if not best or n<best[0][0]: best=[]
            if not best or n==best[0][0]:
                best.append((n,sum(t[k]=='?' for k,c in check),i,j))
    return {'tested':sum(hist.values()),'substitution_histogram':dict(sorted(hist.items())),
            'minima_columns':['substitutions','fills','excluded_source','gap_in_retained_body'],
            'least_substitutions':sorted(best)}


def key_audit(frames,pairs,ks):
    # Free cells are named by coordinate, independent of all proposed plaintexts.
    sq=ks[LATE]['baseline']
    fixed=dict(zip(('FA','DX','AV','GD','DD'),'126JY'))
    base={p:v for p,v in zip(PAIRS,sq) if v not in '0123456789JQY'}
    base.update(fixed)
    free=[p for p in PAIRS if p not in base]
    vals=sorted(set(ALPH)-set(base.values()))
    require(len(free)==8 and ''.join(vals)=='0345789Q','starting domains')
    def field(id,i,n):
        p=pairs[id][i:i+n]
        require(all('?' not in q for q in p),[id,i,p])
        return p
    # Align only the three numbered fields with the transmitted readings.
    a=field('p216_A3',95,5)
    b=field('p216_A3',101,5)
    c=field('p216_A4',91,5)
    def constraints(p,word):
        return list(zip(p,word))
    bundle=constraints(a,'11354')+constraints(b,'11524')+constraints(c,'11410')
    end=field('p215',125,4)
    sites=[('p215_B1',98),('p215_B2',55),('p215_B2',132)]
    require([pairs[x][i] for x,i in sites]==['G?','G?','GV'],'quarters fields')
    require(field('p215_B3',2,1)==['AA'] and field('p217_B1',45,1)==['DG'],'roster')
    require(field('p215_B1',18,1)==['DG'] and pairs['p215_B1'][17]=='X?','GK39')
    require(field('p213_A7',129,5)==['FA','FA','AX','FA','XD'],'11 X 18 suffix')
    require(field('p216_A2',2,2)==['FA','AA'],'17 or 18')
    require([field('p214_C',i,1)[0] for i in [12,19,29,36]]==['XG','AG','AG','FD'],'dates')
    seqs={
        'main':['references','quarters','two_divisions','command39'],
        'roster_before_Q':['references','two_divisions','quarters','date17or18'],
        'without_Q_crib':['references','two_divisions','year18','date17or18'],
        'without_archive_numbers':['quarters','two_divisions','consecutive_dates','round_tonnage','command39'],
        'archive_and_year_only':['references','year18'],
        'without_unit_numbers':['references','quarters','year18','date17or18']}
    groups={}
    for name,path in seqs.items():
        for j in range(len(path)+1):
            groups[tuple(path[:j])]={'n':0,'endings':set(),'squares':[]}
    single=Counter()
    for values in permutations(vals):
        k={**base,**dict(zip(free,values))}
        date=''.join(k[p] for p in ['XG','AG','FD'])
        ok={'references':all(k[p]==v for p,v in bundle),
            'quarters':k['GV']=='Q','two_divisions':{k['AA'],k['DG']}=={'7','9'},
            'command39':k['DG']=='9' and next(p for p in PAIRS if k[p]=='3')[0]=='X',
            'year18':k['XD']=='8','date17or18':k['AA'] in '78',
            'consecutive_dates':date in ('012','123','234','345','456','567','678','789'),
            'round_tonnage':k['XX']=='0'}
        z=''.join(k[q] for q in end)
        for name,y in ok.items():
            if y: single[name]+=1
        for cond,g in groups.items():
            if all(ok[t] for t in cond):
                g['n']+=1
                g['endings'].add(z)
                if g['n']<=6:g['squares'].append(''.join(k[p] for p in PAIRS))
    def stage(conditions):
        v=groups[tuple(conditions)]
        return {'conditions':conditions,'squares':v['n'],'distinct_endings':len(v['endings']),
                'ending_values':sorted(v['endings']),'complete_squares_if_at_most_six':v['squares'] if v['n']<=6 else []}
    paths={k:[stage(path[:i]) for i in range(len(path)+1)] for k,path in seqs.items()}
    for name in ('main','roster_before_Q','without_Q_crib','without_archive_numbers','without_unit_numbers'):
        require(paths[name][-1]['complete_squares_if_at_most_six']==[ks[LATE]['reading']],name)
    require([g['squares'] for g in paths['main']]==[40320,24,6,2,1],'counts')
    require([g['distinct_endings'] for g in paths['main']]==[56,4,3,1,1],'endings')
    # Separate derivation of the ending without importing the five older assignments.
    supplied={}
    for model,start,text in [('p216_A3',101,'11524'),('p217_A1',50,'16'),('p213_A7',132,'18')]:
        for pair,ch in zip(field(model,start,len(text)),text):
            require(supplied.setdefault(pair,ch)==ch and len(set(supplied.values()))==len(supplied),'anchor conflict')
    require(''.join(supplied[p] for p in end)=='5186','ending transfer')
    # Even the full square can be rebuilt after clearing every digit and J, Q, Y.
    bare={p:v for p,v in zip(PAIRS,sq) if v not in '0123456789JQY'}
    assumptions=[]
    import math
    for model,start,text in [('p216_A3',95,'11354'),('p216_A3',101,'11524'),
                             ('p216_A4',91,'11410'),('p217_A1',50,'16'),
                             ('p213_A7',132,'18'),('p216_A2',2,'17'),
                             ('p217_B1',43,'219'),('p216_B2',46,'J'),('p217_A3',57,'Y')]:
        links=field(model,start,len(text))
        for pair,ch in zip(links,text):
            require(bare.setdefault(pair,ch)==ch and len(set(bare.values()))==len(bare),[model,text])
        assumptions.append([model,start,text,links,math.factorial(36-len(bare))])
    require(set(PAIRS)-set(bare)=={'GV'} and set(ALPH)-set(bare.values())=={'Q'},'forced final cell')
    bare['GV']='Q'
    require(''.join(bare[p] for p in PAIRS)==ks[LATE]['reading'],'cold derivation')
    return {'minimal_ending_assignments':supplied,'clearing_all_13':assumptions,'permutation_order':free,'permuted_alphabet':vals,'reference_pairs':[a,b,c],
            'single_condition_counts':dict(single),'closing_pairs':end,'paths':paths}


def main():
    pa=argparse.ArgumentParser()
    pa.add_argument('--export', type=Path, metavar='DIR',
                    help='export every result, including the coordinate evidence, to a separate directory')
    pa.add_argument('--repo',type=Path,help='also hash the original files in a local checkout')
    args=pa.parse_args()
    I=load('inputs.json')
    if args.repo:
        for p,h in I['source_sha256'].items():
            require(hashlib.sha256((args.repo/p).read_bytes()).hexdigest()==h,p)
    ks=I['keys']
    F=I['frames']
    P=I['proposals']
    rawrows=[['model','key','source_slots','excluded_source','added_slots','model_slots','known_coordinates','complete_pairs','registered_raw','conditional_raw']]
    ledger=[['model','layer','plaintext_index','old_reading','new_reading','raw_pair','target_pair','observed_halves','source_first','source_second','model_first','model_second','first_action','second_action']]
    positions=[['model','plaintext_index','pair','registered','conditional','domain_under_conditional_square','source_first','source_second','model_first','model_second']]
    summary=[['model','layer','fixed','total','observed_changes','printed_fills','added_fills','unfilled_coordinates','comparison','new_positions','zero_half_new','one_half_new','two_half_new']]
    use=[['model','position','pair','baseline','candidate','source_first','source_second','unrepaired_context']]
    pairs={}
    rows={}
    cert={}
    o={}
    for rid,f in F.items():
        t,idx=mapping(f)
        k=ks[f['key']]
        r,s=k['ranks'],k.get('reading',k['baseline'])
        require(len(t)%2==0 and len(s)==36 and set(s)==set(ALPH),rid)
        ps,at=split(t,r)
        pairs[rid]=ps
        baseline=read(ps,k['baseline'])
        require(f['baseline_decode']==baseline,(rid,'baseline'))
        z=read(ps,s)
        miss=sorted(set(range(len(f['source'])))-set(idx))
        rawrows.append([rid,f['key'],len(f['source']),' '.join(map(str,miss)),idx.count(None),len(t),len(t)-t.count('?'),len(z)-z.count('?'),baseline,z])
        rows[rid]=z
        def loc(j):
            return idx[j] if idx[j] is not None else 'gap'
        for i,(p,c) in enumerate(zip(ps,z)):
            m,n=at[2*i:2*i+2]
            dom=domain(p,s)
            positions.append([rid,i,p,baseline[i],c,dom,loc(m),loc(n),m,n])
            if f['key']==LATE and rid==f['id'] and p in ('XX','FD','XG','XD','DG','AA','AG','GV'):
                use.append([rid,i,p,baseline[i],c,loc(m),loc(n),z[max(i-10,0):i+11]])
        cert[rid]={'excluded':miss,'model_to_source':idx,'ciphertext':t,'layers':{}}
        words={}
        for proposal in P.get(rid,[]):
            name=proposal['name']
            w=proposal['text']
            ref=proposal.get('compare_with','raw')
            prev=words[ref] if ref!='raw' else z
            words[name]=w
            require(len(w)==len(z),name)
            priced=encode(w,s,r)
            masks=Counter()
            new=Counter()
            changes=[]
            result=list(t)
            for i,(p,x,v) in enumerate(zip(ps,w,prev)):
                if x=='?':
                    require(z[i]=='?',(rid,name,i,'hides fixed pair'))
                    continue
                if v=='?':new[2-p.count('?')]+=1
                target=PAIRS[s.index(x)]
                js=at[2*i:2*i+2]
                acts=[]
                for a,b,j in zip(p,target,js):
                    require(priced[j]==b,(rid,name,i,'forward transposition'))
                    action='keep' if a==b else ('substitution' if a!='?' else ('gap' if idx[j] is None else 'mask'))
                    acts.append(action)
                    masks[action]+=1
                    if action!='keep':
                        changes.append([i,j,idx[j],a,b,action])
                        result[j]=b
                if v!=x or p!=target:
                    ledger.append([rid,name,i,v,x,p,target,2-p.count('?'),loc(js[0]),loc(js[1]),*js,*acts])
            repaired=''.join(result)
            require(read(split(repaired,r)[0],s)==w,(rid,name,'inverse'))
            # Use A only to test an arbitrary completion of unused coordinates.
            witness=repaired.replace('?','A')
            require(encode(read(split(witness,r)[0],s),s,r)==witness,(rid,name,'round trip'))
            vals=[len(w)-w.count('?'),len(w),masks['substitution'],masks['mask'],masks['gap'],repaired.count('?')]
            require(vals[3]+vals[4]+vals[5]==t.count('?'),(rid,name,'budget'))
            summary.append([rid,name,*vals,ref,sum(new.values()),new[0],new[1],new[2]])
            cert[rid]['layers'][name]={'counts':vals,'changes':changes,'repaired_ciphertext':repaired}
            o[(rid,name)]=w
    audit=key_audit(F,pairs,ks)
    extra=extra_tests(F,ks,rows,pairs,o,cert)
    extrascreen=open_tests(rows,ks)
    results={'models.csv':tab(rawrows),'positions.csv':tab(positions),'repairs.csv':tab(ledger),'counts.csv':tab(summary),
             'late_cells.csv':tab(use),'key_audit.json':fmt(audit),'checks.json':fmt(extra),'open_checks.json':fmt(extrascreen),
             'certificates.json':fmt({'change_columns':['plaintext','model','source_or_null','before','after','action'],
               'count_columns':summary[0][2:8],'records':cert})}
    lines=['ADFGVX   /   November 1918   /   Candidate transcriptions',
           'Each horizontal block covers at most 60 positions. Indices start at zero.',
           'A question mark leaves one character unresolved. X is a literal symbol.',
           'Costs in counts.csv are cumulative for the chosen layer. See README.md.']
    for rid,f in F.items():
        editions=[('registered_raw',f['baseline_decode']),('conditional_raw',rows[rid])]
        editions.extend((e['name'],e['text']) for e in P.get(rid,[]))
        lines+=['',rid+'   '+f['key']+'   '+str(len(rows[rid]))+' positions']
        for j in range(0,len(rows[rid]),60):
            lines+=['',' '*29+'  '+str(j)+' to '+str(min(j+60,len(rows[rid]))-1)]
            lines+=[name.ljust(29)+'  '+v[j:j+60] for name,v in editions]
    results['readings.txt']='\n'.join(lines)+'\n'
    # Publish three small tables for readers. Bind the remaining generated
    # tables by their digests so they are independently reproducible on demand.
    expected = load('digests.json')
    require(set(results) == set(expected), 'result inventory')
    for name, text in results.items():
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        require(digest == expected[name], name + ' digest mismatch')
    for name in ('counts.csv', 'late_cells.csv', 'readings.txt'):
        require((ROOT / name).read_bytes() == results[name].encode('utf-8'),
                name + ' differs from the published table')
    if args.export:
        require(args.export.resolve() != ROOT, 'use a separate export directory')
        args.export.mkdir(parents=True, exist_ok=True)
        for name, text in results.items():
            (args.export / name).write_bytes(text.encode('utf-8'))
    print('Verified',len(F),'frames,',len(summary)-1,'reading layers,',len(use)-1,'new cell occurrences in',len(set(x[0] for x in use[1:])),'bodies.')
    print('Main sequence:',[(p['squares'],p['distinct_endings']) for p in audit['paths']['main']])
    print('p164 A5:',extra['a5']['tested'],'maps. Best:',extra['a5']['least_substitutions'])
    print('Open checks:',len(extrascreen['targets']),'targets. No body promoted.')


def extra_tests(F,ks,rows,pairs,o,cert):
    out={}
    def key(rid):
        k=ks[F[rid]['key']]
        return k.get('reading',k['baseline']),k['ranks']
    def digits(rid,i,n):
        s,_=key(rid)
        opts=[''.join(c for c in domain(q,s) if c.isdigit()) for q in pairs[rid][i:i+n]]
        return sorted(''.join(t) for t in product(*opts))
    out['decimal_domains']={rid:digits(rid,i,n) for rid,i,n in [
        ('p124_B',9,5),('p124_B_alt',9,5),('p164_A5',68,5),('p216_B2',88,5),
        ('p215_B1',12,2),('p215_B3',0,3),('p217_B1',81,3),('p215_A',43,5)]}
    shared=sorted(set(out['decimal_domains']['p215_B3']) & set(out['decimal_domains']['p217_B1']))
    require(shared==['217'],'shared number if both refer to the same division')
    out['if_p215_B3_and_p217_B1_refer_to_the_same_division']=shared
    for name,values in [('p124_B',['11221','11227','11231','11237']),('p164_A5',['11311','11317','11318']),('p216_B2',['11403','11603','11703'])]:
        require(out['decimal_domains'][name]==values,out['decimal_domains'][name])
    require(out['decimal_domains']['p124_B']==out['decimal_domains']['p124_B_alt'],'tied boundaries')
    require(cert['p124_B']['layers']['address_and_decimal']['repaired_ciphertext']==cert['p124_B_alt']['layers']['address_and_decimal']['repaired_ciphertext'],'p124 same witness')
    def span(id,i,w):
        s,r=key(id)
        a=pairs[id][i:i+len(w)]
        b=[PAIRS[s.index(x)] for x in w]
        require(len(w)==len(a),id)
        return {'model':id,'start':i,'target':w,'pairs':a,
                'changes':sum(x!='?' and x!=y for x,y in zip(''.join(a),''.join(b))),
                'fills':''.join(a).count('?')}
    out['staff_variants']={w:[span(m,i,w) for m,i in [('p215_B1',98),('p215_B2',55),('p215_B2',132)]] for w in ['QU','ZU','IN']}
    out['other_local_tests']=[span(id,i,w) for id,i,w in [
        ('p164_A5',15,'XOESTL'),('p164_A5',15,'XOXHXL'),('p164_A5',15,'HOEHEL'),
        ('p164_A5',22,'MIRCO'),('p164_A5_2017',22,'MIRCO'),('p164_A4',41,'WESTLXMIRCO'),
        ('p215_B2',0,'219'),('p215_B2',0,'217'),('p215_B1',15,'GK39'),('p215_B1',15,'GK53'),
        ('p215_B1',35,'INUNDNOERDL'),('p215_B1',20,'SZENTESXALPENKX'),
        ('p215_B2',77,'GXKX53'),('p215_B2',77,'GXKX58'),('p217_A2',113,'217IXDX'),
        ('p215',13,'MELDGXSYNXSYN'),('p215',10,'NAX'),('p124_B',9,'11222')]]
    w=o[('p164_A5','direction_and_closing')]
    sq,r=key('p164_A5')
    out['a5']=geometry164(F['p164_A5'],w,sq,r)
    out['a5_prefix_only']=geometry164(F['p164_A5'],w[:62]+'?'*26,sq,r)
    require(out['a5']['least_substitutions']==[(2,33,2,17),(2,34,2,16),(2,34,2,18)],'A5 minima')
    require(out['a5_prefix_only']['least_substitutions'][0][0]==2 and all(a[2]==2 for a in out['a5_prefix_only']['least_substitutions']),'A5 prefix')
    # Verify the p216 frame choices with the uncertain digit/rare-letter
    # fields blanked. No reference numeral enters this geometry score.
    for rid in ('p216_A3','p216_A4'):
        sq,r=key(rid)
        src=norm(F[rid]['source'])
        bare=re.sub('[0-9JQY]','?',o[rid,'inherited_words'])
        scores=[cost(src[:i]+src[i+1:],bare,sq,r) for i in range(len(src))]
        best=[i for i,q in enumerate(scores) if q==min(scores)]
        require(best==([56] if rid=='p216_A3' else [34,35,36]),(rid,best))
        require(len(set(src[:i]+src[i+1:] for i in best))==1,rid)
        out[rid+'_blind_deletions']={'tested':len(scores),'minimum':min(scores),'best_source_exclusions':best,'stencil':bare}
    # The p213 A1 overprinted alternative is letter P.
    require(rows['p213_A1_alt'][77:82]=='1P000' and rows['p213_A1'][77:82]=='18000','Reval')
    # Screen the p215 B1 additions against all nearby placements of its one gap.
    for name in ['inherited','evening_candidate']:
        s,r=key('p215_B1')
        x=F['p215_B1']['source']
        q=o['p215_B1',name]
        z=[cost(norm(x[:i]+'?'*75+x[i:]),q,s,r) for i in range(len(x)+1)]
        out['b1_gap_'+name]={'minimum':min(z),'zero_substitution':[i for i,(a,b) in enumerate(z) if a==0],
                              'least_cost_boundaries':[i for i,v in enumerate(z) if v==min(z)]}
    # Recheck the 400 repeated-block maps and distinguish ties.
    x=norm(F['p217_B1']['source'])
    require(x[45:50]==x[50:55]=='FXXXF','duplicate group')
    for label in ['units_lexical','units_word']:
        s,r=key('p217_B1')
        q=o['p217_B1',label]
        z={}
        for i in (45,50):
            v=x[:i]+x[i+5:]
            for j in range(len(v)+1):
                z[i,j]=cost(v[:j]+'?'*5+v[j:],q,s,r)
        out['b1_217_'+label]={'tested':len(z),'minimum':min(z.values()),'least_cost_maps':[k for k,v in z.items() if v==min(z.values())]}
    # A numeric alternative in Nov7 or Nov28 cannot select the quoted words.
    for name,s1,s2 in [('p164_A5','5','6'),('p228_B2','4','5')]:
        sq,r=key(name)
        op=sq.translate(str.maketrans(s1+s2,s2+s1))
        body=mapping(F[name])[0]
        require(read(split(body,r)[0],sq)==read(split(body,r)[0],op),name)
        for (id,label),w in o.items():
            if id==name:require(encode(w,sq,r)==encode(w,op,r),[name,label])
    switches=[]
    for i in range(192,216):
        z={**F['p228_B2'],'operations':[['move',i,i+5,246]]}
        if mapping(z)[0]==mapping(F['p228_B2'])[0]:switches.append(i)
    require(len(switches)==24,'p228 mask identities')
    out['p228_equivalent_mask_starts']=switches
    ds={'p99_B1':'GXKX39','p112_A1':'GXKX5353','p111_A1':'G?KX5353','p160_A2':'219X217',
        'p215_A':'8238','p215_B2':'?ZENTES','p217_A2':'ALPENKORPS','p215_B1':'XDI?','p216_A3':'24X11',
        'p217_A1':'G2DO63','p213_A1':'18000XTONNEN','p213_A7':'11X18','p216_B2':'3STATIONEN',
        'p143_A':'FUERX?KMX','p124_A3':'11222XOP','p226_A2':'FUEROKM','p153_A3':'AXHXQX9X11XTEMESVAR',
        'p164_A4':'WES?LX?IRCO','p164_D':'1A11329OP','p212_A5':'6XXFELDKUECHE','p217_B2':'AOK11XX'}
    out['parallel_fields']={}
    for name,word in ds.items():
        require(word in rows[name],(name,word,rows[name]))
        out['parallel_fields'][name]={'start':rows[name].index(word),'conditional_raw':word}
    return out


def open_tests(rows,ks):
    D=load('open.json')
    # Only literal runs from primary frames. A long exact match is a lead.
    words=[w for k,t in rows.items() if not ('_alt' in k or '2017' in k) for w in re.findall('[A-Z]{4,}',t)]
    grams={n:{w[i:i+n] for w in words for i in range(len(w)-n+1)} for n in range(4,21)}
    keys={k:(v,D['squares'][k]) for k,v in D['ranks'].items()}
    for k in ('Nov7-9','Nov22-24','Nov28-Dec1'):
        keys[k+' candidate']=ks[k]['ranks'],ks[k]['reading']
    def models(id,t):
        if id=='p198':
            for i in range(len(t)+1): yield 'gap_before_'+str(i),t[:i]+'?'*5+t[i:]
        elif id=='p194_D1':
            for i in range(170):yield 'offset_'+str(i),'?'*i+t+'?'*(169-i)
        elif id=='p145_A':
            for n in range(192,421,2):yield 'missing_prefix_'+str(n-192),'?'*(n-192)+t
        else: yield 'native',t
    def screen(id,u):
        best=3
        ties=[]
        count=0
        maxpairs=0
        for model,t in models(id,u['analysis_source']):
            for k,(r,s) in keys.items():
                count+=1
                ps=split(t,r)[0]
                maxpairs=max(maxpairs,sum('?' not in p for p in ps))
                z=read(ps,s)
                for w in re.finditer('[A-Z]{4,}',z):
                    text=w[0]
                    for j in range(len(text)-max(4,best)+1):
                        n=max(4,best)
                        if text[j:j+n] not in grams[n] or len(text)-j<n:continue
                        while n<min(20,len(text)-j) and text[j:j+n+1] in grams[n+1]:n+=1
                        if n>best:ties=[];best=n
                        ties.append([model,k,w.start()+j,text[j:j+n]])
        return {'model_key_tests':count,'max_complete_pairs':maxpairs,'longest_exact_4_to_20':best if ties else None,
                'ties':len(ties),'first_ten':ties[:10]}
    return {'reference_4grams':len(grams[4]),'reference_8grams':len(grams[8]),'keys':len(keys),
            'targets':{k:screen(k,u) for k,u in D['targets'].items()},
            'controls':{k:screen(k,u) for k,u in D['controls'].items()}}
if __name__=='__main__':main()
