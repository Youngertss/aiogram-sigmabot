import random
from aiogram import Bot, Dispatcher, types, executor
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

from hugging_face import is_sigma_tox
from config import HELP_COMMAND, ALL_COMMANDS
from settings import TOKEN_API
from sqlite3_sigma import db_start, get_curr_question
from info import *

storage = MemoryStorage()
bot=Bot(TOKEN_API)
dp = Dispatcher(bot=bot,
                storage = storage)

length_data = 12

class TestInfo(StatesGroup):
    
    testing = State()
    story = State()

def get_question_ikb_buttons(answer1,answer2,answer3, prize1, prize2, prize3):
    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(answer1, callback_data=prize1)],
        [InlineKeyboardButton(answer2, callback_data=prize2)],
        [InlineKeyboardButton(answer3, callback_data=prize3)],
    ])
    return ikb

def add_help_buttons():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    length_comms = len(ALL_COMMANDS) 
    if len(ALL_COMMANDS)%2==0:
        for i in range(2,length_comms,2):
            kb.add(KeyboardButton(ALL_COMMANDS[i]), KeyboardButton(ALL_COMMANDS[i+1]))
    else:
        kb.add(KeyboardButton(ALL_COMMANDS[2]))
        for i in range(3,length_comms,2):
            kb.add(KeyboardButton(ALL_COMMANDS[i]), KeyboardButton(ALL_COMMANDS[i+1]))
            
    return kb

# basic----info/help/start and etc-----

async def on_startup(_):
    print("Bot online..")


@dp.message_handler(commands=['info', "start"])
async def get_info(message: types.Message):
    await message.reply(
        text = f"Welcom, young sigma {message.from_user.first_name}!\n"+INFO_TEXT, 
        reply_markup = ReplyKeyboardRemove())

@dp.message_handler(commands=['help'])
async def get_help(message: types.Message):
    await message.answer(
        text = f"Sigma with name {message.from_user.first_name} needs a help? Here you are:\n"+HELP_COMMAND,
        reply_markup = add_help_buttons())
    # await message.delete()

#woman ---- callbacks----

woman_ikb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton("Yes", callback_data='yes'), InlineKeyboardButton("No", callback_data='no')]
])

start_test_ikb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton("Let's start!", callback_data="start_test"), InlineKeyboardButton("I changes my mind", callback_data="cancel_test")]
])

@dp.message_handler(commands=['woman']) #сделать с помощью колбэка и инлайн кнопок варики ответа
async def get_woman(message: types.Message):
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Are you sure??? It will bu creepy!",
        reply_markup=woman_ikb
        )
    
@dp.callback_query_handler(text="yes")
async def woman_ikb_answer(callback: types.CallbackQuery) -> None:
    await bot.send_photo(
        chat_id=callback.message.chat.id,
        photo=random.choice(["https://avatars.mds.yandex.net/get-kinopoisk-image/1946459/76dc12b9-1fcb-4a06-b6f0-105e42b1283a/600x900", 
                                "https://i.pinimg.com/originals/b4/72/a1/b472a1234f0fad2a6bd45750c14e7bec.jpg"]),
        )

    await callback.message.answer(text = f"I have warned you...")
    await callback.message.delete()

@dp.callback_query_handler(text="no")
async def woman_ikb_answer(callback: types.CallbackQuery) -> None:
    await callback.message.answer(text = f"It is right, you don't have to do it. We are not in the cosmetic's shop to look at them 😯🙂😯")
    await callback.message.delete()
    

# история - ты сигма или нет
@dp.message_handler(commands=['issigma']) 
async def is_sigma(message: types.Message) -> None:
    await message.answer("Tell me your story!", reply_markup=ReplyKeyboardRemove())
    await TestInfo.story.set()

@dp.message_handler(content_types=['text'], state = TestInfo.story) 
async def verdict_to_story(message: types.Message, state:FSMContext) -> None:
    message.answer("Let me think a little.")
    result = await is_sigma_tox(message.text)
    if result:
        await message.answer("Huh, sigma bro 😯")
        await get_sigma_sticker(message)
    else:
        await message.answer("You made it wrong to be a sigma... 🥱")
        await bot.send_sticker(
            chat_id = message.from_user.id,
            sticker = "CAACAgIAAxkBAAELppVl7LzUkXEimU54HDHIco_R1V7BugACPjoAAjww2UpDOUTWrI7yYzQE"
        )
        
    await state.finish()


#sigma`s sticker-----
@dp.message_handler(commands=['iamsigma']) 
async def get_sigma_sticker(message: types.Message):
    await bot.send_sticker(
        chat_id=message.from_user.id,
        sticker=random.choice(sigma_stickers),
        reply_markup=ReplyKeyboardRemove()
        )



# test---
@dp.message_handler(commands=["sigmatest"])
async def start_test(message: types.Message, state: FSMContext):
    await bot.send_message(
        text="I will ask questions, and you just choose the answer option that suits you best. At the end, I'll share the results.",
        chat_id = message.from_user.id,
        reply_markup=start_test_ikb
    )
