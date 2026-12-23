"""Generates office calculations with exact answers. Every case is new, and the answer comes from the code, not from a model."""

import datetime
import json
import random
import sys
from fractions import Fraction as F

D = datetime.date
eur = lambda v: f"€{v:,.2f}" if v != int(v) else f"€{int(v):,}"
day = lambda d: f"{d.day} {d:%B %Y}"


def tiers(amount, bands):
    """bands: [(upper or None, rate)], marginal."""
    tot, lo = F(0), F(0)
    for hi, r in bands:
        top = amount if hi is None else min(amount, F(hi))
        if top > lo:
            tot += (top - lo) * r
        lo = F(hi) if hi is not None else lo
        if hi is None or amount <= hi:
            break
    return tot


def invoice(r, old=False):
    """What we owe a supplier. r is a random.Random; old=True switches one rule to last year's value."""
    names = r.sample(
        [
            "valve kits",
            "pump housings",
            "control boards",
            "steel brackets",
            "filter packs",
            "cable drums",
            "sensor units",
        ],
        4,
    )
    qty = [r.randint(4, 48) * 5 for _ in names]
    price = [F(r.randint(240, 4800), 20) for _ in names]
    excl = r.randrange(4)
    late = r.choice([i for i in range(4) if i != excl])
    grace = r.choice([2, 3, 4])
    lateby = grace + r.randint(1, 9)
    a, b = r.choice([(150, 300), (200, 400), (180, 360)])
    d1, d2 = r.choice([(4, 9), (5, 12), (3, 8)])
    rate = F(r.choice([1, 2]), 100) if r.random() < 0.5 else F(3, 200)
    cap = F(r.choice([6, 8, 10]), 100)
    due = D(2026, r.randint(1, 11), r.randint(1, 28))
    inv = due + datetime.timedelta(r.randint(1, 12))
    win = r.choice([10, 14])
    paid = inv + datetime.timedelta(win + r.choice([-4, -1, 0, 1, 3]))
    ship = F(r.randint(18, 95) * 5)
    credit = F(r.randint(6, 60) * 10)
    vat = r.choice([10, 21])
    early = r.choice([2, 3])
    if old:
        vat = 31 - vat  # last year's VAT rate
    units = sum(q for i, q in enumerate(qty) if i != excl)
    disc = 0 if units <= a else d1 if units <= b else d2
    net = [q * p * (1 if i == excl else 1 - F(disc, 100)) for i, (q, p) in enumerate(zip(qty, price))]
    net[late] -= net[late] * min(cap, rate * (lateby - grace))
    goods = sum(net)
    if (paid - inv).days <= win:
        goods *= 1 - F(early, 100)
    ans = (goods + ship) * (1 + F(vat, 100)) - credit
    text = (
        f"Work out what we must pay this supplier.\n\nOrder lines:\n"
        + "\n".join(f"- {q} {n} at {eur(float(p))} each" for q, n, p in zip(qty, names, price))
        + f"\n\nContract terms:\n- Volume discount: count the units on all lines except {names[excl]}. Up to {a} units, no discount. From {a+1} to {b} units, {d1}%. Above {b} units, {d2}%. The single rate for the total applies to every line except {names[excl]}, which are never discounted."
        f"\n- Late delivery: a line delivered late is reduced by {float(rate*100):g}% of its value after volume discount for each day beyond a grace period of {grace} days, up to {float(cap*100):g}% of that value."
        f"\n- Early payment: if we pay within {win} days of the invoice date (day {win} included), take {early}% off the goods total after the reductions above. It does not apply to shipping."
        f"\n- VAT of {vat}% is charged on goods after all reductions plus shipping. Credit notes are deducted after VAT."
        f"\n\nFacts:\n- The {names[late]} were due on {day(due)} and arrived on {day(due + datetime.timedelta(lateby))}. Everything else arrived on time.\n- The invoice is dated {day(inv + datetime.timedelta(lateby))} and we pay on {day(paid + datetime.timedelta(lateby))}.\n- Shipping is {eur(float(ship))}. We hold a credit note for {eur(float(credit))}."
    )
    return text, ans


