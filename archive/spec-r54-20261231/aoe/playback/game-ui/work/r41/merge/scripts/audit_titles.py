import json, re, sys
B="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data"
S=B+"/resources/zh/strings/key-value/key-value-strings-utf8.txt"
html=open(sys.argv[1],encoding='utf-8').read()
# parse string table
tab={}
for line in open(S,encoding='utf-8',errors='ignore'):
    m=re.match(r'^(\d+)\s+"(.*)"\s*$',line.strip())
    if m: tab[int(m.group(1))]=m.group(2)
sr=json.load(open(B+'/widgetui/stringreference.json'))
keys={k:v for k,v in sr.items() if isinstance(v,int)}
want_ids=['IDS_SED2_OPTION_FULL_TECH_TREE','IDS_GAME_BUTTON_GOTO_GATHER_POINT','IDS_GAME_BUTTON_CHAT','IDS_DIPLOMACY_WORD','IDS_OPTION_SPEECH_TO_TEXT_ADDITIONAL_OPTIONS','IDS_SED2_TITLE_MENU']
print('--- menupanel IDS -> numeric -> zh')
for k in want_ids:
    n=keys.get(k); print(' ',k,n,tab.get(n))
print('--- resource Help')
for n in (42011,42010,42012,42013,4313): print(' ',n,tab.get(n))
print('--- minimap Help')
for n in (4140,9271,40048,40049): print(' ',n,tab.get(n))
print('--- replay help')
for n in (300105,300106,300107,300108,300109,300110,300111,300112,300113,300321,300388,93600,93601,93602,300427,300428,300440): print(' ',n,tab.get(n))
print('--- checkbox labels')
for n in (12102,12103,12104,300320): print(' ',n,tab.get(n))
print('--- DOM title/aria-label listing')
for i,line in enumerate(html.split('\n'),1):
    for m in re.finditer(r'(title|aria-label)="([^"]+)"',line):
        print(i,m.group(1),m.group(2))