@dp.callback_query_handler(text="cancel_test")
async def prepare_to_test(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.answer("Whenever you're ready, feel free to come back!")
    await callback.message.delete()

@dp.callback_query_handler(text="start_test")
async def prepare_to_test(callback: types.CallbackQuery, state: FSMContext) -> None:
    global length_data
    await callback.answer("Let's go!")
    await db_start()
    # await callback.message.delete()
    await TestInfo.testing.set()
    
    ids_question = [i for i in range(length_data)]
    random.shuffle(ids_question)
    
    async with state.proxy() as data:
        data["res"] = 0
        data["answered"] = ids_question
        id = data["answered"].pop(0)
    
    curr_question = await get_curr_question(id)
    # print(curr_question)
    if max(len(curr_question[2]), len(curr_question[3]), len(curr_question[4])) > 50:
        await callback.message.edit_text(
            curr_question[1]+"\n\n1. "+curr_question[2]+"\n2. "+curr_question[3]+"\n3. "+curr_question[4],
            reply_markup=get_question_ikb_buttons(
                1,2,3, curr_question[5], curr_question[6], curr_question[7]
                )
        )
    else:
        await callback.message.edit_text(
            curr_question[1], 
            reply_markup=get_question_ikb_buttons(
                curr_question[2],curr_question[3],curr_question[4],curr_question[5], curr_question[6], curr_question[7]
                )
        )
        
# questions...
@dp.callback_query_handler(lambda x: x.data.isdigit() or x.data[1:].isdigit(), state=TestInfo.testing)
async def testing(callback: types.CallbackQuery, state: FSMContext) -> None:    
    async with state.proxy() as data:
        data["res"] += int(callback.data)
        id = None
        if len(data["answered"])!=0:
            id = data["answered"].pop(0)

    if id != None:
        curr_question = await get_curr_question(id)
        # print(curr_question)
        if max(len(curr_question[2]), len(curr_question[3]), len(curr_question[4])) > 50:
            await callback.message.edit_text(
                curr_question[1]+"\n\n1. "+curr_question[2]+"\n2. "+curr_question[3]+"\n3. "+curr_question[4],
                reply_markup=get_question_ikb_buttons(
                    1,2,3, curr_question[5], curr_question[6], curr_question[7]
                    )
            )
        else:
            await callback.message.edit_text(
                curr_question[1], 
                reply_markup=get_question_ikb_buttons(
                    curr_question[2],curr_question[3],curr_question[4],curr_question[5], curr_question[6], curr_question[7]
                    )
            )
    else:
        await end_test_and_results(callback, state)

async def end_test_and_results(callback: types.CallbackQuery, state: FSMContext) -> None:
    async with state.proxy() as data:
        res = data['res'] * -1
    print(res)
    sticker = None
    text = "Test is over. "
    if res > 45:
        text+="You are an absolute sigma, sigma-pro, perfect 😯🙂 Keep it up, you're doing great!"
        sticker = "CAACAgIAAxkBAAELpqJl7MLNO6DN2sn0V8Ju3b2gJQhO4gACQkUAAlDj0Uo8I-qmRoy78DQE"
    elif res > 23:
        text+="You are a sigma, no doubt about it. There's still room for growth, but I believe in you. Only a true winner knows how challenging it can be to be in their position..."
        sticker = "CAACAgIAAxkBAAELpqRl7MLNemA5zt7C_EAUzuCTvnoh0AACejsAAq4k0Ephfna1f39_nzQE"
    elif res < 0:
        text+="Well, it seems you have some room for improvement... It might be worth reconsidering your views on life. Come back when you've had a chance to grow."
        sticker = "CAACAgIAAxkBAAELpqNl7MLNTP-hRphkvWb694rv1uoSnAACNzwAAgzc0UrG03gmzMZ6FjQE"
    else:
        text+="It looks like you're a beginner. But there's still plenty ahead of you! You've already started on the path to becoming a sigma; just remember not to look back (because a sigma stays focused). You can try retaking the test for a better result."
        sticker = "CAACAgIAAxkBAAELpqVl7MLN_7ZnfF_YKDj_cWP3qft4qwAC-jcAAtq40Urbql70DCxbXjQE"
        
    await callback.message.edit_text(text)
    await bot.send_sticker(
        chat_id = callback.message.chat.id,
        sticker = sticker
    )
    await state.finish()


#echo -------
@dp.message_handler(content_types=['text'])
async def echo(message: types.Message):            
    if message.text.lower() == "you are stupid":
        await bot.send_sticker(message.from_user.id, sticker="CAACAgIAAxkBAAELCxBlis5D0AqJlmUtu4Ra1pd3mtKEBwACui0AAitG2EqY44R71-fXHjME")

if __name__=="__main__":
    executor.start_polling(dp, on_startup=on_startup, skip_updates=True)

