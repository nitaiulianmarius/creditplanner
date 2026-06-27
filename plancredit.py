run_on_phone = False
content = '                           \n\
# CREDIT                              \n\
                                      \n\
# suma totala credit                  \n\
sold = 187000                         \n\
                                      \n\
# rata lunara                         \n\
rata = 1106.45                         \n\
                                      \n\
# rata dobanzii (nu DAE)              \n\
dobanda = 5.9                           \n\
                                      \n\
# comisionul lunar platit bancii      \n\
comision_lunar = 0                    \n\
                                      \n\
# comisionul anual platit bancii      \n\
comision_anual = 0                    \n\
                                      \n\
# procent asigurare sanatate          \n\
# (daca se calculeaza ca procent)     \n\
asig_sanatate_procent = 0             \n\
                                      \n\
# valoare asigurare sanatate          \n\
# (daca se calculeaza ca valoare fixa)\n\
asig_sanatate_valoare = 0             \n\
                                      \n\
# valoare rambursari anticipate lunare\n\
ramburs_lunar = 3000                  \n\
                                      \n\
# procent comision la rambursare anticipata (0, 0.5, 1)\n\
comision_ramburs = 0                  \n\
                                      \n\
# OPTIUNI ALTERNATIVE                 \n\
                                      \n\
# dobanda estimata la bursa           \n\
dob_bursa = 10                         \n\
                                      \n\
# dobanda banca                       \n\
dob_banca = 4                         \n\
                                      \n\
# procent din rambursari lunare in bursa\n\
# recomandat min. 25                  \n\
procent_bursa = 25                     \n\
                                      \n\
# venituri mai mare, economii mai mari\n\
crestere_anuala = 5                   \n\
                                      \n\
# continua rambursarile               \n\
procent_ramburs = 5                  \n'

import math   # aproximations

config = None
print_log_enable = True

class SettingsManager:

    def __init__(self):
    
        global config
        config = dict()
        
        for index, line in enumerate(content.split('\n')):
            if not line.startswith('#') and line != '' and line != '\\':
                if '=' in line:
                    key, value = line.split('=')
                    key = key.strip()
                    value = value.replace('\\', '').strip()
                    config[key] = value
    
