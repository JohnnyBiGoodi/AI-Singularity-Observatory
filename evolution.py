"""AI Evolution 1.1 · static entry points. Data are embedded, with no network clients."""
import json
from html import escape

AREAS={
 'progress':('AI Evolution','Результаты тестов по поколениям моделей, стоимость решения и горизонт задач.','bench'),
 'coding':('AI Coding','Сравнение базовых моделей на HumanEval и агентов в терминале.','code'),
 'mathematics':('AI Mathematics','Сравнение точного совпадения ответа на MATH и результатов FrontierMath.','math'),
 'autonomy':('AI Autonomy','Какую по сложности задачу модель решает с вероятностью 50%? Время измеряется по работе специалиста.','horizon'),
 'discoveries':('AI Science','Научные события с указанием статуса проверки. Плотность записей отражает полноту архива.','science'),
 'economics':('AI Economics','Расходы на одну попытку и доля решённых задач при одинаковом протоколе.','cost'),
 'efficiency':('AI Efficiency','Задержка ответа и время выполнения задания. Влияние оборудования и нагрузки не устранено.','speed'),
 'generations':('AI Models','Размер, активные параметры и заявленные пределы контекста.','parameters'),
 'road-to-agi':('Road to AGI','Отдельные проверяемые способности без суммарного балла и прогноза даты AGI.','road')}
def links(key):
 return '<nav class="areas" aria-label="Направления аналитики">'+''.join(f'<a class="{"active" if k==key else ""}" href="{k}.html">{a[0]}</a>' for k,a in AREAS.items())+'</nav>'
def panel(key,raw):
 title,lead,mode=AREAS[key]
 top=f'<link rel="stylesheet" href="assets/evolution.css"><p class="lead">{lead}</p>'+links(key)
 if mode=='science':
  return top+'<h2>Хронология открытий</h2>'
 if mode=='road':
  return top+'''<div class="grid"><article><em>01 / Самостоятельность</em><h2>Длинные задачи</h2><p>Сравнивайте горизонт при заданной вероятности успеха, числе попыток и одинаковой оболочке. Проверьте ширину интервалов. Устойчивость на незнакомых задачах требует отдельной оценки.</p><a href="autonomy.html">Открыть METR →</a></article>
<article><em>02 / Перенос навыков</em><h2>Код и математика</h2><p>Проверяйте, повторяется ли улучшение в разных дисциплинах. Публичные задания могут попадать в обучение. Для вывода о переносе нужны независимые закрытые выборки.</p><a href="coding.html">Код →</a> · <a href="mathematics.html">Математика →</a></article>
<article><em>03 / Научная проверка</em><h2>Воспроизводимость</h2><p>Отмечайте роль человека, независимое повторение и статус рецензирования. Успех специализированной системы сам по себе не подтверждает универсальность.</p><a href="discoveries.html">Хронология →</a></article>
<article><em>04 / Ограничения</em><h2>Цена и время</h2><p>Проверяйте устойчивость точности при фиксированном бюджете. Более дорогая попытка может оказаться невыгодной даже при лучшем ответе.</p><a href="economics.html">Стоимость →</a> · <a href="efficiency.html">Время →</a></article></div>'''
 data=json.dumps(raw,ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 return top+f'''<section id="lab" data-mode="{mode}">
 <script type="application/json" id="points">{data}</script>
 <script defer src="assets/orbit-plot.js"></script><script defer src="assets/evolution.js"></script>
 <noscript>Для работы с графиком включите JavaScript. <a href="charts.html">Таблица результатов</a></noscript>
 <div class="controls"><label>Вид анализа<select id="mode"></select></label><label>Тест · версия · методика<select id="suite"></select></label><label>Компания<select id="company"></select></label><label>От<input type="date" id="from"></label><label>До<input type="date" id="to"></label><button id="reset">Сбросить</button></div>
 <div id="box"><div class="row"><div><em id="caption"></em><h2 id="headline"></h2></div><div class="tools"><label id="logLabel"><input type="checkbox" id="log"> Лог. шкала</label><button id="png">↓ PNG</button><button id="csv">↓ CSV</button></div></div>
 <div id="legend"></div><div id="plot"></div><p id="hint" aria-live="polite"></p>
 <div class="row"><small id="count"></small><div class="tools"><button id="minus" aria-label="Уменьшить">−</button><output id="zoom">100%</output><button id="plus" aria-label="Увеличить">+</button></div></div>
 <p id="method"></p><div id="credit"></div></div>
 <h2>Данные графика</h2><div id="table" tabindex="0" role="region" aria-label="Измерения с источниками"></div>
 <details class="box"><summary>Методика и права на данные</summary><p>Для ретроспективного сравнения по дате выпуска каждый результат относится к модели на момент её выхода только в смысле поколения. Тест мог проводиться позже. Даты публикации, измерения и внесения в архив указаны отдельно. Точки не интерполируются.</p>
 <p>Граница Парето выделяет варианты, для которых нет одновременно более дешёвого или быстрого и не менее точного решения, включая лучший результат при равных затратах. Учитываются только видимые варианты в данной группе. Погрешности при этом не моделируются.</p>
 <p>В CSV доступны только разрешённые наборы. Источники CC BY 4.0 указаны с авторами и ссылками. Подписи переведены, выборки сокращены. Другие результаты приведены для сопоставления с первоисточником. <a href="assets/NOTICE.txt">Лицензия графического модуля</a>.</p></details></section>'''
