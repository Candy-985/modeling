from pathlib import Path
p=Path(__file__).parent/'建筑导览.html'
s=p.read_text(encoding='utf8')
if 'quietPin' not in s:
 s=s.replace("dot.style.left=active[3]", """dot.classList.toggle('quietPin',['纪中人','校训碑','校园牌坊','萧友梅艺术馆','逸仙堂'].includes(active[0]));
 dot.style.left=active[3]""").replace('</style>',"""#dot.quietPin{animation:soften 1.75s ease-out forwards}@keyframes soften{0%,67%{opacity:1}100%{opacity:0}}
</style>""")
 p.write_text(s,encoding='utf8')

