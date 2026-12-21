import json
import os 
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, TypeHandler
from datetime import datetime, time, timezone, timedelta
from telegram import Update 

WIB = timezone(timedelta(hours=7))

TOKEN = "9109238937:AAGbi3XoctpXIjoKiln01BHhNSn_KhixzYA"
FILE_TUGAS = "tugas.json"

JADWAL = [
    "Senin: Pengantar Informatika | 2 SKS | 10.15",
    "Selasa: Kalkulus | 2 SKS | 10.15, Bahasa Inggris | 2 SKS | 12.30",
    "Rabu: Dasar-dasar Pemrograman | 4 SKS | 08.15",
    "Kamis: Fiqih | 3 SKS | 10.15, Hadist | 3 SKS | 14.30" ,
    "Jumat: Akidah Akhlak | 2 SKS | 08.15",
    "Sabtu: Tidak Ada Kuliah",
    "Minggu: Tidak Ada Kuliah",
]

def muat_tugas():
    if os.path.exists(FILE_TUGAS):
        with open(FILE_TUGAS, "r",  encoding="utf-8") as f:
            return json.load(f)
    return[]

def simpan_tugas():
    with open(FILE_TUGAS, "w", encoding="utf-8") as f:
        json.dump(daftar_tugas, f, ensure_ascii=False)

daftar_tugas = muat_tugas()

# perintah /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nama_job = str(update.effective_chat.id)
    for job in context.job_queue.get_jobs_by_name(nama_job):
        job.schedule_removal()
    context.job_queue.run_daily(
        kirim_jadwal, time(6, 30, tzinfo=WIB),
        chat_id=update.effective_chat.id, name=nama_job
    )

    await update.message.reply_text(
        "Halo! Saya Bot asisten Kuliah, salam kenal .\n"
        "Jadwal dikirim otomatis tiap jam 06.30.\n.\n"
        "/jadwal - jadwal hari ini\n" 
        "/tugas - lihat daftar tugas\n" 
        "/tambah -<tugas> - tambah tugas\n" 
        "/hapus - <no> - hapus tugas\n" 
    )

#perintah /jadwal
async def jadwal(update, context):
    hari_ini = datetime.now().weekday()
    await update.message.reply_text(JADWAL[hari_ini])

#perintah tugas
async def tugas(update, context):
    if len(daftar_tugas) == 0:
        await update.message.reply_text("Belum ada tugas mas.")
        return

    teks = "Daftar tugas:\n"
    nomor = 1
    for t in daftar_tugas:
        teks += f"{nomor}. {t}\n"
        nomor += 1
    await update.message.reply_text(teks)

#perintah tambah
async def tambah(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /tambah Makalah Pancasila")
        return

    daftar_tugas.append(" ". join(context.args))    
    simpan_tugas()
    await update.message.reply_text("Tugas berhasil Ditambahkan.")

#perintah hapus
async def hapus(update, context):
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Contoh nya gini mas :/hapus 1")
        return

    nomor = int(context.args[0])
    if nomor < 1 or nomor > len(daftar_tugas):
        await update.message.reply_text("Nomor Tugas Tidak Ada Mas.")
        return

    dihapus = daftar_tugas.pop(nomor -1)
    simpan_tugas()
    await update.message.reply_text(f"Dihapus: {dihapus}")

async def catat(update, context):
    if update.message:
        nama = update.effective_user.first_name
        print(f"[{datetime.now():%H:%M:%S}] {nama}: {update.message.text}")

# kirim jadwal otomatis
async def kirim_jadwal(context):
    hari_ini = datetime.now(WIB).weekday()
    await context.bot.send_message(context.job.chat_id, "Jadwal hari ini:\n" + JADWAL[hari_ini])

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("jadwal", jadwal))
app.add_handler(CommandHandler("tugas", tugas))
app.add_handler(CommandHandler("tambah", tambah))
app.add_handler(CommandHandler("hapus", hapus))
app.add_handler(TypeHandler(Update, catat), group=-1)

print("Bot Berjalan.......")
app.run_polling()






    