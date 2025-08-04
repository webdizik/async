import asyncio
import aiohttp

from models import Session, SwapiPeople, close_orm, init_orm, clear_orm


async def get_people(person_id, session):

    url_person = f"https://swapi.py4e.com/api/people/{person_id}/"
    response = await session.get(url_person)
    person_json_data = await response.json()

    if person_json_data.get("name") is not None:
        planet_id = person_json_data.get("homeworld").split("/")[-2]

        url_planet = f"https://swapi.py4e.com/api/planets/{planet_id}/"
        response = await session.get(url_planet)
        planet_json_data = await response.json()

        person_json_data["homeworld"] = planet_json_data.get("name")

    return person_json_data


async def add_people(people_json_list):

    async with Session() as session:
        swapi_people = [
            SwapiPeople(
                person_id=person_json.get("url").split("/")[-2],
                name=person_json.get("name"),
                gender=person_json.get("gender"),
                skin_color=person_json.get("skin_color"),
                hair_color=person_json.get("hair_color"),
                eye_color=person_json.get("eye_color"),
                mass=person_json.get("mass"),
                homeworld=person_json.get("homeworld"),
                birth_year=person_json.get("birth_year")
            )
            for person_json in people_json_list if person_json.get("name")
        ]

        session.add_all(swapi_people)

        await session.commit()


MAX_REQUESTS = 5


async def main():

    await clear_orm()

    await init_orm()

    async with aiohttp.ClientSession() as session:
        response = await session.get(f"https://swapi.py4e.com/api/people/")
        response_json = await response.json()

        count = response_json.get("count")

        i = 1
        while i <= count:
            coros = [get_people(id, session) for id in range(i, i + MAX_REQUESTS)]
            people_json_list = await asyncio.gather(*coros)

            for person_json in people_json_list:
                if person_json.get("name") == None:
                    count += 1

            add_people_coro = add_people(people_json_list)

            asyncio.create_task(add_people_coro)

            i += MAX_REQUESTS

    all_tasks = asyncio.all_tasks()
    current_task = asyncio.current_task()
    all_tasks.remove(current_task)
    for task in all_tasks:
        await task

    await close_orm()

if __name__ == "__main__":
    
    main_coro = main()
    asyncio.run(main_coro)