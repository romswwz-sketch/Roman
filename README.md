# Каска и Правила

Конвейер для YouTube-канала об охране труда на стройке (Кыргызстан): реальный случай → анимированные схемы → разбор ошибок с пунктами СН КР «Безопасность труда в строительстве».

Видео, звук и кадры в репозитории не хранятся — они собираются скриптами заново.

## Структура
- `make_info.py` — схемы (элементы сцен, анимация по словам голоса). Вертикаль 1080×1920, широкий кадр — `set_size(1920, 1080)`.
- `make_ai.py` — Shorts из эпизода: `cd episodes && python3 ../make_ai.py <id>.json`.
- `make_long.py` — длинный ролик 16:9 с главами и обложкой.
- `make_v3.py`, `make_pro.py`, `make_cover.py`, `make_short.py`, `make_video.py` — субтитры, голос (edge-tts), звук, обложки.
- `tts_all.py`, `tts_run.py` — озвучка эпизода заранее, с повторами.
- `episodes/` — эпизоды Shorts (`episodes/early/` — первые пробные).
- `long/` — длинные ролики: `longNN_slides.py`, `longNN_scenes.py`, `longNN_build.py`, тексты для YouTube и главы.
- `state.json` — журнал: `done` (Shorts), `long` (длинные), `queue`, `publish` (что отправлено на публикацию).
- `RUNBOOK.md` — подробная инструкция по выпуску.
- `norms.txt` — текст норм для сверки пунктов; `scenarii_sluchai.md`, `kontent_plan.md` — сценарии и темы.

## Установка
```bash
sudo apt-get install -y ffmpeg fonts-inter
pip install pillow edge-tts==7.4.1
```

## Сборка длинного ролика
```bash
mkdir long03 && cp long/long03_slides.py long03/slides.py && cp long/long03_scenes.py long03/scenes.py && cp long/long03_build.py long03/build.py && cp long/long02_tts_all.py long03/tts_all.py
cd long03 && python3 tts_all.py && python3 ../make_long.py .
```
