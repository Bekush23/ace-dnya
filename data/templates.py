"""Шаблоны заданий: ключ -> (раздел, русский текст, английский текст).
Правишь формулировку - правь только здесь: id задания привязан к ключу, а не к тексту.
Разделы: t команда, c страна, g общее, n ник, m напарник. Формы стран лежат в LAND."""
TPL = {
 # мейджоры
 "major_team":     ("t", "Назови игрока, который выступал на мейджоре за {team}", "Name a player who attended a Major with {team}"),
 "major_land":     ("c", "Назови игрока {from}, который выступал на мейджоре", "Name a player from {from} who attended a Major"),
 "major_win":      ("g", "Назови игрока, который выигрывал мейджор", "Name a player who won a Major"),
 "major_win2":     ("g", "Назови игрока, который выигрывал мейджор минимум дважды", "Name a player who won at least two Majors"),
 "major_lostfin":  ("g", "Назови игрока, который проигрывал финал мейджора", "Name a player who lost a Major final"),
 "major_fin_nowin":("g", "Назови игрока, который играл в финале мейджора, но ни одного не выиграл", "Name a player who played in a Major final but never won one"),
 "major_semi_nofin":("g","Назови игрока, который доходил до полуфинала мейджора, но никогда не играл в финале", "Name a player who made a Major semifinal but never a final"),
 "major_mvp":      ("g", "Назови игрока, который получал медаль MVP мейджора", "Name a player who was MVP of a Major"),
 "major_win_nomvp":("g", "Назови игрока, который выиграл мейджор, но не получал MVP мейджора", "Name a player who won a Major but was never MVP of one"),
 "major_win_cs2":  ("g", "Назови игрока, который выигрывал мейджор по CS2", "Name a player who won a CS2 Major"),
 "major_win_years":("g", "Назови игрока, который выигрывал мейджор в {years} годах", "Name a player who won a Major in {years}"),
 "major_win_cis":  ("g", "Назови победителя мейджора из СНГ (Россия, Украина, Казахстан)", "Name a Major winner from the CIS (Russia, Ukraine, Kazakhstan)"),
 "major_win_nord": ("g", "Назови победителя мейджора из Дании или Швеции", "Name a Major winner from Denmark or Sweden"),
 "major_win_amer": ("g", "Назови победителя мейджора из Северной или Южной Америки", "Name a Major winner from North or South America"),
 "major_semi_land":("g", "Назови {who}, который доходил до полуфинала мейджора", "Name {a_adj} player who made a Major semifinal"),
 "major_count":    ("g", "Назови игрока, который сыграл минимум на {n_loc} мейджорах", "Name a player who played at {n} or more Majors"),
 "major_teams":    ("g", "Назови игрока, который выступал на мейджорах за {n_teams} или больше", "Name a player who attended Majors with {n} or more different teams"),
 "major_nosemi":   ("g", "Назови игрока, который сыграл минимум на пяти мейджорах и ни разу не дошёл до полуфинала", "Name a player who played at five or more Majors and never made a semifinal"),
 "major_first":    ("g", "Назови игрока, который играл на самом первом мейджоре, DreamHack Winter 2013", "Name a player who played at the very first Major, DreamHack Winter 2013"),
 "major_eras":     ("g", "Назови игрока, который играл на мейджоре и в 2015 году или раньше, и в 2021 году или позже", "Name a player who played at a Major by 2015 and at another in 2021 or later"),
 "major_year":     ("g", "Назови игрока, который играл на мейджоре в {year} году", "Name a player who played at a Major in {year}"),
 "major_debut":    ("g", "Назови игрока, который впервые сыграл на мейджоре в {year} году", "Name a player who made their Major debut in {year}"),
 "major_once":     ("g", "Назови игрока, который сыграл только на одном мейджоре", "Name a player who has played at exactly one Major"),
 "s_land":         ("c", "Назови {who}, который играл на S-tier турнире", "Name {a_adj} player who competed at an S-tier event"),
 "major_event":    ("g", "Назови игрока, который играл на {event}", "Name a player who played at {event}"),
 "major_ua_notnavi":("g","Назови украинца, который играл на мейджоре не за NAVI", "Name a Ukrainian player who attended a Major with a team other than NAVI"),
 "major_dk_notast":("g", "Назови датчанина, который играл на мейджоре, но никогда за Astralis", "Name a Danish player who attended a Major, but never with Astralis"),
 "major_se_not":   ("g", "Назови шведа, который играл на мейджоре, но не за fnatic и не за NIP", "Name a Swedish player who attended a Major, but never with fnatic or NIP"),
 "major_g2_notfr": ("g", "Назови игрока G2 на мейджоре, но не француза", "Name a player who attended a Major with G2 but isn't French"),
 "major_digit":    ("n", "Назови участника мейджора, у которого в нике есть цифра", "Name a Major player with a digit in their nickname"),
 "major_short":    ("n", "Назови участника мейджора с ником из трёх символов или короче", "Name a Major player whose nickname is three characters or shorter"),
 "major_long":     ("n", "Назови участника мейджора с ником из девяти символов или длиннее", "Name a Major player whose nickname is nine characters or longer"),
 "major_letter":   ("n", "Назови участника мейджора, чей ник начинается на букву {letter}", "Name a Major player whose nickname starts with {letter}"),
 "major_win_digit":("n", "Назови победителя мейджора, у которого в нике есть цифра", "Name a Major winner with a digit in their nickname"),
 "major_mate":     ("m", "Назови игрока, который был на мейджоре в одной команде с {nick}", "Name a player who was {nick}'s teammate at a Major"),
 # вся карьера
 "team":           ("t", "Назови игрока, который играл за {team} в CS:GO или CS2", "Name a player who played for {team} in CS:GO or CS2"),
 "team_notland":   ("c", "Назови игрока {team} в CS:GO или CS2, но не {who}", "Name a player who played for {team} in CS:GO or CS2 but isn't {adj}"),
 "land_team":      ("c", "Назови {who}, который играл за {team} в CS:GO или CS2", "Name {a_adj} player who played for {team} in CS:GO or CS2"),
 "two_teams":      ("g", "Назови игрока, который играл и за {team}, и за {team2}", "Name a player who played for both {team} and {team2}"),
 "mate":           ("m", "Назови игрока, который был в одной команде с {nick} в CS:GO или CS2", "Name a player who was {nick}'s teammate in CS:GO or CS2"),
 "awp_land":       ("c", "Назови снайпера: {who}", "Name {a_adj} AWPer"),
 "igl_land":       ("c", "Назови капитана: {who}", "Name {a_adj} IGL"),
 "awp_win":        ("g", "Назови снайпера, который выигрывал S-tier турнир", "Name an AWPer who won an S-tier event"),
 "igl_win":        ("g", "Назови капитана, который выигрывал S-tier турнир", "Name an IGL who won an S-tier event"),
 "awp_igl":        ("g", "Назови игрока, который бывал и снайпером, и капитаном", "Name a player who has been both an AWPer and an IGL"),
 "s_win":          ("g", "Назови игрока, который выигрывал S-tier турнир", "Name a player who won an S-tier event"),
 "s_win_n":        ("g", "Назови игрока, который выиграл минимум {n} S-tier турниров", "Name a player who won at least {n} S-tier events"),
 "s_win_nomajor":  ("g", "Назови игрока, который выигрывал S-tier турнир, но ни разу не играл на мейджоре", "Name a player who won an S-tier event but never played at a Major"),
 "major_nos":      ("g", "Назови игрока, который играл на мейджоре, но ни разу не выигрывал S-tier турнир", "Name a player who played at a Major but never won an S-tier event"),
 "s_win_years":    ("g", "Назови игрока, который выигрывал S-tier турнир в {years} годах", "Name a player who won an S-tier event in {years}"),
 "s_win_land":     ("c", "Назови {who}, который выигрывал S-tier турнир", "Name {a_adj} player who won an S-tier event"),
 "cs2_nomajor":    ("g", "Назови игрока, который выступал в CS2, но не играл на мейджоре", "Name a player who competed in CS2 but never played at a Major"),
 "s_letter":       ("n", "Назови участника S-tier турнира, чей ник начинается на букву {letter}", "Name a player from an S-tier event whose nickname starts with {letter}"),
 "s_digit":        ("n", "Назови участника S-tier турнира, у которого в нике есть цифра", "Name a player from an S-tier event with a digit in their nickname"),
}
# страна: (из кого/чего, кого) по-русски; (from ..., прилагательное) по-английски. None: форма в заданиях не нужна
LAND = {
 "Russia": ("из России", "россиянина", "Russia", "Russian"), "Denmark": ("из Дании", "датчанина", "Denmark", "Danish"),
 "Sweden": ("из Швеции", "шведа", "Sweden", "Swedish"), "France": ("из Франции", "француза", "France", "French"),
 "Ukraine": ("из Украины", "украинца", "Ukraine", "Ukrainian"), "Poland": ("из Польши", "поляка", "Poland", "Polish"),
 "Germany": ("из Германии", "немца", "Germany", "German"), "Finland": ("из Финляндии", "финна", "Finland", "Finnish"),
 "Kazakhstan": ("из Казахстана", "казахстанца", "Kazakhstan", "Kazakhstani"), "Norway": ("из Норвегии", "норвежца", "Norway", "Norwegian"),
 "Turkey": ("из Турции", "турка", "Turkey", "Turkish"), "United Kingdom": ("из Великобритании", "британца", "the UK", "British"),
 "Brazil": ("из Бразилии", "бразильца", "Brazil", "Brazilian"), "United States": ("из США", "американца", "the US", "American"),
 "Canada": ("из Канады", "канадца", "Canada", "Canadian"), "Australia": ("из Австралии", "австралийца", "Australia", "Australian"),
 "China": ("из Китая", "китайца", "China", "Chinese"), "Mongolia": ("из Монголии", "монгола", "Mongolia", "Mongolian"),
 "Israel": ("из Израиля", None, "Israel", None), "Netherlands": ("из Нидерландов", None, "the Netherlands", None),
 "Argentina": ("из Аргентины", None, "Argentina", None), "Romania": ("из Румынии", None, "Romania", None),
 "Slovakia": ("из Словакии", None, "Slovakia", None), "Belgium": ("из Бельгии", None, "Belgium", None), "Spain": ("из Испании", None, "Spain", None),
}
def article(w): return ("an " if w[0] in "AEIOU" and not w.startswith("Uk") else "a ") + w
# параметр задания: (постоянное имя для ключа, русские подстановки, английские подстановки)
def land(c):
    a, b, f, j = LAND[c]; return c, {"from": a, "who": b}, {"from": f, "adj": j, "a_adj": j and article(j)}
def team(t, slot="team"): return t.split(" (или ")[0], {slot: t}, {slot: t.replace("(или ", "(or ")}
def same(slot, v): return str(v), {slot: v}, {slot: v}
def both(name, slot, ru, en): return name, {k: ru for k in [slot]}, {k: en for k in ["n" if slot.startswith("n_") else slot]}
def make(key, params):
    """-> постоянный ключ задания, раздел, {ru, en}"""
    c, ru, en = TPL[key]; r, e = {}, {}
    for _, x, y in params: r.update(x); e.update(y)
    return ":".join([key] + [p[0] for p in params]), c, {"ru": ru.format_map(r), "en": en.format_map(e)}