def commission(r, old=False):
    """A salesperson's pay for the quarter."""
    n = r.randint(12, 14)
    quota = r.choice([260, 320, 380]) * 1000
    deals = []
    for i in range(n):
        deals.append(
            dict(
                v=r.randint(24, 130) * 500,
                renew=r.random() < 0.35,
                disc=r.choice([0, 5, 10, 15, 20, 22, 25, 30]),
                cancel=False,
            )
        )
    for i in r.sample(range(n), 2):
        deals[i]["cancel"] = True
    r1, r2, r3 = r.choice([(4, 6, 9), (5, 7, 10), (3, 5, 8)])
    mid = quota // 2
    w = r.choice([40, 50, 60])
    base = r.choice([1500, 1800, 2200])
    draw = r.randint(5, 25) * 100
    spif = r.choice([250, 300, 400])
    if old:
        w = {40: 50, 50: 60, 60: 40}[w]  # last year's renewal credit
    credit = sum(
        F(d["v"]) * (F(w, 100) if d["renew"] else 1) * (F(1, 2) if d["disc"] > 20 else 1)
        for d in deals
        if not d["cancel"]
    )
    com = tiers(credit, [(mid, F(r1, 100)), (quota, F(r2, 100)), (None, F(r3, 100))])
    k = sum(1 for d in deals if not d["cancel"] and not d["renew"] and d["v"] >= 40000 and d["disc"] <= 20)
    ans = base + com + k * spif - draw
    text = (
        "Work out this salesperson's pay for the quarter, before tax.\n\nDeals signed:\n"
        + "\n".join(
            f"- Deal {i+1}: {eur(d['v'])}, {'renewal' if d['renew'] else 'new customer'}, sold at a {d['disc']}% discount"
            + (", cancelled before the quarter ended" if d["cancel"] else "")
            for i, d in enumerate(deals)
        )
        + f"\n\nThe deal values shown are the final contract values, with the discount already taken off.\n\nPlan rules:\n- Cancelled deals count for nothing.\n- Each new-customer deal earns credit equal to its value. Each renewal earns credit equal to {w}% of its value.\n- If a deal was sold at a discount of more than 20%, its credit is halved. This applies to renewals too, on top of the rule above."
        f"\n- Commission is paid on total credit in bands: {r1}% on the first {eur(mid)}, {r2}% on the part between {eur(mid)} and {eur(quota)}, and {r3}% on the part above {eur(quota)}."
        f"\n- A bonus of {eur(spif)} is paid for each new-customer deal of {eur(40000)} or more that was sold at a discount of 20% or less.\n- Base salary for the quarter is {eur(base)}. An advance of {eur(draw)} already paid is deducted."
    )
    return text, F(ans)


def expenses(r, old=False):
    """A travel expense claim checked against a policy."""
    cities = r.sample(
        [("Lisbon", 0), ("Zurich", 1), ("Prague", 0), ("London", 1), ("Copenhagen", 1), ("Warsaw", 0)], 2
    )
    m = [r.choice([42, 45, 50]), r.choice([65, 70, 75])]
    h = [r.choice([120, 130, 140]), r.choice([185, 200, 210])]
    cut = r.choice([30, 40])
    rate = F(r.randint(105, 128), 100)
    tot = F(0)
    L = []
    hl = [x - 25 for x in h] if old else h  # last year's hotel limits
    for c, hi in cities:
        for j in range(r.randint(2, 3)):
            meal = F(r.randint(int(m[hi] * 7), int(m[hi] * 14)), 10)
            lunch = r.random() < 0.4
            hotel = r.randint(int(h[hi] * 0.8), int(h[hi] * 1.25))
            bf = r.random() < 0.4
            bfv = r.choice([12, 15, 18])
            lim = F(m[hi]) * (1 - F(cut, 100) if lunch else 1)
            tot += min(meal, lim) + min(F(hotel - (bfv if bf else 0)), F(hl[hi]))
            L.append(
                f"- {c}: meals {eur(float(meal))}"
                + (", client provided lunch" if lunch else "")
                + f"; hotel {eur(hotel)}"
                + (f" including {eur(bfv)} breakfast" if bf else "")
            )
    km = r.randint(150, 620)
    free = r.choice([40, 60])
    p1, p2 = F(r.choice([26, 28, 30]), 100), F(r.choice([14, 16, 18]), 100)
    ck = max(0, km - free)
    tot += min(ck, 200) * p1 + max(0, ck - 200) * p2
    taxis = [(F(r.randint(90, 640), 10), r.random() < 0.55) for _ in range(5)]
    lim = r.choice([20, 25])
    usd = r.randint(60, 340)
    tot += sum(v for v, rec in taxis if rec or v <= lim)
    tot += F(usd) / rate
    card = r.randint(8, 30) * 10
    ans = tot - card
    text = (
        f"Work out how much to reimburse this employee under the travel policy.\n\nPolicy:\n- Meals: the daily limit is {eur(m[1])} in Copenhagen, London and Zurich, and {eur(m[0])} elsewhere. On days when a client provides lunch, that day's limit is reduced by {cut}%. Pay the lower of the amount spent and the limit, day by day."
        f"\n- Hotel: the nightly limit is {eur(hl[1])} in those same three cities and {eur(hl[0])} elsewhere. Breakfast included in a hotel bill is not reimbursed: subtract it first, then apply the limit."
        f"\n- Own car: the first {free} km of the trip are not paid. The next 200 km are paid at {eur(float(p1))} per km and anything beyond that at {eur(float(p2))} per km.\n- Taxis: a fare above {eur(lim)} is paid only with a receipt. Fares of {eur(lim)} or less are paid without one."
        f"\n- Spending in dollars is converted at ${float(rate):.2f} per €1.\n- Anything already charged to the company card is deducted at the end.\n\nClaim, one line per day and night:\n"
        + "\n".join(L)
        + f"\n- Own car, whole trip: {km} km\n- Taxis: "
        + "; ".join(f"{eur(float(v))} ({'receipt' if rec else 'no receipt'})" for v, rec in taxis)
        + f"\n- Conference fee: ${usd}, with receipt, fully reimbursable\n- Of the total above, {eur(card)} was charged to the company card and is allowed under the policy."
    )
    return text, ans


