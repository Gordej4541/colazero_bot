from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, ContextTypes

from loguru import logger

import random
import os
import time
import s_taper
from s_taper.consts import *
from токен import TOKEN


logger.add("log.log")
logger.success("Бот запущен")

scheme = {
    "command": TEXT + KEY,
    "count": INT
}
stats = s_taper.Taper("stats", "stats.db").create_table(scheme)
scheme2 = {
    "id": TEXT + KEY,
    "memes_answer": TEXT,
    "characters_answer": TEXT,
    "zzz_answer": TEXT,
    "kazik_answer_1": TEXT,
    "kazik_answer_2": TEXT,
    "kazik_answer_3": TEXT,
    "kazik_wait_1": TEXT,
    "kazik_wait_2": TEXT,
    "song_answer": TEXT,
    "ban_answer": TEXT,
    "music_answer": TEXT
}
texts = s_taper.Taper("texts", "texts.db").create_table(scheme2)

scheme3 = {
    "id": INT + KEY,
    "memes": TEXT
}
meme_table = s_taper.Taper("memes", "memes.db").create_table(scheme3)
scheme4 = {
    "id": INT + KEY,
    "strocks": TEXT
}
strochka_table = s_taper.Taper("strocks", "strocks.db").create_table(scheme4)
scheme5 = {
    "id": INT + KEY,
    "chars": TEXT
}
char_table = s_taper.Taper("characters", "characters.db").create_table(scheme5)
scheme6 = {
    "id": INT + KEY,
    "profiles": TEXT
}
profiles = s_taper.Taper("profiles", "profiles.db").create_table(scheme6)

scheme7 = {
    "id": INT + KEY,
    "chell": TEXT
}
ban_chells = s_taper.Taper("ban_chells", "ban_chells.db").create_table(scheme7)

scheme8 = {
    "id": INT + KEY,
    "chell": TEXT,
    "status": TEXT
}
admin_group = s_taper.Taper("admin", "admin_group.db").create_table(scheme8)

scheme9 = {
    "id": TEXT + KEY,
    "message": TEXT,
    "garanty": INT,
    "j_garanty": INT
}
chat_users = s_taper.Taper("users", "messages.db").create_table(scheme9)




app = Application.builder().token(TOKEN).build()

# Глобальные переменные
memes_list = [i for j, i in meme_table.read_all()]
character_list = [i for b, i in char_table.read_all()]
song_list = [i for c, i in strochka_table.read_all()]

commands = ("команды:\n\n"
            " мем\n"
            " кто я из ззз/зетки\n"
            " запись ... (допишите сами)\n"
            " строчка из песни\n"
            " гарант\n"
            " казик\n"
            " диджей музычку\n"
             " стата команд\n"
            " все строки\мемы\персы\профили\n")



ban_list = [user for idet, user in ban_chells.read_all()]

admin_list = [user for idit, user, status in admin_group.read_all() if status != "обычный"]


smiles = [
    "😊", "😁", "😂", "🤣", "😃", "😄", "😅", "😆", "😉", "😍",
    "🥰", "😘", "😗", "😙", "😚", "😋", "😛", "😜", "🤪", "😎",
    "🤩", "🥳", "😏", "🥱", "🥴", "🥵", "🤗", "🤭", "🤔", "🤫",
    "🤐", "🫢", "🫡", "🥸", "🥹", "🥺", "😌", "😔", "😕", "🙃",
    "🥴", "🥵", "🥶", "🥷", "🥼", "🥽", "🥾", "🥿", "😱", "😨",
    "😰", "🥱", "😩", "😫", "🥵", "🥶", "🥺", "😢", "😭", "😿",
    "😤", "😠", "😡", "🤬", "🤯", "😳", "🥵", "🥶", "🥷", "🥳",
    "🥳", "👏", "👍", "👎", "👋", "🙏", "🙌", "💪", "🤝", "✌️",
    "🤘", "🤙", "👈", "👉", "👆", "👇", "☝️", "✋", "✌", "👌",
    "👈", "👉", "👆", "👇", "☝️", "✋", "✌", "👌", "👈", "👉"
]
AUTO_EMOJI_DICT = {}

