# Observatory 1.2 · Insights

[Статьи](https://johnnybigoodi.github.io/AI-Singularity-Observatory/articles.html) · [Отдельная лента RSS](https://johnnybigoodi.github.io/AI-Singularity-Observatory/articles.xml)

В публичную папку articles поступают исключительно одобренные Markdown-файлы. Имя совпадает со slug. Адрес article-{slug}.html остаётся постоянным. JSON между строками --- содержит id, slug, title, description, published_at, updated_at (даты ISO UTC), category, tags, language (ru), status (published), sources (массив title и url), необязательные image и sections. Черновики, редакционные источники и материалы для Telegram хранятся отдельно в закрытом контуре.

Разделяйте блоки пустой строкой. Поддерживаются заголовки ## и ###, жирный текст, HTTPS-ссылки, списки с дефисом, таблицы с вертикальными чертами, локальные графики и иллюстрации ![описание](assets/plot.svg). Для формул используйте Unicode и простые индексы, например $$E = mc^{2}$$. Полный LaTeX не поддерживается. Оглавление появляется с третьего раздела. Время чтения округляется вверх из расчёта 200 слов в минуту.

Проверяйте права на изображения, первоисточники и точность утверждений. Явно обозначайте прогнозы и условные примеры. Для связанных материалов используйте общие теги или категорию. Сборка и проверки выполняются командами python build.py и python test.py.
