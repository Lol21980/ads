# Работа 4. Сервис и окно

Сначала выполните prepare_labs.py из корня по общей инструкции. Для отдельного запуска используйте отдельное окружение Python 3.12 в этой папке.

~~~powershell
python -m pip install -r requirements_lr4.txt
python -m src.run_lr3
python -m uvicorn src.api.main:app --port 8000
~~~

Это ранняя версия. Для проверки результатов курсовой используйте основной проект в корне.

Во втором терминале из этой папки в том же окружении выполните `python -m src.desktop.app`.