kazik_list = ["🍋", "🍌", "🍓", "7️⃣"]
kazik_list2 = ["🍋", "🍌", "🍓"]
k_time = 0
last_command_time = None
cooldown_period = stats.read("command", "cooldown_period")[1]

idiotina = stats.read("command", "profiles")[1]

memes_answer = str(texts.read("id", idiotina)[1])
characters_answer = str(texts.read("id", idiotina)[2])
zzz_answer = str(texts.read("id", idiotina)[3]) 
kazik_answer_1 = str(texts.read("id", idiotina)[4])
kazik_answer_2 = str(texts.read("id", idiotina)[5])
kazik_answer_3 = str(texts.read("id", idiotina)[6])
kazik_wait_1 = str(texts.read("id", idiotina)[7])
kazik_wait_2 = str(texts.read("id", idiotina)[8])
song_answer = str(texts.read("id", idiotina)[9])
ban_answer = str(texts.read("id", idiotina)[10])
music_answer = str(texts.read("id", idiotina)[11])


logger.success("Получен доступ к базам данных")



# Обработчик новых участников
async def new_member(update: Update, context: CallbackContext):
    await update.message.reply_text(f"Привет, я бот, созданный Мияби (ThatStorm). "
                                    f"Надеюсь, тебе будет уютно в нашем чате☺️")
    chat_users.write([update.message.from_user.username, "", 30, 10])
    logger.success("Новый участник во флуде: " + update.message.from_user.username)


# Обработчик покинувших чат
async def left_member(update: Update, context: CallbackContext):
    user = update.message.left_chat_member
    moders = [v for s, v, o in admin_group.read_all()]
    x = ""
    for z in moders:
        x += f"@{str(z)}, "

    goodbye_message = (f"Пользователь @{user.username} покинул нас. И не скинул ножки :( \n\n"
                       f"{x}я не помню его (ее) роль :/")
    await update.message.reply_text(goodbye_message)
    chat_users.delete_row("id", update.message.from_user.username)
    logger.critical("Участник покинул флуд: " + update.message.from_user.username)
 

