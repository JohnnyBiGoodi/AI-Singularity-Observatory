"""Insights 1.2. JSON front matter, restricted Markdown and local figures."""
import json, re, math, hashlib
from pathlib import Path
from html import escape as e
from datetime import date
from email.utils import formatdate
from calendar import timegm

def picture(src, alt):
    if not re.fullmatch(r'assets/[a-zA-Z0-9_-]+\.(png|webp|jpg|svg)', src) or not Path(src).is_file():
        raise ValueError('Unknown illustration')
    return f'<img src="{src}" alt="{e(alt)}">'

def render(body, md):
    toc, blocks = [], []
    for part in re.split(r'\n\s*\n', body.strip()):
        if part.startswith('## '):
            key = 'part-'+str(len(toc)+1)
            title = e(part[3:])
            toc.append(f'<a href="#{key}">{title}</a>')
            blocks.append(f'<h2 id="{key}">{title}</h2>')
        elif part.startswith('### '):
            blocks.append('<h3>'+e(part[4:])+'</h3>')
        elif m := re.fullmatch(r'!\[(.+?)\]\((.+?)\)',part):
            blocks.append('<figure>'+picture(m[2],m[1])+'<figcaption>'+e(m[1])+'</figcaption></figure>')
        elif part.startswith('|'):
            rows = [line.strip('|').split('|') for line in part.splitlines()]
            if len(rows)<3 or any(len(row)!=len(rows[0]) for row in rows):
                raise ValueError('Invalid table')
            def row(cells, tag):
                return '<tr>'+''.join(f'<{tag}>{e(c.strip())}</{tag}>' for c in cells)+'</tr>'
            blocks.append('<div class="scroll"><table>'+row(rows[0],'th')+''.join(row(r,'td') for r in rows[2:])+'</table></div>')
        elif part.startswith('$$') and part.endswith('$$'):
            formula = re.sub(r'([_^])\{([^{}]+)\}',lambda m: '<sub>'+m[2]+'</sub>' if m[1]=='_' else '<sup>'+m[2]+'</sup>',e(part[2:-2]))
            blocks.append('<div class="formula">'+formula+'</div>')
        elif part.startswith('- '):
            blocks.append('<ul>'+''.join('<li>'+e(x[2:])+'</li>' for x in part.splitlines())+'</ul>')
        else:
            blocks.append(md(part))
    contents = '<aside><small>В статье</small>'+''.join(toc)+'</aside>' if len(toc)>=3 else ''
    return contents+''.join(blocks)

def build(out,base,page,listing,md,url,tg):
    items=[]
    for path in Path('articles').glob('*.md'):
        raw=path.read_bytes()
        _,header,body=raw.decode().split('---\n',2)
        a=json.loads(header)
        if a['status']!='published': continue
        if path.stem!=a['slug'] or not a['sources'] or a['language']!='ru' or not body.strip():
            raise ValueError(path)
        if date.fromisoformat(a['updated_at'])<date.fromisoformat(a['published_at']):
            raise ValueError('Invalid dates')
        a.update(body=body,revision=hashlib.sha256(raw).hexdigest(),key='article-'+path.stem)
        items.append(a)
    items.sort(key=lambda a:(a['published_at'],a['slug']), reverse=True)
    for field in ['id','title','description']:
        if len({a[field] for a in items})!=len(items): raise ValueError('Duplicate '+field)
    cards,feed=[],[]
    for a in items:
        when=a['published_at']
        title,desc,cat=map(e,(a['title'],a['description'],a['category']))
        href=a['key']+'.html'
        link=base+href
        info=f'<small>{cat} · <time datetime="{when}">{date.fromisoformat(when):%d.%m.%Y}</time> · {math.ceil(len(a["body"].split())/200)} мин чтения</small>'
        cover=picture(a['image'],a['title']) if a.get('image') else ''
        index=e(' '.join(a['tags'])+' '+a['body'])
        cards.append(f'<article class="insight" data-cat="{cat}">{cover}{info}<h2><a href="{href}">{title}</a></h2><p>{desc}</p><span hidden>{index}</span><a href="{href}">Читать статью →</a></article>')
        sources=''.join(f'<li><a href="{url(s["url"])}">{e(s["title"])} ↗</a></li>' for s in a['sources'])
        related=[f'<p><a href="{b["key"]}.html">{e(b["title"])}</a></p>' for b in items if b!=a and (a['category']==b['category'] or set(a['tags'])&set(b['tags']))]
        refs='<h2>По теме</h2>'+''.join(related[:3]) if related else ''
        sections=dict(progress='AI Evolution',autonomy='Автономность',coding='Программирование',mathematics='Математика',discoveries='Наука',efficiency='Эффективность',economics='Экономика',generations='Модели')
        refs+='<p>'+' · '.join(f'<a href="{k}.html">{sections[k]}</a>' for k in ['progress']+a.get('sections',[]))+'</p>'
        content=f"""<article class="reading" data-revision="{a['revision']}"><a href="articles.html">← Статьи</a><h1>{title}</h1>{info}<br><small>Обновлено {date.fromisoformat(a['updated_at']):%d.%m.%Y}</small><p class="lead">{desc}</p>{cover}
        {render(a['body'],md)}<h2>Источники</h2><ol>{sources}</ol>{refs}<aside><a href="{tg}">Подписаться на AI Singularity в Telegram ↗</a></aside></article>"""
        page(a['key'],title,content,desc,dict(date=when,insight=a))
        stamp=formatdate(timegm(date.fromisoformat(when).timetuple()),usegmt=True)
        feed.append(f'<item><title>{title}</title><link>{link}</link><guid>{link}</guid><description>{desc}</description><pubDate>{stamp}</pubDate></item>')
    intro='<div class="row"><em>Insights / Аналитика</em><a href="articles.xml">RSS статей ↗</a></div><p>Разбираем научные работы об искусственном интеллекте, проверяем выводы и обсуждаем открытые вопросы.</p>'
    empty='<section class="hero"><em>Первый выпуск</em><h2>Готовим первую статью</h2><p>Пока идёт редакционная проверка, изучите результаты исследований в <a href="progress.html">AI Evolution →</a></p></section>'
    page('articles','Статьи',intro+(listing(cards,dict(cat=('Категория',sorted({e(a['category']) for a in items})))) if cards else empty))
    (out/'articles.xml').write_text(f'<rss version="2.0"><channel><title>AI Singularity Observatory · Insights</title><link>{base}articles.html</link><description>Аналитические статьи об ИИ</description>'+''.join(feed)+'</channel></rss>',encoding='utf8')
