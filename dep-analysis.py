#!/usr/bin/env python3

import re
import sys
from debian import deb822

pkgdict={}
pkgprovides={}
inst={}

with open('by_inst', 'r') as by_inst:
   lines = by_inst.readlines()
   for count, line in enumerate(lines, 1):
       if line.startswith("#"):
           continue
       elif line.startswith('-'):
           break
       line = line.split()
       pkg=line[1]
       instcount = line[2]
       inst[pkg] = instcount 

for pkg in deb822.Packages.iter_paragraphs(open('Packages')):
    pkgname = pkg['Package']
    dep = pkg.get('Depends')
    depl = []
    if dep:
        depl = dep.split(", ")
    for i in range(len(depl)):
        depl[i] = re.split(" |:", depl[i])[0]
    pkg["DependsSet"] = set(depl)
    pkg['Inst'] = inst.get(pkgname, '1')
    pkgdict[pkgname] = pkg
    for p in pkg.get("Provides", "").split(", "):
        p = p.split(" ")[0]
        pkgprovides[p] = pkgname


#print('finish read')
#print(pkgprovides)

need_change = True
while need_change:
    need_change = False
    finish_count = 0
    for pkgname,pkg in pkgdict.items():
        if pkgdict[pkgname].get('Finish') == "True":
            finish_count += 1
            continue
        depl = pkg.get("DependsSet")
        expand = depl.copy()
        for d in depl:
            found = True
            while d not in pkgdict:
                oldd = d
                d = pkgprovides.get(oldd, oldd)
                if d == oldd:
                    found = False
                    break;
            if found:
                expand.update(pkgdict[d]['DependsSet'])
            else:
                print(f"Failed to find pkg: {d}", file=sys.stderr)
        if expand == depl:
            pkgdict[pkgname]['Finish'] = "True"
        else:
            pkg['DependsSet'] = expand
            need_change = True
            assert (expand == pkg.get("DependsSet"))

srcRef = {}
for pkgname,pkg in pkgdict.items():
    weight = int(inst.get(pkgname, 1))
    dsrcSet = set()
    for d in pkg['DependsSet']:
        dpkg = pkgdict.get(d)
        if not dpkg:
            continue
        dsrc = dpkg.get("Source", d).split(" ")[0]
        dsrcSet.add(dsrc)
    pkg['DependsSetSrc'] = dsrcSet
    for dsrc in dsrcSet:
        srcRef[dsrc] = srcRef.get(dsrc, 0) + weight

sorted_desc = sorted(srcRef.items(), key=lambda x: x[1], reverse=True)
for i in sorted_desc:
    print(i)
