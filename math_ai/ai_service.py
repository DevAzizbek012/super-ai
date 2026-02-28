import google.generativeai as genai
import os
import sqlite3
import hashlib
from dotenv import load_dotenv

load_dotenv()

# API kalitini sozlash
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# Kesh uchun ma'lumotlar bazasi
CACHE_DB = os.path.join(os.path.dirname(__file__), "math_ai_cache.db")

def init_cache():
    try:
        conn = sqlite3.connect(CACHE_DB)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS problem_cache (
                hash TEXT PRIMARY KEY,
                problem_text TEXT,
                category TEXT,
                lang TEXT,
                solution TEXT
            )
        ''')
        conn.commit()
    except Exception as e:
        print(f"Cache init error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def get_cached_solution(problem_text, category, lang):
    if not problem_text: return None
    hash_key = hashlib.md5(f"{problem_text}_{category}_{lang}".encode()).hexdigest()
    try:
        conn = sqlite3.connect(CACHE_DB)
        cursor = conn.cursor()
        cursor.execute("SELECT solution FROM problem_cache WHERE hash = ?", (hash_key,))
        result = cursor.fetchone()
        return result[0] if result else None
    except Exception as e:
        print(f"Cache get error: {e}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()

def save_to_cache(problem_text, category, lang, solution):
    if not problem_text or not solution: return
    hash_key = hashlib.md5(f"{problem_text}_{category}_{lang}".encode()).hexdigest()
    try:
        conn = sqlite3.connect(CACHE_DB)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO problem_cache (hash, problem_text, category, lang, solution) VALUES (?, ?, ?, ?, ?)",
                       (hash_key, problem_text, category, lang, solution))
        conn.commit()
    except Exception as e:
        print(f"Cache save error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

# Keshni ishga tushirish
init_cache()

def get_ai_response(problem_text, category='math', lang='uz', image_data=None, audio_data=None):
    """
    Foydalanuvchi yuborgan so'rovni (Math, English, Coding) Gemini AI yordamida qayta ishlaydi.
    """
    # Matnli savollarni keshdan tekshiramiz
    if problem_text and not image_data and not audio_data:
        cached = get_cached_solution(problem_text, category, lang)
        if cached:
            return cached

    # Tizimda mavjud bo'lgan eng yaxshi va barqaror modellar ro'yxati
    models_to_try = [
        'models/gemini-2.0-flash',
        'models/gemini-flash-latest',
        'models/gemini-pro-latest',
        'models/gemini-2.5-flash',
        'models/gemini-2.0-flash-lite'
    ]
    
    # Kategoriya bo'yicha tizim promptlari
    category_prompts = {
        'math': {
            'uz': "Matematik masalani FAQAT quyidagi formatda yechib ber:\n1-javob: [Faqat yakuniy javob va qisqa yechim]\n2-tushuntirish: [Yechimning qisqa va londa izohi]\nBoshqa hech qanday gap qo'shma. Formulalarni LaTeX ($...$) formatida yoz.",
            'en': "Solve the math problem ONLY in the following format:\n1-answer: [Final answer and short solution only]\n2-explanation: [Short and concise explanation of the solution]\nDo not add any other words. Use LaTeX ($...$) for formulas.",
            'ru': "Реши математическую задачу ТОЛЬКО в следующем формате:\n1-ответ: [Только окончательный ответ и краткое решение]\n2-объяснение: [Краткое и лаконичное объяснение решения]\nНе добавляй никаких других слов. Используй LaTeX ($...$) для формул."
        },
        'english': {
            'uz': "Ingliz tili bo'yicha so'rovni FAQAT quyidagi formatda bajar:\n1-javob: [To'g'ridan-to'g'ri javob, tarjima yoki to'g'irlangan matn]\n2-tushuntirish: [Qoida yoki xatolikka qisqa izoh]\nOrtiqcha gap yozma.",
            'en': "Process the English language request ONLY in the following format:\n1-answer: [Direct answer, translation, or corrected text]\n2-explanation: [Short explanation of the rule or mistake]\nDo not write extra sentences.",
            'ru': "Выполни запрос по английскому языку ТОЛЬКО в следующем формате:\n1-ответ: [Прямой ответ, перевод или исправленный текст]\n2-объяснение: [Краткое объяснение правила или ошибки]\nНе пиши лишних предложений."
        },
        'coding': {
            'uz': "Dasturlash bo'yicha yordam ber. Kod yoz, xatolarni tushuntir yoki algoritmlarni optimallashtir. Kodlarni Markdown bloklarida yoz. Tushuntirishlarni qisqa va aniq qil.",
            'en': "Provide help with programming. Write code, explain bugs, or optimize algorithms. Write code snippets in Markdown blocks. Keep explanations concise and clear.",
            'ru': "Помоги с программированием. Напиши код, объясни ошибки или оптимизируй алгоритмы. Пиши код в блоках Markdown. Делай объяснения краткими и четкими."
        },
        'art': {
            'uz': "San'at, dizayn, ranglar va vizual kompozitsiya bo'yicha yordam ber. Savollarga ilhomlantiruvchi va aniq javob qaytar.",
            'en': "Provide help regarding art, design, colors, and visual composition. Give clear and inspiring answers.",
            'ru': "Помоги с искусством, дизайном, цветами и визуальной композицией. Давай четкие и вдохновляющие ответы."
        },
        'chat': {
            'uz': "Foydalanuvchi bilan erkin mavzularda do'stona va foydali suhbat qur. Uning savollariga aniq va hurmat bilan javob ber.",
            'en': "Engage in friendly and helpful conversation on any topic. Answer the user's questions clearly and respectfully.",
            'ru': "Веди дружескую и полезную беседу на любые темы. Отвечай на вопросы пользователя четко и с уважением."
        }
    }
    
    system_prompt = category_prompts.get(category, category_prompts['math']).get(lang, category_prompts['math']['uz'])
    content_parts = [system_prompt]
    
    if problem_text:
        content_parts.append(f"So'rov: {problem_text}")
    if image_data:
        content_parts.append({'mime_type': 'image/jpeg', 'data': image_data})
        content_parts.append("Rasmdagi ma'lumotni tahlil qil va javob ber.")
    if audio_data:
        content_parts.append({'mime_type': 'audio/wav', 'data': audio_data})
        content_parts.append("Ovozdagi so'rovni tahlil qil va javob ber.")

    last_error = ""
    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(content_parts)
            if response and response.text:
                solution = response.text
                if problem_text and not image_data and not audio_data:
                    save_to_cache(problem_text, category, lang, solution)
                return solution
        except Exception as e:
            last_error = str(e)
            print(f"Model {model_name} xatolik berdi: {last_error}")
            continue

    if "429" in last_error or "quota" in last_error.lower():
        return "Limit tugadi. Iltimos birozdan so'ng harakat qiling."
    
    return f"Xatolik: {last_error}"
