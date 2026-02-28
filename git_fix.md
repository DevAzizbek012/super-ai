# Gitni to'g'irlash bo'yicha qo'llanma

Sizning kompyuteringizda Git o'rnatilgan ekan, lekin u tizimning "PATH" (yo'llar) ro'yxatiga qo'shilmagan. Shuning uchun terminal uni tanimayapti.

## Qanday qilib to'g'irlash mumkin?

### Variant 1: "PATH"ga qo'shish (Eng yaxshi yo'l)
1. **Windows qidiruviga** (Poisk) yozing: `Environment Variables` (Opredelenie peremennix sredi).
2. **"Edit the system environment variables"** bandini tanlang.
3. Ochilgan oynada **"Environment Variables..."** tugmasini bosing.
4. **"System variables"** qismidan `Path` degan qatorni toping va **"Edit..."** tugmasini bosing.
5. **"New"** (Sozdat) tugmasini bosing va quyidagi manzilni yozing:
   `C:\Program Files\Git\bin`
6. Barcha oynalarni "OK" qilib yoping.
7. **Eng muhimi:** Terminalni (VS Code yoki PowerShell) yopib, qaytadan oching.

### Variant 2: To'liq manzildan foydalanish
Agar hoziroq ishlatmoqchi bo'lsangiz, buyruqni mana bunday yozishingiz mumkin:
`"C:\Program Files\Git\bin\git.exe" init`

---

Endi har doim `git` deb ishlatishingiz uchun **Variant 1**ni bajarishingizni maslahat beraman. Qilib bo'lgandan so'ng `git --version` yozib tekshiring.
