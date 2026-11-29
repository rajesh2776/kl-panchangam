#!/usr/bin/env python3
"""Precompute KL Thirukanitha Panchangam data for the app.
Same engine as gen.py (Swiss Ephemeris, Lahiri, Kuala Lumpur, Hindu sunrise).
Usage: python3 precompute.py START END OUTFILE   (dates YYYY-MM-DD, inclusive)
Writes one JSON object: {"YYYY-MM-DD": {"D":..., "PL":..., "M":...}, ...}
"""
import sys, json, datetime as dt
import swisseph as swe

LAT, LON, TZ = 3.1390, 101.6869, 8
swe.set_sid_mode(swe.SIDM_LAHIRI)
FL = swe.FLG_SWIEPH | swe.FLG_SIDEREAL

def lon(p, jd): return swe.calc_ut(jd, p, FL)[0][0]
def sun(jd): return lon(swe.SUN, jd)
def moon(jd): return lon(swe.MOON, jd)
def tithi_v(jd): return ((moon(jd) - sun(jd)) % 360) / 12
def nak_v(jd): return moon(jd) / (360 / 27)
def yoga_v(jd): return ((moon(jd) + sun(jd)) % 360) / (360 / 27)
def kar_v(jd): return ((moon(jd) - sun(jd)) % 360) / 6
def pada_v(jd): return moon(jd) / (360 / 108)

def rise(jd0, flag, body=swe.SUN, hindu=True):
    f = flag | (swe.BIT_HINDU_RISING if hindu else 0)
    return swe.rise_trans(jd0, body, f, (LON, LAT, 0))[1][0]

def end_time(f, jd, n):
    cur = int(f(jd)); target = cur + 1
    def g(t):
        v = f(t)
        if v < cur - 1: v += n
        return v
    a, b = jd, jd + 1.6
    for _ in range(60):
        m = (a + b) / 2
        if g(m) >= target: b = m
        else: a = m
    return cur % n, b

def segs(f, n, start, stop):
    out, t = [], start
    while t < stop:
        i, e = end_time(f, t + 1e-6, n)
        out.append((i, t, e)); t = e
    return out

ms = lambda j: round((j - 2440587.5) * 86400000)

def compute(day):
    j0 = swe.julday(day.year, day.month, day.day, 0 - TZ)
    sr = rise(j0, swe.CALC_RISE); ss = rise(sr, swe.CALC_SET); sr2 = rise(ss, swe.CALC_RISE)
    D = dict(sunrise=ms(sr), sunset=ms(ss), next=ms(sr2))
    for k, f, n in [("tithi", tithi_v, 30), ("nak", nak_v, 27), ("yoga", yoga_v, 27), ("karana", kar_v, 60), ("pada", pada_v, 108)]:
        D[k] = [dict(i=i, s=ms(s), e=ms(e)) for i, s, e in segs(f, n, sr, sr2)]
        D[k + "Frac"] = round(f(sr) % 1, 4)
    PL = []
    for nm, p in [("Sun", swe.SUN), ("Moon", swe.MOON), ("Mars", swe.MARS), ("Mercury", swe.MERCURY), ("Jupiter", swe.JUPITER),
                  ("Venus", swe.VENUS), ("Saturn", swe.SATURN), ("Rahu", swe.TRUE_NODE)]:
        r = swe.calc_ut(sr, p, FL | swe.FLG_SPEED)[0]
        PL.append(dict(n=nm, lon=round(r[0], 4), retro=bool(r[3] < 0 and nm != "Rahu")))
    PL.append(dict(n="Ketu", lon=round((PL[-1]["lon"] + 180) % 360, 4), retro=False))
    asc = swe.houses_ex(sr, LAT, LON, b'P', swe.FLG_SIDEREAL)[1][0]
    PL.insert(0, dict(n="Lagna", lon=round(asc, 4), retro=False))
    return D, PL