async def handle_message(upd: Update, context: CallbackContext):
    global memes_answer, characters_answer, zzz_answer, song_answer, kazik_answer_1, kazik_answer_2, kazik_answer_3, \
        kazik_wait_1, kazik_wait_2, ban_answer, music_answer, cooldown_period, memes_list, character_list, song_list, admin_list, \
        ban_list
    try:

        k1 = random.choice(kazik_list)
        k2 = random.choice(kazik_list)
        k3 = random.choice(kazik_list)
        current_time = time.time()


        mem_r = stats.read("command", "мем")[1]
        kto_ya_zzz = stats.read("command", "кто я из ззз/зетки")[1]
        strochka = stats.read("command", "строчка из песни")[1]
        command = stats.read("command", "командес")[1]
        dj_muzichku = stats.read("command", "диджей музычку")[1]
        kazino = stats.read("command", "казик")[1]
        try:
            handle_outputs = chat_users.read("id", upd.message.from_user.username)[1]
            j_garant = chat_users.read("id", upd.message.from_user.username)[2]
            garant = chat_users.read("id", upd.message.from_user.username)[3]
        except:
            chat_users.write([upd.message.from_user.username, "", 0, 0])
            handle_outputs = chat_users.read("id", upd.message.from_user.username)[1]
            j_garant = chat_users.read("id", upd.message.from_user.username)[2]
            garant = chat_users.read("id", upd.message.from_user.username)[3]




        if upd.message.chat.id != -1002168556271 and upd.message.from_user.username not in admin_list:
            await upd.message.reply_text("Схуяли я тут должен работать?")
            return

        if upd.message.reply_to_message and upd.message.from_user.username == "VergilSpardaevich":
            if 'спокойной ночи' in upd.message.text.lower():
                await upd.message.reply_to_message.reply_text('Спокойной ночи любимка')
            elif upd.message.text.lower() == "ебани разок":
                await upd.message.reply_to_message.reply_text(f'*ударил {upd.message.reply_to_message.from_user.first_name}*')


        if upd.message.text.lower() == 'кола зеро бот':
            await upd.message.chat.send_message('О, это я! Я - бот, специально созданый @VergilSpardaevich для этого чата!')



        elif upd.message.text.lower() == "кто ч":
            await upd.message.reply_text('Ты друн')


        elif upd.message.text.lower().startswith("+запись"):
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            user_mes = upd.message.text
            user_message = user_mes[8:]
            j_garant = chat_users.read("id", str(upd.message.from_user.username))[2]
            garant = chat_users.read("id", str(upd.message.from_user.username))[3]
            chat_users.write([upd.message.from_user.username, user_message, j_garant, garant])
            await upd.message.reply_text("Записано!")
            logger.info("Переделано начало сообщения для " + str(upd.message.from_user.username))



        elif upd.message.text.lower() == 'мем':
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            meme = str(random.choice(memes_list))
            await upd.message.reply_text(f"{handle_outputs}\n{memes_answer} {meme}\n{zzz_answer}")
            stats.write(["мем", mem_r + 1])
            logger.info("Команда мем: " + str(upd.message.from_user.username))



        elif upd.message.text.lower() == 'кто я из ззз' or upd.message.text.lower() == 'кто я из зетки':
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            character = random.choice(character_list)
            await upd.message.reply_text(f"{handle_outputs}\n{characters_answer} {character}\n{zzz_answer}")
            stats.write(["кто я из ззз/зетки", kto_ya_zzz + 1])
            logger.info("Команда кто я из ззз/зетки: " + str(upd.message.from_user.username))


        elif upd.message.text.lower() == "казик":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            logger.info("Команда казик: " + str(upd.message.from_user.username))
            first = chat_users.read("id", str(upd.message.from_user.username))[2]
            second = chat_users.read("id", str(upd.message.from_user.username))[3]
            global last_command_time
            if last_command_time is not None and current_time - last_command_time < cooldown_period:
                remeaning_seconds = int(cooldown_period - (current_time - last_command_time))
                await upd.message.reply_text(f"{kazik_wait_1}{kazik_waiting(remeaning_seconds)} {kazik_wait_2}")
            else:
                k = random.randint(1, 100)
                if 2 <= k <= 10 or int(second) == 10:
                    k1 = random.choice(kazik_list2)
                    sent = await upd.message.reply_text(
                        f"{handle_outputs}\n{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}.")
                    mes_to_edit = sent.message_id
                    try:
                        for i in range(7):
                            await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                             message_id=mes_to_edit,
                                                             text=f"{handle_outputs}\n<{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}>")
                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<{k1 + k1 + k1}>\n{kazik_answer_1}")
                    except:
                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<{k1 + k1 + k1}>\n{kazik_answer_1}")
                    chat_users.write(
                        [upd.message.from_user.username, chat_users.read("id", str(upd.message.from_user.username))[1],
                         int(chat_users.read("id", str(upd.message.from_user.username))[2]) + 1, 0])

                elif k == 1 or int(first) >= 30:
                    sent = await upd.message.reply_text(
                        f"{handle_outputs}\n{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}!")
                    mes_to_edit = sent.message_id
                    try:
                        for i in range(7):
                            await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                             message_id=mes_to_edit,
                                                             text=f"{handle_outputs}\n<{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}>")

                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<7️⃣7️⃣7️⃣>\n{kazik_answer_3}")
                    except:
                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<7️⃣7️⃣7️⃣>\n{kazik_answer_3}")
                    chat_users.write(
                        [upd.message.from_user.username, chat_users.read("id", str(upd.message.from_user.username))[1], 0,
                         int(chat_users.read("id", str(upd.message.from_user.username))[3]) + 1])


                elif k > 10:
                    while k1 == k2 and k2 == k3:
                        k1 = random.choice(kazik_list)
                        k2 = random.choice(kazik_list)
                        k3 = random.choice(kazik_list)
                    sent = await upd.message.reply_text(
                        f"{handle_outputs}\n<{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}>")
                    mes_to_edit = sent.message_id
                    try:
                        for i in range(7):
                            await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                             message_id=mes_to_edit,
                                                             text=f"{handle_outputs}\n<{random.choice(kazik_list) + random.choice(kazik_list) + random.choice(kazik_list)}>")
                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<{k1 + k2 + k3}>\n{kazik_answer_2}")
                    except:
                        await context.bot.edit_message_text(chat_id=upd.effective_chat.id,
                                                         message_id=mes_to_edit,
                                                         text=f"{handle_outputs}\n<{k1 + k2 + k3}>\n{kazik_answer_2}")
                    chat_users.write(
                        [upd.message.from_user.username, chat_users.read("id", str(upd.message.from_user.username))[1],
                         int(chat_users.read("id", str(upd.message.from_user.username))[2]) + 1,
                         int(chat_users.read("id", str(upd.message.from_user.username))[3]) + 1])
                last_command_time = current_time
            stats.write(["казик", kazino + 1])



        elif upd.message.text.lower() == "строчка из песни":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            song_str = str(random.choice(song_list))
            await upd.message.reply_text(f"{handle_outputs}\n{song_answer} {song_str}\n{zzz_answer}")
            stats.write(["строчка из песни", strochka + 1])
            logger.info("Команда строчка из песни: " + str(upd.message.from_user.username))



        elif upd.message.text.lower() == "командес":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            await upd.message.chat.send_message(commands)
            stats.write(["командес", command + 1])
            logger.info("Команда командес: " + str(upd.message.from_user.username))



        elif upd.message.text.lower() == "диджей музычку":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            full_song_path = os.path.join("songs", random.choice(os.listdir("songs")))

            with open(full_song_path, 'rb') as song:
                await upd.message.reply_audio(
                    audio=song,
                    caption=f"{handle_outputs}\n{music_answer}\n{zzz_answer}")
            stats.write(["диджей музычку", dj_muzichku + 1])
            logger.info("Команда диджей музычку: " + str(upd.message.from_user.username))


        elif upd.message.text.lower() == "гарант":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            await upd.message.reply_text(f"Гарантированный выигрыш через {10 - garant} депов\n"
                            f"Гарантированный джекпот через {30 - j_garant} депов")
            logger.info("Команда гарант: " + str(upd.message.from_user.username))


        elif upd.message.text.lower() == "стата команд":
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            await upd.message.reply_text(statas())
            logger.info("Команда стата команд: " + str(upd.message.from_user.username))


        elif upd.message.text.lower().startswith("+профиль"):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            idshnik = upd.message.text[9:]
            memes_answer = texts.read("id", idshnik)[1]
            characters_answer = texts.read("id", idshnik)[2]
            zzz_answer = texts.read("id", idshnik)[3]
            kazik_answer_1 = texts.read("id", idshnik)[4]
            kazik_answer_2 = texts.read("id", idshnik)[5]
            kazik_answer_3 = texts.read("id", idshnik)[6]
            kazik_wait_1 = texts.read("id", idshnik)[7]
            kazik_wait_2 = texts.read("id", idshnik)[8]
            song_answer = texts.read("id", idshnik)[9]
            ban_answer = texts.read("id", idshnik)[10]
            music_answer = texts.read("id", idshnik)[11]
            stats.write(["profiles", idshnik])
            await upd.message.reply_text(f"успешно изменено на профиль '{profiles.read('id', idshnik)[1]}'")
            logger.info("Изменение профиля: " + str(upd.message.from_user.username))


        elif upd.message.text.lower().endswith("хочу новый профиль"):
            logger.info(upd.message.from_user.username + " захотел новый профиль")
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("Хоти дальше")
                return
            await upd.message.chat.send_message(
                             "напиши: ответ на мем//ответ на перса//ответ после выбора//победа казика//проигрыш казика//"
                             "джекпот//начальное соо ожидания казика//после таймера оидания казика//ответ на строчку из песни//ответ забаненому юзеру//"
                             "ответ на музычку//название профиля//'новый профиль'\n\n"
                             "Пример:\n"
                             "Твой мем://Твой персонаж:// //Тебе везет//Не сегодня :(//ДЖЕКПОТ//Падаждэ еще//"
                             "плиз//Твоя строчка из песни://ты меня оскорбил, поэтому иди нахуй//Вот ваша песня"
                             "//дефолт//новый профиль")



        elif upd.message.text.lower().endswith("//новый профиль"):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            new_profile = upd.message.text[:-13].split("//")
            try:
                texts.write([int(texts.read_all()[-1][0]) + 1, new_profile[0], new_profile[1], new_profile[2],
                             new_profile[3], new_profile[4], new_profile[5], new_profile[6], new_profile[7],
                             new_profile[8], new_profile[9], new_profile[10]])
                profiles.write([int(profiles.read_all()[-1][0]) + 1, new_profile[11]])
                await upd.message.reply_text("Успешно добавлено")
            except Exception as e:
                await upd.message.reply_text(f"{e}")
            logger.info(upd.message.from_user.username + " добавил новый профиль")



        elif upd.message.text.lower().startswith("кд "):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            stats.write(["cooldown_period", int(upd.message.text[3:])])
            await upd.message.reply_text("успешно изменено время задержки до следующего казика")
            cooldown_period = stats.read("command", "cooldown_period")[1]
            logger.info(upd.message.from_user.username + " изменил кд казика")



        elif upd.message.text.lower().startswith("бот все "):
            if upd.message.from_user.username in ban_list:
                await upd.message.reply_text(ban_answer)
                return
            if upd.message.text.lower()[8:] == "мемы":
                x = "Все мемы:\n"
                for k, meme in meme_table.read_all():
                    x += f"{k}: {meme}\n"
                if upd.message.chat.id != upd.message.from_user.id:
                    await upd.message.reply_text("Отправил в лс, дорогуша")
                await context.bot.send_message(
                    chat_id=upd.message.from_user.id,
                    text=x)
                logger.info(upd.message.from_user.username + " получил список всем мемов")

            elif upd.message.text.lower()[8:] == "персы":
                x = "Все персы:\n"
                for k, meme in char_table.read_all():
                    x += f"{k}: {meme}\n"
                if upd.message.chat.id != upd.message.from_user.id:
                    await upd.message.reply_text("Отправил в лс, дорогуша")
                await context.bot.send_message(
                    chat_id=upd.message.from_user.id,
                    text=x)
                logger.info(upd.message.from_user.username + " получил список всех персов")

            elif upd.message.text.lower()[8:] == "строчки":
                x = "Все строчки из песен:\n"
                for k, meme in strochka_table.read_all():
                    x += f"{k}: {meme}\n"
                if upd.message.chat.id != upd.message.from_user.id:
                    await upd.message.reply_text("Отправил в лс, дорогуша")
                await context.bot.send_message(
                    chat_id=upd.message.from_user.id,
                    text=x)
                logger.info(upd.message.from_user.username + " получил список всех строчек из песен")

            elif upd.message.text.lower()[8:] == "профили":
                x = "все профили:\n"
                for k, meme in profiles.read_all():
                    x += f"{k}: {meme}\n"
                await upd.message.reply_text(x)
                logger.info(upd.message.from_user.username + " получил список профилей")

            elif upd.message.text.lower()[8:] == "модеры":
                x = "Все мои модеры:\n"
                for k, meme, status in admin_group.read_all():
                    if status != "обычный":
                        x += f"{meme}: {status}\n"
                await upd.message.reply_text(x)
                logger.info(upd.message.from_user.username + " получил список модеров")

            elif upd.message.text.lower()[8:] == "забаненные":
                x = "Все забаненные для бота челы:\n"
                for k, meme in ban_chells.read_all():
                    x += f"{k}: {meme}\n"
                await upd.message.reply_text(x)
                logger.info(upd.message.from_user.username + " получил список забаненных")



        elif upd.message.text.lower().startswith("бот удали "):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            if upd.message.text.lower()[10:13] == "мем":
                meme_table.delete_row("id", int(upd.message.text[14:]))
                await upd.message.reply_text("успешно удалено")
                memes_list = [i for j, i in meme_table.read_all()]
                logger.info(upd.message.from_user.username + f" удалил мем: {upd.message.text[14:]}")

            elif upd.message.text.lower()[10:19] == "персонажа":
                char_table.delete_row("id", int(upd.message.text[20:]))
                await upd.message.reply_text("успешно удалено")
                character_list = [i for j, i in char_table.read_all()]
                logger.info(upd.message.from_user.username + f" удалил персонажа: {upd.message.text[20:]}")

            elif upd.message.text.lower()[10:17] == "строчку":
                strochka_table.delete_row("id", int(upd.message.text[18:]))
                await upd.message.reply_text("успешно удалено")
                song_list = [i for j, i in strochka_table.read_all()]
                logger.info(upd.message.from_user.username + f" удалил строчку: {upd.message.text[18:]}")

            elif upd.message.text.lower()[10:17] == "профиль":
                profiles.delete_row("id", int(upd.message.text[18:]))
                await upd.message.reply_text("успешно удалено")
                logger.info(upd.message.from_user.username + f" удалил профиль: {upd.message.text[18:]}")

            elif upd.message.text.lower()[10:16] == "модера":
                if upd.message.text[17:] == "VergilSpardaevich" or upd.message.from_user.username != "VergilSpardaevich":
                    await upd.message.reply_text("Хорошая шутка. Ты был успешно удален из модеров")
                    time.sleep(10)
                    await upd.message.reply_text("Ладно, я пошутил. Я не могу удалить своего создателя без его ведома.")
                    logger.critical(upd.message.from_user.username + "попытался удалить создателя")
                    return
                if len(admin_group.read_all()) > 1:
                    await upd.message.reply_text("Я не могу остаться без модера.")
                    logger.error(upd.message.from_user.username + f" попытался удалить себя, единственного модера")
                    return
                admin_group.delete_row("chell", upd.message.text[17:])
                admin_list = [user for idite, user, status in admin_group.read_all() if status != "обычный"]
                await upd.message.reply_text("успешно удалено. Если он админ чата, добавьте его в модеры со статусом 'обычный'.")
                logger.info(upd.message.from_user.username + f" удалил из модеров бота: {upd.message.text[17:]}")

            elif upd.message.text.lower()[10:22] == "чела из бана":
                ban_chells.delete_row("chell", upd.message.text[23:])
                ban_list = [user for idet, user in ban_chells.read_all()]
                await upd.message.reply_text("успешно удалено")
                logger.info(upd.message.from_user.username + f" разбанил: {upd.message.text[23:]}")



        elif upd.message.text.lower().startswith("бот добавь "):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            if upd.message.text.lower()[11:14] == "мем":
                meme_table.write([meme_table.read_all()[-1][0] + 1, upd.message.text[15:]])
                memes_list = [i for j, i in meme_table.read_all()]
                await upd.message.reply_text("успешно добавлено")
                logger.info(upd.message.from_user.username + f" добавил мем: {upd.message.text[15:]}")

            elif upd.message.text.lower()[11:16] == "перса":
                char_table.write([char_table.read_all()[-1][0] + 1, upd.message.text[17:]])
                character_list = [i for j, i in char_table.read_all()]
                await upd.message.reply_text("успешно добавлено")
                logger.info(upd.message.from_user.username + f" добавил перса: {upd.message.text[17:]}")

            elif upd.message.text.lower()[11:18] == "строчку":
                strochka_table.write([strochka_table.read_all()[-1][0] + 1, upd.message.text[19:]])
                song_list = [i for j, i in strochka_table.read_all()]
                await upd.message.reply_text("успешно добавлено")
                logger.info(upd.message.from_user.username + f" добавил строчку: {upd.message.text[19:]}")

            elif upd.message.text.lower()[11:17] == "модера":
                admin_group.write([admin_group.read_all()[-1][0] + 1, upd.message.text.split()[-2], upd.message.text.split()[-1]])
                if upd.message.text.split()[-1] != "обычный":
                    admin_list = [user for idite, user, status in admin_group.read_all() if status != "обычный"]
                    logger.info(upd.message.from_user.username + f" добавил модера: {upd.message.text.split()[-2]}")
                await upd.message.reply_text("успешно добавлено")


            elif upd.message.text.lower()[11:21] == "чела нахуй":
                try:
                    ban_chells.write([ban_chells.read_all()[-1][0] + 1, upd.message.text[22:]])
                except:
                    ban_chells.write([0, upd.message.text[22:]])
                ban_list = [chel for l, chel in ban_chells.read_all()]
                await upd.message.reply_text("чел успешно добавлен к забаненным")
                logger.info(upd.message.from_user.username + f" забанил для бота чела: {upd.message.text[22:]}")


        if upd.message.text.lower().startswith("пидр "):
            if upd.message.from_user.username not in admin_list:
                await upd.message.reply_text("куда это мы ручки тянем?")
                return
            logger.info("Был запущен калл")
            chat_id = upd.effective_chat.id

            try:
                admins = await context.bot.get_chat_administrators(chat_id)
                participants = set()

                for admin in admins:
                    if not admin.user.is_bot and admin.user.id != context.bot.id:
                        participants.add(admin.user)

                emoji_line = []

                for user in participants:
                    username = user.username
                    user_id = user.id
                    emoji = random.choice(smiles)

                    if username:
                        mention_link = f'<a href="tg://user?id={user_id}">{emoji}</a>'
                        emoji_line.append(f"{mention_link} ")

                await upd.message.reply_text("Внимание, твари дрожащие! Все сюда!")

                while len(emoji_line) > 6:
                    emoji_lin = emoji_line[:5]
                    message = f"{upd.message.text[5:]}\n{"".join(emoji_lin)}"
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=message,
                        parse_mode="HTML",
                        disable_web_page_preview=True)

                    for i in range(5):
                        emoji_line.pop(0)
                message = f"{upd.message.text[8:]}\n{"".join(emoji_line)}\nВроде всех позвал"
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode="HTML",
                    disable_web_page_preview=True)



            except Exception as e:
                logger.error(f"Ошибка при созыве: {e}")
                await upd.message.reply_text("Произошла ошибка при выполнении команды.")
    except:
        pass


