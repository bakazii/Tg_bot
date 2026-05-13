import asyncio
import json
import random
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
player_names = []
player_ids = []
player_roles = []
votes = {}
is_voting = False
with open('token.json','r') as f:
    token = json.load(f)
API_TOKEN = token["Bot_TOKEN"]

with open('list_object.txt', 'r', encoding='utf-8') as f:
    all_locations = [line.strip() for line in f.readlines()]

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Привет! Я бот")
@dp.message(Command("help"))
async def help_command(message: types.Message):
    await message.answer("Все команды:\n/join-Присоединиться к игре\n"
                         "/play - начать игру\n"
                         "/reset - обнуляет список игроков")
@dp.message(Command("join"))
async def join_command(message: types.Message):
    name = message.from_user.first_name
    ids = message.from_user.id
    if ids not in player_ids:
        player_ids.append(ids)
        player_names.append(name)
        await message.answer(f"Игрок {name} добавлен! Всего игроков {len(player_ids)}")
    else:
        await message.answer(f"Ошибка! игрок {name} уже есть в списке")
@dp.message(Command("play"))
async def play_command(message: types.Message):
    if len(player_ids) < 3:
        await message.answer("Ошибка! в игру можно играть от 3 игроков")
    else:
        current_location = random.choice(all_locations)
        who_sion = random.randint(0,len(player_ids)-1)
        player_roles.clear()
        votes.clear()
        for i in range(len(player_ids)):
            if i == who_sion:
                player_roles.append('Шпион')
                await bot.send_message(chat_id=player_ids[i],text='Ты шпион!\nТвоя задача не дать себя вычислить!')
                votes[player_names[i]] = 0
            else:
                player_roles.append("Игрок")
                await bot.send_message(chat_id=player_ids[i],text=f'Ты игрок!\nТвоя задача вычислить шпиона\nЯ загадал {current_location}')
                votes[player_names[i]] = 0
        await message.answer("Сообщения разосланы в лс")
        for i in range(len(player_ids)):
            await message.answer(f"Слушаем игрока {player_names[i]}")
            await asyncio.sleep(10)
        await message.answer("Время на обсуждение вышло у вас 20 секунд чтобы написать ник-нейм игрока которого вы хотите выгнать")
        global is_voting
        is_voting = True
        if is_voting:
            await asyncio.sleep(20)
        is_voting = False
        kicked_player = max(votes, key=votes.get)
        await message.answer(f"Игроки решили выгнать: {kicked_player}!")
        for i in range(len(player_ids)):
            if kicked_player == player_names[i]:
                if player_roles[i].lower() == 'шпион':
                    await message.answer('Поздравляем! игроки победили выгнав шпиона!')
                else:
                    await message.answer("Поздравляем! шпион смог не выдать себя!")

@dp.message(Command("reset"))
async def reset_command(message: types.Message):
    global player_ids
    player_ids = []
    await message.answer("Список игроков очищен!")


@dp.message()
async def catch_votes(message: types.Message):
    global is_voting
    if is_voting:
        vote_name = message.text
        if vote_name in votes:
            votes[vote_name] += 1
            await message.answer(f"Голос против {vote_name} принят!")
        else:
            await message.answer("Такого игрока нет в списке!")


async def main():
    print("Бот запущен и готов к работе!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())