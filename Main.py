import json
import os
from datetime import date, datetime, timedelta

FAYL_NOMI = "kitoblar.json"


class OqishSessiyasi:
    """Bir kunda o'qilgan sahifalar haqidagi ma'lumot."""

    def __init__(self, sana, sahifalar):
        self.sana = sana
        self.sahifalar = sahifalar

    def to_dict(self):
        return {
            "sana": self.sana,
            "sahifalar": self.sahifalar
        }


class Kitob:
    """Kitob va uning o'qilish jarayonini boshqaradi."""

    def __init__(self, nomi, muallif, jami_sahifa,
                 oqilgan_sahifa=0, sessiyalar=None):
        self.nomi = nomi
        self.muallif = muallif
        self.jami_sahifa = jami_sahifa
        self.oqilgan_sahifa = oqilgan_sahifa
        self.sessiyalar = sessiyalar if sessiyalar is not None else []

    def sessiya_qoshish(self, sahifalar):
        if sahifalar <= 0:
            print("Sahifalar soni 0 dan katta bo'lishi kerak.")
            return

        qolgan = self.jami_sahifa - self.oqilgan_sahifa
        if sahifalar > qolgan:
            print(f"Bu kitobda faqat {qolgan} sahifa qolgan.")
            return

        bugun = date.today().isoformat()
        self.sessiyalar.append(OqishSessiyasi(bugun, sahifalar))
        self.oqilgan_sahifa += sahifalar
        print("O'qish sessiyasi saqlandi!")

    def kunlik_hisobot(self, sana=None):
        if sana is None:
            sana = date.today().isoformat()

        jami = 0
        for sessiya in self.sessiyalar:
            if sessiya.sana == sana:
                jami += sessiya.sahifalar
        return jami

    def tugatish_sanasi(self):
        qolgan = self.jami_sahifa - self.oqilgan_sahifa

        if qolgan <= 0:
            return "Kitob tugatilgan!"

        if not self.sessiyalar:
            return "Taxmin qilish uchun hali o'qish ma'lumoti yo'q."

        sanalar = [datetime.strptime(s.sana, "%Y-%m-%d").date()
                   for s in self.sessiyalar]
        birinchi_kun = min(sanalar)
        bugun = date.today()
        kunlar = max((bugun - birinchi_kun).days + 1, 1)

        jami_oqilgan = sum(s.sahifalar for s in self.sessiyalar)
        kunlik_ortacha = jami_oqilgan / kunlar

        if kunlik_ortacha <= 0:
            return "O'rtacha tezlikni hisoblab bo'lmadi."

        kerakli_kun = (qolgan + kunlik_ortacha - 1) // kunlik_ortacha
        taxminiy_sana = bugun + timedelta(days=int(kerakli_kun))
        return taxminiy_sana.strftime("%d.%m.%Y")

    def to_dict(self):
        return {
            "nomi": self.nomi,
            "muallif": self.muallif,
            "jami_sahifa": self.jami_sahifa,
            "oqilgan_sahifa": self.oqilgan_sahifa,
            "sessiyalar": [s.to_dict() for s in self.sessiyalar]
        }

    @staticmethod
    def from_dict(data):
        sessiyalar = [
            OqishSessiyasi(s["sana"], s["sahifalar"])
            for s in data.get("sessiyalar", [])
        ]
        return Kitob(
            data["nomi"],
            data["muallif"],
            data["jami_sahifa"],
            data.get("oqilgan_sahifa", 0),
            sessiyalar
        )


def fayldan_yuklash():
    if not os.path.exists(FAYL_NOMI):
        return []

    try:
        with open(FAYL_NOMI, "r", encoding="utf-8") as fayl:
            malumot = json.load(fayl)
        return [Kitob.from_dict(item) for item in malumot]
    except (json.JSONDecodeError, KeyError, TypeError):
        print("Fayldagi ma'lumotni o'qishda xatolik. Yangi ro'yxat ochildi.")
        return []


def faylga_saqlash(kitoblar):
    with open(FAYL_NOMI, "w", encoding="utf-8") as fayl:
        json.dump(
            [kitob.to_dict() for kitob in kitoblar],
            fayl,
            ensure_ascii=False,
            indent=4
        )


def kitoblarni_korsatish(kitoblar):
    if not kitoblar:
        print("Hozircha kitoblar mavjud emas.")
        return

    for index, kitob in enumerate(kitoblar, start=1):
        print(
            f"{index}. {kitob.nomi} — {kitob.muallif} | "
            f"{kitob.oqilgan_sahifa}/{kitob.jami_sahifa} sahifa"
        )


def butun_son_olish(matn):
    try:
        return int(input(matn))
    except ValueError:
        print("Iltimos, butun son kiriting.")
        return None


def main():
    kitoblar = fayldan_yuklash()

    while True:
        print("\n===== KITOB O'QISH KUNDALIGI =====")
        print("1. Kitob qo'shish")
        print("2. Kitoblar ro'yxati")
        print("3. O'qish sessiyasini kiritish")
        print("4. Bugungi o'qilgan sahifalarni ko'rish")
        print("5. Kitobni tugatish sanasini taxmin qilish")
        print("0. Chiqish")

        tanlov = input("Tanlang: ").strip()

        if tanlov == "1":
            nomi = input("Kitob nomi: ").strip()
            muallif = input("Muallif: ").strip()
            jami = butun_son_olish("Kitob jami nechta sahifa? ")

            if not nomi or not muallif:
                print("Kitob nomi va muallifini kiriting.")
            elif jami is None or jami <= 0:
                print("Sahifalar soni musbat bo'lishi kerak.")
            else:
                kitoblar.append(Kitob(nomi, muallif, jami))
                faylga_saqlash(kitoblar)
                print("Kitob muvaffaqiyatli qo'shildi!")

        elif tanlov == "2":
            kitoblarni_korsatish(kitoblar)

        elif tanlov == "3":
            kitoblarni_korsatish(kitoblar)
            if kitoblar:
                raqam = butun_son_olish("Kitob raqamini kiriting: ")
                if raqam is not None and 1 <= raqam <= len(kitoblar):
                    sahifalar = butun_son_olish("Bugun nechta sahifa o'qidingiz? ")
                    if sahifalar is not None:
                        kitoblar[raqam - 1].sessiya_qoshish(sahifalar)
                        faylga_saqlash(kitoblar)
                else:
                    print("Noto'g'ri kitob raqami.")

        elif tanlov == "4":
            kitoblarni_korsatish(kitoblar)
            if kitoblar:
                raqam = butun_son_olish("Kitob raqamini kiriting: ")
                if raqam is not None and 1 <= raqam <= len(kitoblar):
                    jami = kitoblar[raqam - 1].kunlik_hisobot()
                    print(f"Bugun o'qilgan sahifalar: {jami}")
                else:
                    print("Noto'g'ri kitob raqami.")

        elif tanlov == "5":
            kitoblarni_korsatish(kitoblar)
            if kitoblar:
                raqam = butun_son_olish("Kitob raqamini kiriting: ")
                if raqam is not None and 1 <= raqam <= len(kitoblar):
                    sana = kitoblar[raqam - 1].tugatish_sanasi()
                    print(f"Taxminiy tugatish sanasi: {sana}")
                else:
                    print("Noto'g'ri kitob raqami.")

        elif tanlov == "0":
            faylga_saqlash(kitoblar)
            print("Ma'lumotlar saqlandi. Dastur yakunlandi!")
            break

        else:
            print("Noto'g'ri tanlov. Qaytadan urinib ko'ring.")


if __name__ == "__main__":
    main() 