async def start(update: Update, context: CallbackContext):
    await update.message.reply_text("Привет! Я бот для флуда ColaZero")


async def help_command(upd: Update, context: CallbackContext):
    await upd.message.chat.send_message("команды:\n\n"
                                        " (для модеров)\n\n"
                                        "   кд - изменяет время до следующего казика\n"
                                        "   бот добавь\удали мем\строчку\перса\чела нахуй (чела из бана) (укажите юзернейм без @)"
                                        "\модера (напишите его юзернейм и статус (обычный или модер)) - добавляет"
                                        "или удаляет  то, что вы указали (по айди из команды 'все...'), из памяти бота\n"
                                        "   +профиль - изменяет профиль бота на тот что вы указали по айди из команды 'все профили'\n"
                                        "   хочу новый профиль - отправляет команду, которую необходимо написать для нового профиля\n"
                                        "   бот удали профиль - удаляет профиль бота\n\n"
                                        "(для обычных пользователей)\n\n"
                                        "   мем - отправляет рандомный мем\n"
                                        "   кто я из ззз/зетки - отправляет персонажа из Zenless zone zero, на которого вы "
                                        "больше всего похожи (но это не точно)\n"
                                        "   +запись ... (допишите сами) - записывает начало практически любого сообщения, с "
                                        "помощью которого будет обращаться к вам\n"
                                        "   строчка из песни - отправляет случайную строку из песни\n"
                                        "   командес - отправялет список команд без описания\n"
                                        "   казик - ну тут все понятно\n"
                                        "   гарант - отправляет гарант казика\n"
                                        "   диджей музычку - отправляет случайную песню\n"
                                        "   стата команд - отправляет статистику некоторых команд\n"
                                        "   бот все строки\мемы\персы\профили\модеры бота\забаненные - отправляет то, что вы "
                                        "укажете\n\n\nP.S. надеюсь, я не зря его создавал")



