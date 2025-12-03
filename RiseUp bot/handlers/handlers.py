from aiogram import Bot, types, Router, F
from aiogram.types import Message
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from states import sign
from keyboards.nomer import nomer
from keyboards.web import web
from keyboards.lang import inline_lang
from keyboards.uzbreply import uzbreply
from keyboards.rusreply import rusreply
from keyboards.engreply import engreply
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from keyboards.frontend import front
from keyboards.rufront import rufront
from keyboards.engfront import engfront
from keyboards.balans import balans
from models import User
import re
import os
import asyncio
router = Router()

def is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.set_state(sign.login)
    await message.answer("Assalomu alaykum RiseUp botidan foydalanish uchun ro'yhatdan o'ting ESLATMA: riseup.com website da qanday login va parol bilan kirgan bo'lsangiz shu tarzda kiriting!\nLoginingizni kiriting: ")

@router.message(sign.login)
async def get_login(message: Message, state: FSMContext):
    await state.update_data(login = message.text)
    await message.answer("Parolingizni kiriting: ")
    await state.set_state(sign.password)

@router.message(sign.password)
async def get_password(message: Message, state: FSMContext):
    await state.update_data(password = message.text)
    data = await state.get_data()
    await User.create(
        login= data.get("login"),
        password = data.get("password"),
    )

    await message.answer("Ma'lumotlaringiz qabul qilindi✅\nBotdan foydalanish uchun /menu kamandasini bosing!")
    await state.clear()

@router.message(Command("menu"))
async def start_menu(message: Message):
    await message.answer("Maroqli o'rganing😉", reply_markup = web)

@router.message(F.text == "✍️Qo'llanma")
async def use(message: Message):
    await message.answer("""👋 Xush kelibsiz!
Siz o‘z ustida ishlaydigan, ko‘nikmalarini oshirishni istaydigan, va kelajagiga sarmoya qiladigan inson bo‘lsangiz — SkillGrow siz uchun!

🚀 Nimalar qilishingiz mumkin?
🔧 Ko‘nikmalarni rivojlantiring:

Backend asoslari

Frontend boshlang‘ich tushunchalari

Kichik darslar, topshiriqlar, yo‘naltirishlar

Agar o'rganishga qiynalsangiz 🤖 Velmaro AI yordamchingiz sizga yordam beradi 😊

🧠 Savollar bering – Velmaro AI yordam beradi:

Har qanday mavzuda savol

Ingliz tilini o‘rganishda yordam

Shaxsiy reja tuzib berish

Tarjima yoki tushunarsiz matnlar izohi

🤖 Velmaro AI dan ingliz tilida foydalanishingiz mumkin ingliz tilda rivojlanish hamda o'sish sari

🇬🇧 Ingliz tilini o‘rganish uchun foydali
🧠 Siz Velmaro AI yordamida quyidagilarni qilishingiz mumkin:

Matn tarjimasi

So‘z va iboralarni tushuntirish

Inglizcha gap tuzish mashqlari

Speaking va writing odatlarini shakllantirish

✅ Siz so‘ragan mavzuni tushunarli va oddiy izohlab beradi

🤖 Velmaro AI dan /ask buyrug'ini bosib foydalanishingiz mumkin har safar 1 martalik savol bilan 


""")

@router.message(F.text == "Backend")
async def backen(message: Message):
    await message.answer("Kerakli tilni tanlang: ", reply_markup = inline_lang())

@router.callback_query(F.data.startswith("lang_"))
async def tilni_qabul_qil(callback: CallbackQuery):
    code = callback.data.split("_")[1]  # "uz", "ru", "en", "back"

    if code == "uzb":
        await callback.message.answer("Siz o'zbek tilini tanladingiz", reply_markup = uzbreply)
    elif code == "ru":
        await callback.message.answer("Вы выбрали русский язык", reply_markup = rusreply)
    elif code == "eng":
        await callback.message.answer("You choose English", reply_markup = engreply)
    elif code == "back":
        await callback.message.answer("Ortga", reply_markup = web)
    
    await callback.message.edit_reply_markup() 

    await callback.answer()

@router.message(F.text == "🔙 Ortga")
async def ortg(message: Message):
    await message.answer("Ortga", reply_markup = web)



