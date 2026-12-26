"""Общие шаги браузерных проверок: из меню в режим, тренировка и архив внутри режима."""
def go(g):                                 # «7 раундов»: из меню сразу в партию (или в готовый результат)
    g.click("#play")
    if g.is_visible("#begin"): g.click("#begin")
def inside(g,m="ace"):
    s={"ace":"","smoke":"-smoke","trans":"-trans"}[m]
    if g.is_visible("#start"): g.click("#play"+s); g.wait_for_timeout(250)
    return s
def train(g,m="ace"):
    s=inside(g,m); a={"ace":"#again","smoke":"#smmore","trans":"#tfmore"}[m]; g.click("#train"+s if g.is_visible("#train"+s) else a)
def arch(g,m="ace"):
    inside(g,m)
    if g.is_hidden("#week-"+m): g.click("#arch-"+m)
