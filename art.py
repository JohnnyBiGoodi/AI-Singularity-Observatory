from pathlib import Path
import random
random.seed(9)
def save(name,w,h,body):
 Path('assets/'+name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
mark='''<g fill="none" stroke="#8ec9ff" stroke-width="3"><circle cx="80" cy="80" r="61"/><ellipse cx="80" cy="80" rx="86" ry="19" transform="rotate(-36 80 80)"/><path fill="#000" stroke="#e3f1ff" d="M60 42L100 26V116L60 132Z"/><path fill="#1c354f" d="M60 42L50 38V128L60 132Z"/><path d="M50 38L90 22L100 26"/><circle fill="#d4a665" stroke="none" cx="146" cy="30" r="7"/></g>'''
save('mark',160,160,mark)
save('mono',160,160,mark.replace('#8ec9ff','white').replace('#e3f1ff','white').replace('#1c354f','black').replace('#d4a665','white'))
save('favicon',160,160,'<rect width="160" height="160" fill="#070b13"/>'+mark.replace('width="3"','width="6"'))
logo=mark+'''<g font-family="Arial,sans-serif" fill="#f0f3f8"><text x="183" y="80" font-weight="bold" font-size="49">AI SINGULARITY</text><text x="186" y="117" letter-spacing="12" font-size="23" fill="#8ec9ff">OBSERVATORY</text></g>'''
save('logo',600,160,logo)
stars=''.join(f'<circle cx="{random.randrange(1200)}" cy="{random.randrange(630)}" r="{random.choice([.45,.6,.8,1.2])}" opacity="{random.random():.2f}" fill="white"/>' for _ in range(850))
bg='''<defs><radialGradient id="a"><stop stop-color="#27517c"/><stop offset="1" stop-color="#070b13"/></radialGradient><radialGradient id="s"><stop stop-color="white"/><stop offset=".04" stop-color="#fff4cd"/><stop offset=".17" stop-color="#ebb17b" stop-opacity=".78"/><stop offset="1" stop-color="#df9260" stop-opacity="0"/></radialGradient><radialGradient id="p"><stop offset=".91" stop-color="#050912"/><stop offset=".982" stop-color="#10243c"/><stop offset=".997" stop-color="#478cd1"/><stop offset="1" stop-color="#c8edff"/></radialGradient></defs><rect width="1200" height="630" fill="#070b13"/><ellipse cx="760" cy="300" rx="670" ry="420" fill="url(#a)"/>'''+stars
save('social',1200,630,bg+'<g transform="translate(120 166) scale(1.6)">'+logo+'</g><text x="600" y="470" text-anchor="middle" font-family="sans-serif" font-size="28" fill="#d4a665">Observe. Measure. Understand.</text>')
save('telegram',1024,1024,'<rect width="1024" height="1024" fill="#070b13"/><g transform="translate(96 96) scale(5.2)">'+mark+'</g>')
save('sky',1200,520,bg+'''<circle cx="780" cy="364" r="201" fill="url(#s)"/><circle cx="780" cy="369" r="21" fill="#fffada"/><circle cx="930" cy="1770" r="1415" fill="url(#p)"/><ellipse cx="780" cy="363" rx="205" ry="6" fill="url(#s)"/><g stroke="#a3cff9" fill="none" stroke-width=".9"><ellipse cx="900" cy="220" rx="330" ry="83" transform="rotate(-27 900 220)" opacity=".55"/><ellipse cx="900" cy="220" rx="409" ry="110" transform="rotate(-27 900 220)" opacity=".22"/><path fill="#010308" d="M850 121L962 76V328L850 373Z"/><path fill="#101a29" stroke="#ffdfae" d="M850 121L822 110V362L850 373Z"/><path fill="#243b56" d="M822 110L934 65L962 76L850 121Z"/></g><circle cx="1105" cy="54" r="5" fill="#ffcd84"/>''')