@router.message(F.text == "Python asoslari")
async def pyth(message: Message):
    await message.answer("""Python darslarini 0 dan boshlab o'rganing:\n\nhttps://www.youtube.com/watch?v=ZqFjXM8k-PY&list=PLwsopmzfbOn9Lw5D7a26THpBDgAma1Sus""")

@router.message(F.text == "Django darslari")
async def django(message: Message):
    await message.answer("""Django darslarini professional tarzda o'rganing 0dan o'zingizni website qilishingizgacha:\n\nhttps://www.youtube.com/watch?v=49_C_3kkW6g&list=PLWoHEZ4vq7z5TR9I-TYLnqN0vgdHHrOmS""")

@router.message(F.text == "Django Rest Framework darslari")
async def drf(message: Message):
    await message.answer("""Django rest framework darslarini hamda api larni mukammal urganing:\n\nhttps://www.youtube.com/watch?v=o7SVadHcXjM&list=PLm-TVk1aJmO4gKl0EuQei16B6Wi4tRhP8""")

@router.message(F.text == "Aiogram darslari")
async def aiogram(message: Message):
    await message.answer("""Aiogramda 0dan toki o'zingizni botingizni qilib chiqishgacha:\n\nhttps://www.youtube.com/watch?v=FC2ztmTq10w&list=PLyABYrL3eBgWnQ_qUylmhChB1J6t4B38R""")

@router.message(F.text == "Python Уроки")
async def ur(message: Message):
    await message.answer("""Python с нуля:\n\nhttps://www.youtube.com/watch?v=34Rp6KVGIEM&list=PLDyJYA6aTY1lPWXBPk0gw6gR8fEtPDGKa""")

@router.message(F.text == "Django Уроки")
async def djang(message: Message):
    await message.answer("""Профессионально изучите уроки Django с нуля до создания собственного сайта:\n\nhttps://www.youtube.com/watch?v=L-FyeHQwo4U&list=PLDyJYA6aTY1nZ9fSGcsK4wqeu-xaJksQQ""")

@router.message(F.text == "Django Rest Framework Уроки")
async def drf(message: Message):
    await message.answer("""Изучите руководства и API фреймворка Django REST:\n\nhttps://www.youtube.com/watch?v=i-uvtDKeFgE&list=PLA0M1Bcd0w8xZA3Kl1fYmOH_MfLpiYMRs""")

@router.message(F.text == "Aiogram Уроки")
async def aiogra(message: Message):
    await message.answer("""С нуля до создания собственного бота на Aiogram:\n\nhttps://www.youtube.com/watch?v=i07-M7m13bM&list=PLV0FNhq3XMOJ31X9eBWLIZJ4OVjBwb-KM""")

@router.message(F.text == "🔙 Назад")
async def nazad(message: Message):
    await message.answer("Назад", reply_markup = web)

@router.message(F.text == "Python for beginners")
async def begin(message: Message):
    await message.answer("Python for beginners:\n\nhttps://www.youtube.com/watch?v=K5KVEU3aaeQ")

@router.message(F.text == "Django lessons")
async def less(message: Message):
    await message.answer("Django lessons from scratch to own website:\n\nhttps://www.youtube.com/watch?v=rHux0gMZ3Eg")

@router.message(F.text == "Django Rest Framework lessons")
async def django(message: Message):
    await message.answer("DRF lessons for beginners with API:\n\nhttps://www.youtube.com/watch?v=c708Nf0cHrs")

@router.message(F.text == "Aiogram lessons")
async def aiogram(message: Message):
    await message.answer("Create a your own telegram bot with aiogram library in python:\n\nhttps://www.youtube.com/watch?v=rDG09TlYSwo&list=PLt2KnIqdk1FEm4lmGuxxz9OjiX7HLnYEa")

@router.message(F.text == "🔙 Back")
async def back(message: Message):
    await message.answer("Back", reply_markup = web)

@router.message(F.text == "Frontend")
async def frontd(message: Message):
    await message.answer("Kerakli tilni tanlang: ", reply_markup = inline_front())



def inline_front():
    builder = InlineKeyboardBuilder()
    builder.button(text = "🇺🇿 Uzb", callback_data = "til_ozb")
    builder.button(text = "🇷🇺 Ru", callback_data = "til_rus")
    builder.button(text = "🇺🇸 Eng", callback_data = "til_en")

    builder.button(text = "🔙 Ortga", callback_data = "til_backd")
    
    builder.adjust(3, 1)
    
    return builder.as_markup()

