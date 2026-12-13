import json, os, shutil, datetime
S=os.path.expanduser('~/video-to-code-skill-storage'); names=[l.strip() for l in open(f'{S}/.shim/daftar4.txt')]
stats={r[0]:r for r in json.load(open(f'{S}/.shim/stats4.json'))}
os.makedirs(f'{S}/archive',exist_ok=True)
for n in names:
    _,w,h,fps,dur,kf,mb,seg,words,tt=stats[n]; a=json.load(open(f'{S}/analysis/{n}/analysis.json'))
    pt=a.get('processing_time',{}).get('total',tt)
    ts=datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S'); orig=f'Ricks_Clips_-_{n}'
    arc=f'{S}/archive/{ts} {orig}'; os.makedirs(arc)
    title=n.replace('_',' ').replace(' s ',"'s ").replace('Can t',"Can't").replace('Don t',"Don't").replace('Japan s',"Japan's")
    head=(f"# Ringkasan video: {title}\n\n- **Video:** {orig}.webm\n- **Durasi:** {dur} detik\n- **Ukuran dan fps asli:** {w}x{h}, {fps} fps\n"
          f"- **Keyframe:** {kf} (PNG, ukuran asli, -vd 10), total {mb} MB\n- **Segmen transkrip:** {seg} ({words} kata)\n- **Detail ringkasan:** -sd 10\n\n---\n\n")
    body=open(f'{S}/summaries_tmp4/{n}.md').read().replace('@@TIME@@',f'**Total analysis time: {pt}**')
    open(f'{arc}/summary.md','w').write(head+body)
    shutil.move(f'{S}/analysis/{n}/narration.md',f'{arc}/narration.md')
    if os.path.exists(f'{S}/analysis/{n}.log'): shutil.move(f'{S}/analysis/{n}.log',f'{S}/analysis/{n}/process.log')
    shutil.move(f'{S}/analysis/{n}',f'{arc}/analysis')
    shutil.move(f'{S}/{orig}.webm',f'{arc}/{orig}.webm')
    print(os.path.basename(arc),pt)