YEARS_EN = "Prabhava Vibhava Shukla Pramodoota Prajothpatti Angirasa Shrimukha Bhava Yuva Dhatru Ishvara Vehudhanya Pramathi Vikrama Vishu Chitrabhanu Subhanu Tharana Parthiba Viya Sarvajith Sarvadhari Virodhi Vikruthi Kara Nandhana Vijaya Jaya Manmatha Dhunmukhi Hevilambi Vilambi Vikari Sarvari Plava Subakruth Sobakruth Krodhi Visuvavasu Parabhava Plavanga Keelaka Saumya Sadharana Virodhikruth Paridhabi Pramadhicha Anandha Rakshasa Nala Pingala Kalayukthi Siddharthi Raudhri Dhunmathi Dhundubhi Rudhrodhgari Raktakshi Krodhana Akshaya".split()
YEARS_TA = "பிரபவ விபவ சுக்ல பிரமோதூத பிரசோற்பத்தி ஆங்கீரச ஸ்ரீமுக பவ யுவ தாது ஈஸ்வர வெகுதானிய பிரமாதி விக்கிரம விஷு சித்திரபானு சுபானு தாரண பார்த்திப விய சர்வஜித் சர்வதாரி விரோதி விக்ருதி கர நந்தன விஜய ஜய மன்மத துன்முகி ஹேவிளம்பி விளம்பி விகாரி சார்வரி பிலவ சுபகிருது சோபகிருது குரோதி விசுவாவசு பராபவ பிலவங்க கீலக சௌமிய சாதாரண விரோதகிருது பரிதாபி பிரமாதீச ஆனந்த ராட்சச நள பிங்கள காளயுக்தி சித்தார்த்தி ரௌத்திரி துன்மதி துந்துபி ருத்ரோத்காரி ரக்தாட்சி குரோதன அட்சய".split()
MON_EN = "Chithirai Vaikasi Aani Aadi Aavani Purattasi Aippasi Karthigai Margazhi Thai Maasi Panguni".split()
MON_TA = "சித்திரை வைகாசி ஆனி ஆடி ஆவணி புரட்டாசி ஐப்பசி கார்த்திகை மார்கழி தை மாசி பங்குனி".split()
GMON_EN = "January February March April May June July August September October November December".split()
GMON_TA = "ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்".split()
WD_EN = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
VARA = ["Bhanu", "Soma", "Mangala", "Budha", "Guru", "Shukra", "Sani"]
WD_TA = ["ஞாயிற்றுக்கிழமை", "திங்கட்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை", "வெள்ளிக்கிழமை", "சனிக்கிழமை"]
RAHU = [8, 2, 7, 5, 6, 4, 3]; YAMA = [5, 4, 3, 2, 1, 7, 6]; GULI = [7, 6, 5, 4, 3, 2, 1]

_ss_cache = {}
def sign_at_sunset(day):
    if day not in _ss_cache:
        j0 = swe.julday(day.year, day.month, day.day, 0 - TZ)
        ss = rise(rise(j0, swe.CALC_RISE), swe.CALC_SET)
        _ss_cache[day] = int(sun(ss) // 30)
    return _ss_cache[day]

def tamil_date(day):
    s = sign_at_sunset(day); f = day
    while sign_at_sunset(f - dt.timedelta(days=1)) == s: f -= dt.timedelta(days=1)
    n = (day - f).days + 1
    base = day.year - 1 if (s in (9, 10, 11) or (s == 8 and day.month == 1)) else day.year
    yi = (base - 1987) % 60
    return s, n, yi

def meta(day, D):
    wd = (day.weekday() + 1) % 7
    s, n, yi = tamil_date(day)
    wax = D["tithi"][0]["i"] < 15
    return dict(dd=day.day, wd=wd, kal=[RAHU[wd] - 1, YAMA[wd] - 1, GULI[wd] - 1],
        en=dict(brand="Thirukanitha Panchangam · Kuala Lumpur",
                hdate=f"{WD_EN[wd]}, {day.day} {GMON_EN[day.month-1]} {day.year}",
                sub=f"{YEARS_EN[yi]} year · {MON_EN[s]} {n} · " + ("Waxing fortnight (Shukla Paksha)" if wax else "Waning fortnight (Krishna Paksha)"),
                dayTitle=f"Day · {WD_EN[wd]} ({VARA[wd]} Vara)", longDate=f"{day.day} {GMON_EN[day.month-1]} {day.year}"),
        ta=dict(brand="திருக்கணிதப் பஞ்சாங்கம் · கோலாலம்பூர்",
                hdate=f"{WD_TA[wd]}, {day.day} {GMON_TA[day.month-1]} {day.year}",
                sub=f"{YEARS_TA[yi]} வருடம் · {MON_TA[s]} {n} · " + ("வளர்பிறை" if wax else "தேய்பிறை"),
                dayTitle=f"வாரம் · {WD_TA[wd]}", longDate=f"{day.day} {GMON_TA[day.month-1]} {day.year}"))

def main():
    a, b, out = dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]), sys.argv[3]
    res, d = {}, a
    while d <= b:
        D, PL = compute(d)
        res[d.isoformat()] = dict(D=D, PL=PL, M=meta(d, D))
        d += dt.timedelta(days=1)
    with open(out, "w") as fh:
        json.dump(res, fh, ensure_ascii=False, separators=(",", ":"))
    print(len(res), "days ->", out)

if __name__ == "__main__":
    main()