class Credit:
    
    sold = 0
    # valoarea ratei
    rata = 0
    # rata dobanzii (nu DAE)
    dob = 0
    # comision lunar
    com_l = 0
    # asigurare sanatate daca aceasta se
    # calculeaza ca si procent
    asig_sanatate_p = 0
    # asigurare sanatate daca aceasta se
    # calculeaza ca si valoare
    asig_sanatate_v = 0
    # valoarea efectiva a asigurarii
    asig = 0
    # suma rambursata lunar
    ramburs = 0
    # procent comision ramburs
    comision_ramburs = 0
    # dobanda potential castigata la bursa
    # dupa 10% taxe
    dob_bursa_net = 0
    dob_banca = 0
    # dobanda potential castigata din bursa
    # luand in considerare procentul alocat (net)
    dob_bursa_obtinut = 0
    # dobanda potential castigata din depozite
    # luan in considerare procentul alocat (net)
    dob_banca_obtinut = 0
    # suma dintre dob_bursa_obtinut
    # si dob_banca_obtinut (net)
    dob_final = 0
    crestere_anuala = 0
    procent_ramburs = 0
    # soldul maxim unde rambursarile nu mai au randament
    prag_sold = 0
    sold_atins = False
    scop_atins = False
    scop_lunar = False
    
    total_dob_platita = 0
    # luna in care incep investitiile
    luna_investitii = 0
    investitie_lunara = 0
    
    def __init__(self):
    
        self.sold               = float(config['sold'])
        self.rata               = float(config['rata'])
        self.dob                = float(config['dobanda'])
        self.com_l              = float(config['comision_lunar'])
        self.asig_sanatate_p    = float(config['asig_sanatate_procent'])
        self.asig_sanatate_v    = float(config['asig_sanatate_valoare'])
        self.ramburs            = int(config['ramburs_lunar'])
        self.comision_ramburs   = float(config['comision_ramburs'])
        
        self.dob_bursa_net      = round(float(config['dob_bursa']) * 0.99, 3)
        self.dob_banca          = round(float(config['dob_banca']), 3)
        self.dob_bursa_obtinut  = round(self.dob_bursa_net * float(config['procent_bursa'])/100, 3)
        self.dob_banca_obtinut  = round(self.dob_banca * ( 1 - float(config['procent_bursa'])/100 ), 3)
        self.dob_final          = round(self.dob_bursa_obtinut + self.dob_banca_obtinut, 3)
        self.crestere_anuala    = float(config['crestere_anuala'])
        self.procent_ramburs    = float(config['procent_ramburs'])
    
    def __calcul_taxe_curente(self, sold):
        
        dob = round(sold * self.dob / 100 / 12, 2)
        
        if self.asig_sanatate_v != 0:
            self.asig = self.asig_sanatate_v
        
        elif self.asig_sanatate_p != 0:
            self.asig = round(sold * self.asig_sanatate_p / 100, 2)
        
        else:
            self.asig = 0.
        
        principal = round(self.rata - dob - self.com_l - self.asig, 2)
        self.total_dob_platita = round(self.total_dob_platita + dob + self.com_l + self.asig, 2)
        
        return principal, dob
    
    def __calcul_dob_depozit(self, timp):
        
        suma = 0
        for i in range(timp):
            suma = round(suma + suma * self.dob_banca_obtinut / 12 / 100 + self.investitie_lunara * (1 - float(config['procent_bursa'])/100.), 2)
    
        return suma
    
    def __calcul_dob_bursa(self, timp):
        
        suma = 0
        for i in range(timp):
            suma = round(suma + suma * self.dob_bursa_obtinut / 12 / 100 + self.investitie_lunara * float(config['procent_bursa'])/100., 2)
    
        return suma
    
    def __calcul_dob_castigata(self, timp):
        
        suma = 0
        for i in range(timp):
            suma = round(suma + suma * self.dob_final / 12 / 100 + self.investitie_lunara, 2)
    
        return suma, round(suma - self.investitie_lunara * timp, 2)
    
    def simulare(self):
    
        # sold este o copie a soldului,
        # pentru a nu edita sold-ul initial
        sold = float(self.sold)
        luna_curenta = 1
        self.prag_sold = math.ceil(self.ramburs * 0.9 * self.dob_final * 12 / self.dob)
        
        print_log('nr  sold       principal  dob        asig  com   ramburs  depozite    bursa')
        
        while sold > 0:
            
            # calculam toate taxele, dar ne intereseaza
            # principalul si dobanda curente
            principal, dob = self.__calcul_taxe_curente(sold)
            
            ramburs_temp = self.ramburs
            sold_nou = sold - principal - self.ramburs * (1 - self.comision_ramburs / 100)
            if sold_nou < self.prag_sold and not self.sold_atins:
                self.ramburs = math.ceil(sold - principal - self.prag_sold)
                # e posibil ca rata precedenta + ramburs sa nu scada soldul pana la prag
                # dar principalul de la rata curenta sa fie mai mare decat diferenta de sold
                # iar in acest caz, continuam sa rambursam o parte pentru a diminua
                # riscul (scadem perioada si mai mult)
                if self.ramburs < ramburs_temp * self.procent_ramburs/100:
                    self.ramburs = int(ramburs_temp * self.procent_ramburs/100)
                self.sold_atins = True
            
            if sold < principal:
                principal = sold
                self.sold_atins = False
            
            if self.ramburs > sold - principal:
                self.ramburs = math.ceil(sold - principal)
            
            dob_depozit = self.__calcul_dob_depozit(luna_curenta - self.luna_investitii)
            dob_bursa = self.__calcul_dob_bursa(luna_curenta - self.luna_investitii)
            
            if dob < dob_depozit * self.dob_banca_obtinut / 12 / 100 and self.scop_lunar == False:
                print_log('Din acest punct, incasezi lunar mai multa dobanda de la banca')
                print_log('decat platesti bancii prin credit')
                self.scop_lunar = True
            
            if run_on_phone == True:
                print_log('{:<4}'.format(str(luna_curenta)) + \
                '{:<11}'.format(colors.yellow + str(sold) + colors.end) + \
                '{:<11}'.format(colors.green  + str(principal) + colors.end) + \
                '{:<11}'.format(colors.red    + str(dob)       + colors.end) + \
                '{:<6}'.format(colors.orange + str(self.asig) + colors.end) + \
                '{:<6}'.format(colors.orange + str(self.com_l)+ colors.end) + \
                '{:<9}'.format(colors.lightgreen + str(self.ramburs) + colors.end) + \
                '{:<12}'.format(colors.purple + str(dob_depozit) + colors.end) + \
                '{:<12}'.format(colors.purple + str(dob_bursa)+ colors.end))
                
            else:
                print_log('{:<4}'.format(str(luna_curenta)) + \
                '{:<20}'.format(colors.yellow + str(sold) + colors.end) + \
                '{:<20}'.format(colors.green  + str(principal) + colors.end) + \
                '{:<20}'.format(colors.red    + str(dob)       + colors.end) + \
                '{:<15}'.format(colors.orange + str(self.asig) + colors.end) + \
                '{:<15}'.format(colors.orange + str(self.com_l)+ colors.end) + \
                '{:<18}'.format(colors.lightgreen + str(self.ramburs) + colors.end) + \
                '{:<21}'.format(colors.purple + str(dob_depozit) + colors.end) + \
                '{:<21}'.format(colors.purple + str(dob_bursa)+ colors.end))
            
            # actualizeaza sold-ul si timpul pt urmatoarea rata
            sold = round(sold - principal - self.ramburs * (1 - self.comision_ramburs / 100), 2)
            self.ramburs = ramburs_temp
            luna_curenta = luna_curenta + 1
            
            if not self.scop_atins:
            
                # cati bani am putea face daca % din suma rambursata lunar
                # am investi-o in alte instrumente financiare
                # iar 10% ramasi merg in continuare in credit
                alternative = self.ramburs * (1 - self.comision_ramburs / 100) * 0.9 * self.dob_final / 100
                # daca taxele ramase la credit sunt mai mici decat banii facuti
                # din surse alternative
                if dob + self.asig + self.com_l <= alternative or self.sold_atins:
                    # in acest punct rambursam doar 10% din cat rambursam initial
                    # iar restul la banca si bursa
                    print_log('Din acest punct, rambursarile anticipate au randament scazut')
                    print_log('Investeste in depozite:'+ ' ' + str(int(self.ramburs * (1-self.procent_ramburs/100) * (1 - float(config['procent_bursa'])/100))))
                    print_log('Investeste in bursa:'+ ' ' + str(int(self.ramburs * (1-self.procent_ramburs/100) * float(config['procent_bursa'])/100)))
                    # salvam luna cand se incep investitiile
                    # pentru a calcula mai tarziu suma potential castigata
                    self.luna_investitii = luna_curenta
                    # salvan investitia lunara (bursa + banca) ca fiind 90%
                    # din rambursarile curente
                    # iar 10% vor merge in continuare la credit
                    self.investitie_lunara = int(self.ramburs * (1-self.procent_ramburs/100))
                    self.ramburs = int(self.procent_ramburs/100 * self.ramburs)
                    self.scop_atins = True
            
            # anual crestem rambursarile la credit
            if luna_curenta % 12 == 0:
                self.ramburs = int((1 + self.crestere_anuala/100) * self.ramburs)
                
        sold, profit = self.__calcul_dob_castigata(luna_curenta - self.luna_investitii)
        print_log('\n ------------------------------------------------------------------------ ')
        print_log(' Total dobanda platita | Total dobanda incasata |    Valoare portofoliu   ')
        print_log('  la credit dupa ramb. |     din investitii     | la sfarsitul creditului ')
        print_log(' ------------------------------------------------------------------------ ')
        if run_on_phone == True:
            print_log('     {:<17} |     {:<18} |     {:<20}'.format(colors.red + str(self.total_dob_platita) + colors.end, \
                                                             colors.green + str(profit) + colors.end, \
                                                             colors.lightgreen + str(sold) + colors.end))
        else:
            print_log('     {:<26} |     {:<27} |     {:<20}'.format(colors.red + str(self.total_dob_platita) + colors.end, \
                                                             colors.green + str(profit) + colors.end, \
                                                             colors.lightgreen + str(sold) + colors.end))
        
        print_log('\nDobanda bursa net:'+ ' ' + str(self.dob_bursa_net) + '%')
        print_log('Dobanda banca net:'+ ' ' + str(self.dob_banca) + '%')
        print_log('Procent rambursari in bursa:'+ ' ' + str(config['procent_bursa']) + '%')
        print_log('Bursa obtinut:'+ ' ' + str(self.dob_bursa_obtinut) + '%')
        print_log('Banca obtinut:'+ ' ' + str(self.dob_banca_obtinut) + '%')
        print_log('Dobanda obtinut final:'+ ' ' + str(self.dob_final) + '%')
        print_log('Crestere anuala a sumelor rambursate:'+ ' ' + str(self.crestere_anuala) + '%')
        print_log('Continuarea rambursarilor pentru a diminua riscul:'+ ' ' + str(self.procent_ramburs) + '%')
    
        return self.total_dob_platita, profit, self.luna_investitii
        
