# Asyncio

## Из SWAPI (API персонажей Start Wars) выгружается информация о персонажах и загружается в базу данных

По персонажу выгружаются следующие поля:

- person_id;
- name;
- gender;
- skin_color;
- hair_color;
- eye_color;
- mass;
- homeworld;
- birth_year;

Выгрузка из API и загрузка в базу данных происходят асинхронно,
с использованием библиотеки asyncio.