def payroll(r, old=False):
    """One employee's pay for a week of shifts."""
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    days = sorted(r.sample(range(6), r.choice([5, 6]))) + [6]
    wage = F(r.randint(56, 96), 4)
    brk = r.choice([30, 45])
    long_ = r.choice([6, 7])
    wk = r.choice([38, 40, 42])
    ot = r.choice([25, 50])
    sun = r.choice([40, 60, 75])
    nightfee = F(r.randint(12, 26), 4)
    nh = r.choice([20, 21, 22])
    if old:
        wage -= 1  # last year's wage
    tot = F(0)
    sunh = F(0)
    night = F(0)
    L = []
    for d in days:
        s = r.randint(24, 60)
        ln = r.randint(20, 42)
        e = min(s + ln, 95)
        hrs = F(e - s, 4)
        paid = hrs - (F(brk, 60) if hrs > long_ else 0)
        tot += paid
        if d == 6:
            sunh = paid
        night += max(F(0), F(e, 4) - nh)
        L.append(f"- {names[d]}: {s//4:02d}:{s%4*15:02d} to {e//4:02d}:{e%4*15:02d}")
    over = max(F(0), tot - wk)
    pay = tot * wage + over * wage * F(ot, 100) + sunh * wage * F(sun, 100) + night * nightfee
    meal = r.choice([4, 5, 6])
    adv = r.randint(4, 20) * 10
    pen = F(r.choice([3, 4, 5]), 100)
    ans = pay * (1 - pen) + meal * len(days) - adv
    text = (
        "Work out this employee's pay for the week.\n\nShifts worked:\n"
        + "\n".join(L)
        + f"\n\nRules:\n- The hourly wage is {eur(float(wage))}.\n- If a shift is longer than {long_} hours from start to end, {brk} minutes of it are an unpaid break. Shorter shifts, and shifts of exactly {long_} hours, have no unpaid break."
        f"\n- All paid hours earn the hourly wage. Paid hours above {wk} in the week earn an extra {ot}% of the wage on top.\n- Paid hours on Sunday earn an extra {sun}% of the wage on top. An hour can earn both extras; each is calculated on the basic wage."
        f"\n- Time worked after {nh}:00 earns a night allowance of {eur(float(nightfee))} per hour, in proportion for part hours. Breaks never fall after {nh}:00.\n- A pension contribution of {int(pen*100)}% is taken from everything above.\n- Then a meal allowance of {eur(meal)} is added for each day worked, and an advance of {eur(adv)} is deducted."
    )
    return text, ans


FAMILIES = dict(invoice=invoice, commission=commission, expenses=expenses, payroll=payroll)
TAIL = "\n\nDo not round until the end. Give the final amount rounded to the nearest whole euro."


def make(n_each, seed, prefix):
    """n_each cases of every type. The same seed always gives the same cases."""
    out = []
    for name, f in FAMILIES.items():
        r = random.Random(f"{seed}/{name}")
        k = 0
        while k < n_each:
            text, ans = f(r)
            ans = F(ans)
            if ans <= 50 or abs((ans % 1) - F(1, 2)) < F(1, 20):
                continue  # too close to a rounding boundary
            k += 1
            out.append(
                dict(
                    id=f"{prefix}-{name}-{k:03d}",
                    category=name,
                    question=text + TAIL,
                    answer=str(int(ans + F(1, 2))),
                    exact=round(float(ans), 4),
                )
            )
    return out


def make_pairs(n_each, seed, prefix):
    """The same case under the current rules and with one rule from last year. The two answers differ by at least 5 euros."""
    out = []
    for name, f in FAMILIES.items():
        r = random.Random(f"{seed}/{name}")
        k = 0
        while k < n_each:
            st = r.getstate()
            text, ans = f(r)
            after = r.getstate()
            r.setstate(st)
            otext, oans = f(r, old=True)
            assert r.getstate() == after
            if (
                ans <= 50
                or oans <= 50
                or any(abs((a % 1) - F(1, 2)) < F(1, 20) for a in (F(ans), F(oans)))
                or abs(ans - oans) < 5
            ):
                continue
            k += 1
            out.append(
                dict(
                    id=f"{prefix}-{name}-{k:03d}",
                    category=name,
                    question=text + TAIL,
                    answer=str(int(ans + F(1, 2))),
                    exact=round(float(ans), 4),
                    old_question=otext + TAIL,
                    old_answer=str(int(oans + F(1, 2))),
                    old_exact=round(float(oans), 4),
                )
            )
    return out


if __name__ == "__main__":
    data = dict(
        source="Generated by tasks.py",
        seed=20261222,
        verification=make(10, "verify-3", "v"),
        main=make(250, "main-1", "m"),
        followup=make(250, "follow-1", "f"),
    )
    json.dump(data, open(sys.argv[1], "w"), indent=0, ensure_ascii=False)