def kazik_waiting(timer):
    y = ""
    z = ""
    tim = [11, 12, 13, 14]

    if timer % 10 == 1 and timer % 60 not in tim:
        y = f"{timer % 60} секунду"
    elif 2 <= timer % 10 <= 4 and timer % 60 not in tim:
        y = f"{timer % 60} секунды"
    elif timer % 10 >= 5 or timer % 60 in tim:
        y = f"{timer % 60} секунд"

    if (timer // 60) % 10 == 1 and timer // 60 not in tim:
        z = f" {timer // 60} минуту"
    elif 2 <= (timer // 60) % 10 <= 4 and timer // 60 not in tim:
        z = f" {timer // 60} минуты"
    elif (timer // 60) % 10 >= 5 or timer // 60 in tim:
        z = f" {timer // 60} минут"

    x = f"{z} {y}"
    return x



def statas():
    first = stats.read("command", "мем")[1]
    second = stats.read("command", "кто я из ззз/зетки")[1]
    fifth = stats.read("command", "строчка из песни")[1]
    sixth = stats.read("command", "командес")[1]
    seventh = stats.read("command", "диджей музычку")[1]
    eighth = stats.read("command", "казик")[1]
    return (f"Статистика команд в чате (от 01.12.25):\n"
                    f"мем: {first}\n"
                    f"кто я из ззз/зетки: {second}\n"
                    f"строчка из песни: {fifth}\n"
                    f"командес: {sixth}\n"
                    f"диджей музычку: {seventh}\n"
                    f"казик: {eighth}\n")


async def auto_create_emoji_dict(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        # Получаем администраторов группы
        admins = await context.bot.get_chat_administrators(chat_id)

        # Собираем участников
        participants = set()
        for admin in admins:
            if not admin.user.is_bot and admin.user.id != context.bot.id:
                participants.add(admin.user)

        if not participants:
            await update.message.reply_text("Не удалось найти участников для обработки.")
            return

        # Очищаем старый словарь (или дополняем)
        AUTO_EMOJI_DICT.clear()

        # Автоматически создаём соответствия для каждого участника
        for user in participants:
            username = user.username

            if username:
                # Генерируем или берём случайный смайлик
                emoji = random.choice(smiles)

                link = f"https://t.me/{username}"

                # Сохраняем в словарь
                AUTO_EMOJI_DICT[username] = (emoji, link)


    except Exception as e:
        logger.error(f"Ошибка при автоматическом создании словаря: {e}")
        await update.message.chat.send_message("Ошибка при созыве пользователей")


# Регистрируем обработчики
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_member))
app.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, left_member))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler('help', help_command))

# Запуск бота
if __name__ == '__main__':
    app.run_polling()
