from pathlib import Path
import json,re,shutil,math
from html import escape as esc
from datetime import date
from urllib.parse import urlsplit
from email.utils import formatdate
import calendar, evolution, insights
D=json.load(open('data.json',encoding='utf8'))
E,S,P=[D[k] for k in ('events','scores','posts')]
for rows,key in [(E,'id'),(S,'measurement_id'),(P,'slug'),(P,'message'),(P,'body')]:
 if len(rows)!=len(set(x[key] for x in rows)):raise ValueError('duplicate '+key)
def url(s):
 u=urlsplit(s)
 if u.scheme!='https' or not u.hostname or u.username or u.password or '\\' in s:raise ValueError('unsafe URL')
 return esc(s)
raw=json.loads(json.dumps(S))
for r in raw:
 url(r['source_url'])
 for field in ['release_date','observed_date','measured_date','source_date']:
  if r.get(field):date.fromisoformat(r[field])
 if r['score']=='' or not math.isfinite(float(r['score'])):raise ValueError('nonfinite measure')
 if 'low' in r and not 0<float(r['low'])<=float(r['score'])<=float(r['high']):raise ValueError('invalid interval')
for x in E+S+P:
 for k in ('date','source_date','event_date','measured_date','event'):
  if x.get(k):date.fromisoformat(x[k])
 for k,v in x.items():
  if isinstance(v,str) and k not in ('body','source_url'):x[k]=esc(v)