def dob_compusa(ramburs, dob, luni):
    
    suma = 0
    
    for i in range(luni):
    
        suma = suma + round(suma * dob / 100 / 12, 2) + ramburs
        suma = round(suma, 2)
        print_log(suma)
        
    return round(suma - ramburs * luni, 2)

class colors:

    black       = '\033[30m'
    red         = '\033[31m'
    green       = '\033[32m'
    orange      = '\033[33m'
    blue        = '\033[34m'
    purple      = '\033[35m'
    cyan        = '\033[36m'
    lightgrey   = '\033[37m'
    darkgrey    = '\033[90m'
    lightred    = '\033[91m'
    lightgreen  = '\033[92m'
    yellow      = '\033[93m'
    lightblue   = '\033[94m'
    pink        = '\033[95m'
    lightcyan   = '\033[96m'
    end         = '\033[0m'

def print_log(message):
    
    if print_log_enable:
        print(message)

def simulare_ramburs_optim():

    global print_log_enable
    print_log_enable    = False
    
    ramburs_referinta = 10
    credit = Credit()
    credit.ramburs = ramburs_referinta
    dob, profit, timp = credit.simulare()
    while dob > profit:
        ramburs_referinta = ramburs_referinta + 10
        credit = Credit()
        credit.ramburs = ramburs_referinta
        dob, profit, timp = credit.simulare()
    
    print_log_enable = True
    print_log('Suma optima de rambursat pentru acest credit')
    print_log('astfel incat dobanda platita sa fie achitata integral din investitii')
    print_log('este de ' + str(ramburs_referinta) + ' pe o perioada de ' + str(timp) + ' luni\n')
    
if __name__ == '__main__':


    # daca scriptul este rulat de pe telefon
    # dezactivam output colorat
    if run_on_phone == True:
    
        colors.black       = ''
        colors.red         = ''
        colors.green       = ''
        colors.orange      = ''
        colors.blue        = ''
        colors.purple      = ''
        colors.cyan        = ''
        colors.lightgrey   = ''
        colors.darkgrey    = ''
        colors.lightred    = ''
        colors.lightgreen  = ''
        colors.yellow      = ''
        colors.lightblue   = ''
        colors.pink        = ''
        colors.lightcyan   = ''
        colors.end         = ''
    
    settingsManager = SettingsManager()
    
    print('Simulare...\n')
    simulare_ramburs_optim()
    
    credit = Credit()
    credit.simulare()
    