@router.callback_query(F.data.startswith("til_"))
async def tilni_qabul_qil(callback: CallbackQuery):
    code = callback.data.split("_")[1]  # "uz", "ru", "en", "back"

    if code == "ozb":
        await callback.message.answer("Siz o'zbek tilini tanladingiz", reply_markup = front) #uzbekcha tutor quyishim kerak
    elif code == "rus":
        await callback.message.answer("Вы выбрали русский язык", reply_markup = rufront) # berga ruscha
    elif code == "en":
        await callback.message.answer("You chose English", reply_markup = engfront) # inglizcha
    elif code == "backd":
        await callback.message.answer("Ortga", reply_markup = web)
    
    await callback.message.edit_reply_markup() 

    await callback.answer()

@router.message(F.text == "HTML darslari")
async def uzhtml(message: Message):
    await message.answer("HTMl darslarini 0dan o'rganing:\n\nhttps://www.youtube.com/watch?v=9dUhZq9dkHM&list=PLpDyZ4xZcDg_aAzP6pDD1PRsYCSdheveS")

@router.message(F.text == "CSS darslari")
async def uzcss(message: Message):
    await message.answer("CSS darslarini hamda stylelarni mukammal o'rganish:\n\nhttps://www.youtube.com/watch?v=KPPhQ0F-SDY&list=PLpDyZ4xZcDg_gyII__1jtnE2FEgqpfJU8")

@router.message(F.text == "JavaScript darslari")
async def uzjava(message: Message):
    await message.answer("JavaScript dasrlarini hamda sayt qilishni mukammal o'rganish:\n\nhttps://www.youtube.com/watch?v=q8yclECd9CY&list=PLpDyZ4xZcDg8fRiY6xgsQcDiMjNYJhNjE")

@router.message(F.text == "HTML Уроки")
async def htmlru(message: Message):
    await message.answer("Изучите уроки HTML с нуля:\n\nhttps://www.youtube.com/watch?v=_R5a-Kc0pRc&list=PLDyJYA6aTY1nlkG0gBj96XDmDSC4Fy1TO")

@router.message(F.text == "CSS Уроки")
async def cssru(message: Message):
    await message.answer("Изучите уроки и стили CSS:\n\nhttps://www.youtube.com/watch?v=hft4XYApT44&list=PLDyJYA6aTY1meZ3d08sRILB46OJ-wojF2")

@router.message(F.text == "JavaScript Уроки")
async def javaru(message: Message):
    await message.answer("Подробно изучите учебные пособия по JavaScript и создание веб-сайтов:\n\nhttps://www.youtube.com/watch?v=fHl7UyRjOf0&list=PLDyJYA6aTY1kJIwbYHzGOuvSMNTfqksmk")

@router.message(F.text == "HTML for beginners")
async def htmleng(message: Message):
    await message.answer("Learn HTML from zero:\n\nhttps://www.youtube.com/watch?v=HD13eq_Pmp8")

@router.message(F.text == "CSS for beginners")
async def csseng(message: Message):
    await message.answer("Learn CSS as well style:\n\nhttps://www.youtube.com/watch?v=wRNinF7YQqQ")

@router.message(F.text == "JavaScript for beginners")
async def javaeng(message: Message):
    await message.answer("Deep learning JavaScript and learn create website:\n\nhttps://www.youtube.com/watch?v=EerdGm-ehJQ")

# def balans_pay():
#     builder = InlineKeyboardBuilder()
#     builder.button(text = "➕ Balansni to'ldirish", callback_data="pul_balans")

#     return builder.as_markup()


# @router.callback_query(F.data.startswith("pul_"))
# async def balanspro(callback: CallbackQuery):
#     code = callback.data.split("_")[1]
#     if code == "pul_balans":
#         await callback.message.answer("Balansni to'ldiring: ", url = "https://t.me/velmaro")

#     await callback.message.edit_reply_markup()
#     await callback.answer()


@router.message(F.text == "Boost kurs")
async def boost(message: Message):
    user_id = message.from_user.id
    text = f"""
    👤 {user_id}\n💰 Hisobingiz 0 so'm
"""
    await message.answer(text, reply_markup = balans)

