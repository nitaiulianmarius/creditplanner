from decimal import Decimal, ROUND_HALF_UP, getcontext

# crestem precizia pentru calcule financiare
getcontext().prec = 28

# =========================
# Variabile globale
# =========================
pret_achizitie = 392000               # lei
avans_procent = 25                    # %
comision_agentie_procent = 0          # %
dobanda_banca_procent = 5.5           # % pe an
perioada_luni = 360                   # luni

comision_lunar_credit = 0             # lei / luna
comision_anual_credit = 150           # lei / an
anticipat_lunar = 6500                # lei / luna

# =========================
# Constante interne
# =========================
TVA = Decimal("0.19")

ANALIZA_DOSAR = Decimal("400")
EVALUARE_IMOBIL = Decimal("700")
RNPM = Decimal("87.5")

PAD_EUR = Decimal("20")
CURS_EUR_RON = Decimal("5.3")      # curs folosit pentru PAD
PAD_LEI = PAD_EUR * CURS_EUR_RON

ASIG_FACULTATIVA = Decimal("800")
ALTE_TAXE_BANCARE = Decimal("20")

TARGET_REMAINING_YEARS = 8
TARGET_REMAINING_MONTHS = TARGET_REMAINING_YEARS * 12


def D(val):
    return Decimal(str(val))