E.sort(key=lambda x:x['event_date'],reverse=True)
P.sort(key=lambda x:x['date'],reverse=True)
S.sort(key=lambda x:x['source_date'],reverse=True)
out=Path('docs')
out.mkdir(exist_ok=True)
for old in out.glob('article-*.html'):old.unlink()
shutil.copytree('assets',out/'assets',dirs_exist_ok=True)
base='https://johnnybigoodi.github.io/AI-Singularity-Observatory/'
tg='https://t.me/AI1Singularity'
nav={'index':'Главная','progress':'AI Evolution','news':'Новости','articles':'Статьи','charts':'Бенчмарки','timeline':'Хронология','topics':'Разделы','about':'О проекте'}
topics=dict(models='Нейросети и модели',science='Научные открытия',agents='Программирование и ИИ-агенты',robots='Робототехника',agi='AGI, ASI и сингулярность',reviews='Аналитические обзоры',progress='AI Evolution')
cats=dict(economics='Экономика',efficiency='Эффективность',models='Модели',biology='Биология',mathematics='Математика',chemistry='Химия',programming='Программирование',agents='Агенты',benchmarks='Тестирование',robotics='Робототехника',agi_asi='AGI и ASI',physics='Физика',medicine='Медицина',ai_research='Исследования ИИ',infrastructure='Инфраструктура и энергетика',society='Общество')
states=dict(peer_reviewed='Рецензируемая работа',official_release='Официальный выпуск',developer_claim='Заявление разработчика',independent_assessment_reported='Независимая оценка',preliminary='Предварительное исследование',claim='Заявление',forecast='Прогноз',independently_confirmed='Независимое подтверждение',independent_benchmark='Независимый бенчмарк',retracted='Результат отозван')
pages=[]
def page(key,title,body,desc='',post=None):
 if not re.fullmatch('[a-z0-9-]+',key) or key in pages:raise ValueError(key)
 pages.append(key)
 link=base+('' if key=='index' else key+'.html')
 desc=desc or title+' — публикации и данные об эволюции искусственного интеллекта в AI Singularity Observatory.'
 schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':link}
 if post:schema.update({'@type':'NewsArticle','headline':title,'datePublished':post['date'],'image':base+'assets/social.png','author':{'@type':'Organization','name':'AI Singularity Observatory'}})
 image=base+'assets/social.png'
 if post and 'insight' in post:
  a=post['insight']
  image=base+a.get('image','assets/social.png')
  schema.update({'@type':'Article','headline':a['title'],'name':a['title'],'description':a['description'],'dateModified':a['updated_at'],'image':image,'inLanguage':a['language'],'articleSection':a['category']})
 menu='<nav>' +''.join(f'<a class="{"active" if key==k or (key.startswith('article-') and k=='articles') else ""}" href="{k}.html">{v}</a>' for k,v in nav.items())+f'<a href="{tg}">Telegram ↗</a></nav>'
 (out/(key+'.html')).write_text(f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · AI Singularity Observatory</title><meta name="description" content="{desc}"><link rel="canonical" href="{link}"><link rel="alternate" type="application/rss+xml" href="rss.xml"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{link}"><meta property="og:type" content="{'article' if post else 'website'}"><meta property="og:image" content="{image}"><link rel="alternate" title="Insights" type="application/rss+xml" href="articles.xml"><link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="assets/style.css"><script type="application/ld+json">{json.dumps(schema).replace('<',chr(92)+'u003c')}</script><script defer src="assets/site.js"></script><body><header><a href="index.html"><img src="assets/logo.svg" alt="AI Singularity Observatory"></a>{menu}<details><summary>Меню</summary>{menu}</details></header><main>{'' if post or key=='index' else '<h1>'+title+'</h1>'}{body}</main><footer><small>AI SINGULARITY / OBSERVATORY</small><a href="about.html">Методология</a><a href="rss.xml">RSS</a><a href="{tg}">Подписаться в Telegram ↗</a></footer></body></html>''',encoding='utf8')
def attrs(**kw):return ' '.join(f'data-{k}="{v}"' for k,v in kw.items())
def listing(items,filters={},dates=False):
 if not items:return '<p>Проверенных материалов в разделе пока нет.</p>'
 controls='<label>Поиск<input name="q" type="search" placeholder="Ключевое слово"></label>'
 for k,(title,values) in filters.items():
  controls+=f'<label>{title}<select name="{k}"><option value="">Все</option>'+''.join(f'<option>{v}</option>' for v in dict.fromkeys(values))+'</select></label>'
 if dates:controls+='<label>С<input type="date" name="from"></label><label>По<input type="date" name="to"></label>'
 return '<section class="filter"><div class="tools">'+controls+'<button>Сбросить</button></div><output hidden>По заданным условиям ничего не найдено.</output>'+''.join(items)+'</section>'
def md(s):
 def sub(m):return '<a href="'+url(m[2])+'">'+esc(m[1])+' ↗</a>' if m[1] else '<strong>'+esc(m[3])+'</strong>'
 parts=[];end=0
 for m in re.finditer(r'\[([^\]]+)\]\((https://[^\s)]+)\)|\*\*([^*]+)\*\*',s):
  parts.extend([esc(s[end:m.start()]),sub(m)]);end=m.end()
 return '<p>'+(''.join(parts)+esc(s[end:])).replace('\n\n','</p><p>').replace('\n','<br>')+'</p>'
def card(x):
 t=topics[x['topic']]
 return f'''<article {attrs(date=x['date'],topic=t)}><small>{x['date']} · {t}</small><h3><a href="{x['slug']}.html">{x['title']} ↗</a></h3><p>{esc(excerpt(x)[:155])}…</p><a href="{x['slug']}.html">Читать материал →</a></article>'''
def event(x):
 d=x['event_date'];c=cats.get(x['category'],x['category']);org=x['organization']
 return f'''<article {attrs(year=d[:4],org=org,cat=c)}><small>{d} · {org} / {c}</small><h3>{x['model']} · {x['title']}</h3><p>{x['achievement']}</p><small>{states.get(x['evidence_status'],'Статус уточняется')} · </small><a href="{url(x['sources'][0])}">Источник от {x['source_date']} ↗</a></article>'''
def test(x):return x['benchmark']+' '+x['benchmark_version']
def bar(x,maximum=None):
 units={'billion':' млрд','k_tokens':'K токенов','minutes':' мин','minutes_approx':' мин (прибл.)','seconds':' с','usd':' USD','USD':' USD','usd_per_task':' USD / задачу'}
 if x['unit'] in units:
  scale,u=maximum,units[x['unit']]
 else:
  scale,u={'percent':(100,'%'),'points_of_42':(42,' из 42'),'solved_of_30':(30,' из 30'),'minutes_approx':(60,' мин ≈')}[x['unit']]
 n=float(x['score'])
 if not math.isfinite(n) or n<0 or (scale and n>scale) or x['event_id'] not in {e['id'] for e in E}:raise ValueError(x)
 d=x['measured_date'] or x['source_date'];m=x['model_version']
 line=f'<span class="bar"><i style="width:{100*n/scale}%"></i></span>' if scale else ''
 return f'''<article {attrs(date=d,test=test(x),model=m,org=x['organization'])}><small>{test(x)} · {"Тест" if x['measured_date'] else "Публикация"} {d}</small><details><summary>{m} · <b>{x['score'].replace('.',',')}{u}</b>{line}</summary><p>{x['organization']} · {x['methodology']} · {x['conditions']}</p><a href="{url(x['source_url'])}">Первоисточник ↗</a></details></article>'''
def article_chart(post):
 ids=post.get('chart',[])
 if not ids:return ''
 if not isinstance(ids,list) or not 2<=len(ids)<=6 or len(set(ids))!=len(ids):
  raise ValueError('Invalid chart IDs')
 by_id={row['measurement_id']:row for row in S}
 rows=[by_id[key] for key in ids]
 first=rows[0]
 fields='benchmark benchmark_version unit methodology conditions source_url source_date'.split()
 if (any(not first[k] or any(row[k]!=first[k] for row in rows) for k in fields)
     or len({row['model_version'] for row in rows})!=len(rows)
     or ']('+first['source_url']+')' not in post['body']):
  raise ValueError('Incompatible article chart')
 maximum=max(float(row['score']) for row in rows) or 1
 note='Шкала соответствует максимуму теста.' if first['unit'] in ('percent','points_of_42','solved_of_30') else 'Масштаб по наибольшему значению в этой группе.'
 return ('<section class="comparison"><h2>'+test(first)+'</h2><p>'+note+' Раскройте строку для просмотра условий.</p>'
         +''.join(bar(row,maximum) for row in rows)+'<a href="'+url(first['source_url'])+'">Источник измерений ↗</a></section>')

def excerpt(x):
 parts=x['body'].split('\n\n',1)
 return parts[-1].replace('**','').split('[')[0].strip() or x['title']

def values(rows,k):return [x[k] for x in rows]
def chart(rows):return listing([bar(x) for x in rows],dict(test=('Тест и версия',map(test,rows)),model=('Модель',values(rows,'model_version')),org=('Организация',values(rows,'organization'))),True)
def timeline(rows):return listing([event(x) for x in rows],dict(year=('Год',[x['event_date'][:4] for x in rows]),org=('Организация',values(rows,'organization')),cat=('Дисциплина',[cats.get(x['category'],x['category']) for x in rows])))
links='<div class="tools">'+''.join(f'<a class="box" href="{k}.html">{v} ↗</a>' for k,v in topics.items())+'</div>'
review='''<article><em>Разбор методики</em><h2>Что означает час автономности?</h2><p>METR измеряет сложность задачи через время, которое на неё тратит специалист. Горизонт в один час означает, что модель справляется примерно с половиной задач такого масштаба. Сама попытка агента может занять совсем другое время.</p><p>Поэтому для планирования работы важны и требуемая надёжность, и цена проверки. Даже если время специалиста одинаково, исправление кода с автоматическими тестами и проверка научной гипотезы требуют разных способов контроля.</p><a href="https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/">Исследование METR ↗</a></article>'''
page('topics','Тематические разделы',links)
page('timeline','Хронология развития ИИ',timeline(E))
note='<p>Раскройте строку для просмотра условий. Для тестов с известным максимумом показана доля от полной шкалы. Сравнивайте только одинаковые методики и версии. Для неизвестной даты теста указана дата публикации.</p>'
page('charts','Бенчмарки и результаты',note+chart(S))
page('news','Новости',listing(list(map(card,P)),dict(topic=('Рубрика',[topics[x['topic']] for x in P])),True))
for x in P:
 if not re.fullmatch('[a-z0-9-]+',x['slug']) or type(x['message'])!=int:raise ValueError()
 eventdate=' · Событие '+x['event'] if x['event'] else ''
 page(x['slug'],x['title'],f'''<div class="read"><a href="{x['topic']}.html">{topics[x['topic']]}</a><h1>{x['title']}</h1><small>Опубликовано {x['date']}{eventdate}</small>{md(x['body'])}{article_chart(x)}<a href="{tg}/{x['message']}">Пост в Telegram ↗</a><h2>Читайте также</h2>'''+''.join(card(y) for y in P if y!=x)+'</div>',esc(excerpt(x)[:150]),x)
for k,t in topics.items():
 rows=[x for x in E if x['category'] in dict(science=['biology','chemistry','mathematics','physics','medicine','ai_research','infrastructure'],agents=['agents','programming'],robots=['robotics'],models=['models'],agi=['agi_asi']).get(k,[])]
 b=''.join(card(x) for x in P if x['topic']==k)
 if k=='reviews':b+=review
 elif k=='progress':b=evolution.panel(k,raw)+b+'<h2>Все результаты</h2>'+note+chart(S)
 elif rows or not b:b+=timeline(rows)
 page(k,t,b)
for k,(label,lead,mode) in evolution.AREAS.items():
 if k=='progress':continue
 extra=evolution.panel(k,raw)
 if mode=='science':
  extra+=timeline([x for x in E if x['category'] in ['mathematics','physics','chemistry','biology','medicine','ai_research','infrastructure']])
 page(k,label,extra,lead)
page('about','О проекте и методология','''<div class="read"><em>Observe. Measure. Understand.</em><h2>Наблюдать. Измерять. Понимать.</h2><p>Мы собираем историю развития ИИ с 2022 года. В хронику попадают записи с проверенными источниками. Статус указывает, кто оценивал результат. Рецензирование статьи само по себе не означает независимого воспроизведения. Прогнозы остаются мнением авторов.</p><p>В новостях дата относится к публикации в канале. На диаграммах одна запись соответствует одному измерению. Пропуски не заполняются. Общего показателя приближения к AGI мы не рассчитываем.</p><img width="130" src="assets/mark.svg" alt="Орбитальный Монолит"><h2>Орбитальный Монолит</h2><p>Окружность и орбита напоминают о формах природы. Прямые грани Монолита символизируют работу разума. Пропорции 1 ∶ 4 ∶ 9 соответствуют квадратам первых трёх натуральных чисел. Золотая точка отмечает открытие на фоне неизвестности.</p></div>''')
page('index','Обсерватория искусственного интеллекта',f'''<div class="hero"><em>AI Singularity Observatory</em><h1>Наблюдая за<br>эволюцией<br>интеллекта</h1><p>Наблюдать. Измерять. Понимать.</p><a class="cta" href="timeline.html">Изучить хронологию →</a> <a href="{tg}">Подписаться в Telegram ↗</a></div><div class="stats"><span><b>{len(E)}</b> событий</span><span><b>{len(S)}</b> измерений</span><span><b>{len(set(map(test,S)))}</b> версий тестов</span><span><b>2022</b> начало архива</span></div><div class="row"><h2><a href="progress.html">AI Evolution ↗</a></h2><small>Сравнение моделей · Горизонт задач · Цена и время</small></div><div class="cols"><div><div class="row"><h2>Последние новости</h2><a href="news.html">Все новости →</a></div>'''+''.join(map(card,P[:3]))+'''</div><div><div class="row"><h2>Результаты тестов</h2><a href="charts.html">Все данные →</a></div>'''+''.join(map(bar,[x for x in S if x["unit"]=="percent"][:4]))+'</div></div><h2>Ключевые события</h2><div class="grid">'+''.join(event(x) for x in E if x['significance']=='A')+'</div><h2>Аналитика</h2>'+review+'<h2>Разделы</h2>'+links)
insights.build(out,base,page,listing,md,url,tg)
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+('' if k=='index' else k+'.html')+'</loc></url>' for k in pages)+'</urlset>')
(out/'rss.xml').write_text(f'<rss version="2.0"><channel><title>AI Singularity Observatory</title><link>{base}</link><description>Новости ИИ</description>'+''.join(f"""<item><title>{x['title']}</title><link>{base}{x['slug']}.html</link><guid>{base}{x['slug']}.html</guid><pubDate>{formatdate(calendar.timegm(date.fromisoformat(x['date']).timetuple()),usegmt=True)}</pubDate></item>""" for x in P)+'</channel></rss>',encoding='utf8')
for f in out.glob('*.html'):
 if f.stem not in pages:f.unlink()
# Preserve Google Search Console verification across every build.
shutil.copyfile('assets/google2f95663d36080f95.html',out/'google2f95663d36080f95.html')
print(len(pages),'pages')