def rot2(val):
    return Decimal(val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_lei(val):
    s = f"{rot2(val):,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} lei"


def calc_onorariu_vanzare_baza(pret):
    pret = Decimal(pret)

    if pret <= Decimal("20000"):
        return max(pret * Decimal("0.022"), Decimal("230"))
    elif pret <= Decimal("35000"):
        return Decimal("440") + (pret - Decimal("20001")) * Decimal("0.019")
    elif pret <= Decimal("65000"):
        return Decimal("725") + (pret - Decimal("35001")) * Decimal("0.016")
    elif pret <= Decimal("100000"):
        return Decimal("1205") + (pret - Decimal("65001")) * Decimal("0.015")
    elif pret <= Decimal("200000"):
        return Decimal("1705") + (pret - Decimal("100001")) * Decimal("0.011")
    elif pret <= Decimal("600000"):
        return Decimal("2805") + (pret - Decimal("200001")) * Decimal("0.009")
    else:
        return Decimal("6405") + (pret - Decimal("600001")) * Decimal("0.006")


def calc_onorariu_ipoteca_baza(credit):
    credit = Decimal(credit)

    if credit <= Decimal("50000"):
        return max(credit * Decimal("0.0085"), Decimal("150"))
    elif credit <= Decimal("100000"):
        return Decimal("425") + (credit - Decimal("50000")) * Decimal("0.005")
    elif credit <= Decimal("200000"):
        return Decimal("750") + (credit - Decimal("100001")) * Decimal("0.0046")
    elif credit <= Decimal("500000"):
        return Decimal("1209") + (credit - Decimal("200001")) * Decimal("0.0019")
    else:
        return Decimal("1778") + (credit - Decimal("500001")) * Decimal("0.001")


def calc_rata_lunara(principal, dobanda_anuala_procent, numar_luni):
    principal = D(principal)
    dobanda_anuala = D(dobanda_anuala_procent)
    numar_luni = int(numar_luni)

    if numar_luni <= 0:
        raise ValueError("perioada_luni trebuie să fie > 0")

    if principal <= 0:
        return Decimal("0")

    rata_lunara_dobanda = dobanda_anuala / Decimal("100") / Decimal("12")

    if rata_lunara_dobanda == 0:
        return principal / Decimal(numar_luni)

    factor = (Decimal("1") + rata_lunara_dobanda) ** Decimal(-numar_luni)
    rata = principal * rata_lunara_dobanda / (Decimal("1") - factor)
    return rata


def calc_remaining_months(balance, monthly_rate, payment):
    balance = D(balance)
    monthly_rate = D(monthly_rate)
    payment = D(payment)

    if balance <= 0:
        return 0

    if payment <= 0:
        return 10**9

    if monthly_rate == 0:
        months = int(balance // payment)
        if balance % payment != 0:
            months += 1
        return months

    if payment <= balance * monthly_rate:
        return 10**9

    import math
    b = float(balance)
    r = float(monthly_rate)
    p = float(payment)

    n = -math.log(1 - r * b / p) / math.log(1 + r)
    return int(math.ceil(n))


def build_scadentar(principal, dobanda_anuala_procent, numar_luni,
                    comision_lunar, comision_anual, anticipat_initial):
    sold = D(principal)
    monthly_rate = D(dobanda_anuala_procent) / Decimal("100") / Decimal("12")
    comision_lunar = D(comision_lunar)
    comision_anual = D(comision_anual)
    anticipat_initial = D(anticipat_initial)

    rata_standard = calc_rata_lunara(sold, dobanda_anuala_procent, numar_luni)

    rows = []
    nr = 0

    total_principal = Decimal("0")
    total_dobanda = Decimal("0")
    total_comisioane = Decimal("0")
    total_anticipat = Decimal("0")
    total_platit = Decimal("0")

    faza_cu_anticipat = True

    while sold > Decimal("0.005"):
        nr += 1
        sold_initial = sold

        dobanda = sold * monthly_rate
        anticipat_curent = Decimal("0")

        if faza_cu_anticipat:
            luni_ramase_la_rata_standard = calc_remaining_months(sold, monthly_rate, rata_standard)
            if luni_ramase_la_rata_standard > TARGET_REMAINING_MONTHS:
                anticipat_curent = anticipat_initial
            else:
                faza_cu_anticipat = False
                anticipat_curent = Decimal("0")

        principal_rata = rata_standard - dobanda
        if principal_rata < 0:
            raise ValueError("Rata standard nu acopera dobânda. Verifică dobanda/perioada.")

        if principal_rata > sold:
            principal_rata = sold

        sold_dupa_rata = sold - principal_rata

        if anticipat_curent > sold_dupa_rata:
            anticipat_curent = sold_dupa_rata

        comisioane = comision_lunar
        if nr % 12 == 0:
            comisioane += comision_anual

        total_rata = principal_rata + dobanda + comisioane + anticipat_curent

        rows.append({
            "nr": nr,
            "sold": rot2(sold_initial),
            "principal": rot2(principal_rata),
            "dobanda": rot2(dobanda),
            "comisioane": rot2(comisioane),
            "anticipat": rot2(anticipat_curent),
            "total": rot2(total_rata),
        })

        sold = sold_dupa_rata - anticipat_curent

        total_principal += principal_rata
        total_dobanda += dobanda
        total_comisioane += comisioane
        total_anticipat += anticipat_curent
        total_platit += total_rata

        if sold <= Decimal("0.005"):
            sold = Decimal("0")
            break

    return {
        "rows": rows,
        "total_principal": rot2(total_principal),
        "total_dobanda": rot2(total_dobanda),
        "total_comisioane": rot2(total_comisioane),
        "total_anticipat": rot2(total_anticipat),
        "cost_credit_total": rot2(total_platit),
        "luni_totale": len(rows),
    }


def format_years_months(total_months):
    ani = total_months // 12
    luni = total_months % 12
    return f"{ani} ani, {luni} luni"


def main():
    pret = D(pret_achizitie)
    avans_pct = D(avans_procent) / Decimal("100")
    comision_pct = D(comision_agentie_procent) / Decimal("100")

    avans = pret * avans_pct
    credit = pret - avans
    comision_agentie = pret * comision_pct

    # Taxe notariale
    onorariu_vanzare = calc_onorariu_vanzare_baza(pret) * (Decimal("1") + TVA)
    onorariu_ipoteca = calc_onorariu_ipoteca_baza(credit) * (Decimal("1") + TVA)
    intabulare_vanzare = pret * Decimal("0.0015")
    intabulare_ipoteca = Decimal("100") + credit * Decimal("0.001")

    total_taxe_notariale = (
        onorariu_vanzare
        + onorariu_ipoteca
        + intabulare_vanzare
        + intabulare_ipoteca
    )

    # Taxe bancare - valorile maxime
    total_taxe_bancare = (
        ANALIZA_DOSAR
        + EVALUARE_IMOBIL
        + RNPM
        + PAD_LEI
        + ASIG_FACULTATIVA
        + ALTE_TAXE_BANCARE
    )

    acte = total_taxe_notariale + total_taxe_bancare + comision_agentie
    total_intrare = avans + acte

    rata_lunara = calc_rata_lunara(
        principal=credit,
        dobanda_anuala_procent=dobanda_banca_procent,
        numar_luni=perioada_luni,
    )

    scadentar = build_scadentar(
        principal=credit,
        dobanda_anuala_procent=dobanda_banca_procent,
        numar_luni=perioada_luni,
        comision_lunar=D(comision_lunar_credit),
        comision_anual=D(comision_anual_credit),
        anticipat_initial=D(anticipat_lunar),
    )

    print(f" PRET IMOBIL: {fmt_lei(pret)} | {int(pret / CURS_EUR_RON)}€\n")

    print("Taxe notariale\n")
    print(f"- Onorariu notarial vanzare: {fmt_lei(onorariu_vanzare)}")
    print(f"- Onorariu notarial ipoteca: {fmt_lei(onorariu_ipoteca)}")
    print(f"- Intabulare vanzare: {fmt_lei(intabulare_vanzare)}")
    print(f"- Intabulare ipoteca: {fmt_lei(intabulare_ipoteca)}")
    print(f"- Total taxe notariale: {fmt_lei(total_taxe_notariale)}\n")

    print("Taxe bancare\n")
    print(f"- Analiza dosar: {fmt_lei(ANALIZA_DOSAR)}")
    print(f"- Evaluare imobil: {fmt_lei(EVALUARE_IMOBIL)}")
    print(f"- Inregistrare RNPM: {fmt_lei(RNPM)}")
    print(f"- Asigurare PAD: {fmt_lei(PAD_LEI)}")
    print(f"- Asigurare facultativa: {fmt_lei(ASIG_FACULTATIVA)}")
    print(f"- Alte taxe bancare: {fmt_lei(ALTE_TAXE_BANCARE)}")
    print(f"- Total taxe bancare: {fmt_lei(total_taxe_bancare)}\n")

    print(f"Comision agentie ({comision_agentie_procent}%)\n")
    print(f"- {fmt_lei(comision_agentie)}\n")

    print("Pret\n")
    print(f"- Avans: {fmt_lei(avans)}")
    print(f"- Acte: {fmt_lei(acte)}\n")

    print("Total Avans + Acte\n")
    print(f"- {fmt_lei(total_intrare)}")
    print(f"- rata: {fmt_lei(rata_lunara)}\n")

    print("Scadentar\n")
    print("nr. | sold | principal | dobândă | comisioane | anticipat | total")
    print("-" * 110)

    for row in scadentar["rows"]:
        print(
            f"{row['nr']:>3} | "
            f"{fmt_lei(row['sold']):>15} | "
            f"{fmt_lei(row['principal']):>15} | "
            f"{fmt_lei(row['dobanda']):>15} | "
            f"{fmt_lei(row['comisioane']):>15} | "
            f"{fmt_lei(row['anticipat']):>15} | "
            f"{fmt_lei(row['total']):>15}"
        )

    print("\nRezumat credit\n")
    print(f"Dobanda credit total: {fmt_lei(scadentar['total_dobanda'])}")
    print(f"Cost credit total: {fmt_lei(scadentar['cost_credit_total'])}")
    print(f"Perioada: {format_years_months(scadentar['luni_totale'])}")


if __name__ == "__main__":
    main()