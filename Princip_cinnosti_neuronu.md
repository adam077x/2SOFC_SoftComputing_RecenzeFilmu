Tady je text zformátovaný do čistého a přehledného Markdownu s opraveným zalamováním řádků a převedenými matematickými vzorci do LaTeXu:

# 10 Princip činnosti umělého neuronu

## V této kapitole se dozvíte:
* Jaká je struktura biologického neuronu a jak jej modelujeme - formální neuron.
* Jaký je princip adaptačního algoritmu perceptronu.

## Po jejím prostudování byste měli být schopni:
* Vysvětlit model formálního neuronu s biasem.
* Vysvětlit, jaký je princip adaptačního algoritmu perceptronu.

**Klíčová slova této kapitoly:** Biologický neuron, formální neuron, vnitřní potenciál, bias, perceptron, učení s učitelem.

---

### Průvodce studiem
V této kapitole se stručně seznámíte se základním matematickým modelem biologického neuronu, tj. formálním neuronem. Z tohoto modelu budeme dále vycházet, a proto je nutné, abyste jeho pochopení věnovali zvýšenou pozornost.

Dále je zde představen perceptron, který lze považovat za nejjednodušší neuronovou síť s jedním pracovním neuronem. Na jeho adaptačním algoritmu si vysvětlíme proces učení s učitelem.

Celá kapitola je převážně zpracována podle (Fausett, 1994).

---

## 10.1 Biologický neuron
Základním stavebním funkčním prvkem nervové soustavy je nervová buňka, **neuron**. Neurony jsou samostatné specializované buňky, určené k přenosu, zpracování a uchování informací, které jsou nutné pro realizaci životních funkcí organismu. Struktura neuronu je schematicky znázorněna na obrázku 53.


*Obrázek 53: Biologický neuron*

Neuron je přizpůsoben pro přenos signálů tak, že kromě vlastního těla (somatu), má i vstupní a výstupní přenosové kanály: dendrity a axon. Z axonu odbočuje řada větví (terminálů), zakončených blánou, která se převážně stýká s výběžky (trny), dendritů jiných neuronů. K přenosu informace pak slouží unikátní mezineuronové rozhraní, synapse. Míra synaptické propustnosti je nositelem všech význačných informací během celého života organismu. Z funkčního hlediska lze synapse rozdělit na excitační, které umožňují rozšíření vzruchu v nervové soustavě a na inhibiční, které způsobují jeho útlum.

Paměťová stopa v nervové soustavě vzniká pravděpodobně zakódováním synaptických vazeb na cestě mezi receptorem (čidlem orgánu) a efektorem (výkonným orgánem). Šíření informace je umožněno tím, že soma i axon jsou obaleny membránou, která má schopnost za jistých okolností generovat elektrické impulsy. Tyto impulsy jsou z axonu přenášeny na dendrity jiných neuronů synaptickými branami, které svou propustností určují intenzitu podráždění dalších neuronů. Takto podrážděné neurony při dosažení určité hraniční meze, tzv. prahu, samy generují impuls a zajišťují tak šíření příslušné informace. Po každém průchodu signálu se synaptická propustnost mění, což je předpokladem paměťové schopnosti neuronů. Také propojení neuronů prodělává během života organismu svůj vývoj: v průběhu učení se vytváří nové paměťové stopy nebo při zapomínání se synaptické spoje přerušují.

---

## 10.2 Formální neuron
Základem matematického modelu neuronové sítě je **formální neuron**. Jeho struktura je schematicky zobrazena (Fausett, 1994) na obrázku 54. Formální neuron $Y$ (dále jen neuron) má obecně $n$ reálných vstupů, které modelují dendrity a určují vstupní vektor $x = (x_1, \dots, x_n)$. Tyto vstupy jsou ohodnoceny reálnými synaptickými váhami tvořícími vektor $w = (w_1, \dots, w_n)$. Ve shodě s neurofyziologickou motivací mohou být synaptické váhy i záporné, čímž se vyjadřuje jejich inhibiční charakter.


*Obrázek 54: Formální neuron s biasem*

Vážená suma vstupních hodnot $y\_in$ představuje vnitřní potenciál neuronu $Y$ (24):
$$y\_in = \sum_{i=1}^{n} x_i w_i$$

Bias může být do vztahu včleněn přidáním komponenty $x_0 = 1$ k vektoru $x$, tj. $x = (1, x_1, x_2, \dots, x_n)$. Bias je dále zpracováván jako jakákoliv jiná váha, tj. $w_0 = b$. Vstup do neuronu $Y$ je pak dán následujícím vztahem (25):
$$y\_in = b + \sum_{i=1}^{n} x_i w_i = \sum_{i=0}^{n} x_i w_i$$

Hodnota vnitřního potenciálu $y\_in$ po dosažení hodnoty $b$ indukuje výstup (stav) $y$ neuronu $Y$, který modeluje elektrický impuls axonu. Nelineární nárůst výstupní hodnoty $y = f(y\_in)$ při dosažení hodnoty potenciálu $b$ je dán aktivační (přenosovou) funkcí $f$. Nejjednodušším typem přenosové funkce je **ostrá nelinearita**, která má pro neuron $Y$ tvar (26):
$$f(y\_in) = \begin{cases} 1 & \text{pokud } y\_in \ge 0 \\ 0 & \text{pokud } y\_in < 0 \end{cases}$$

Pokud místo váhového biasu, pracujeme s fixním prahem $\theta$ pro aktivační funkci, pak má přenosová funkce ostrá nelinearita pro neuron $Y$ tvar (27):
$$f(y\_in) = \begin{cases} 1 & \text{pokud } y\_in \ge \theta \\ 0 & \text{pokud } y\_in < \theta \end{cases}$$
kde $$y\_in = \sum_{i=1}^{n} x_i w_i$$

### Ilustrační příklad:
K lepšímu pochopení funkce jednoho neuronu nám pomůže geometrická představa načrtnutá na obrázku 55. Vstupy neuronu chápeme jako souřadnice bodu v $n$-rozměrném Euklidovském vstupním prostoru $E^n$. V tomto prostoru má rovnice nadroviny (v $E^2$ přímka, v $E^3$ rovina) tvar:
$$\sum_{i=1}^{n} x_i w_i + w_0 = 0$$

Tato nadrovina dělí vstupní prostor na dva poloprostory. Souřadnice bodů $[x_1^+, \dots, x_n^+]$, které leží v jednom poloprostoru, splňují následující nerovnost:
$$\sum_{i=1}^{n} x_i^+ w_i + w_0 > 0$$

Body $[x_1^-, \dots, x_n^-]$ z druhého poloprostoru pak vyhovují relaci s opačným relačním znaménkem:
$$\sum_{i=1}^{n} x_i^- w_i + w_0 < 0$$

Synaptické váhy $w = (w_0, \dots, w_n)$ chápeme jako koeficienty této nadroviny. Neuron $Y$ tedy klasifikuje, ve kterém z obou poloprostorů určených nadrovinou leží bod, jehož souřadnice jsou na vstupu, tj. realizuje dichotomii vstupního prostoru. Neuron $Y$ je aktivní, je-li jeho stav $y = 1$ a pasivní, pokud je jeho stav $y = 0$.

$$y = 1 \rightarrow x \in E^n \rightarrow \sum_{i=1}^{n} x_i^+ w_i + w_0 > 0$$
$$y = 0 \rightarrow x \in E^n \rightarrow \sum_{i=1}^{n} x_i^- w_i + w_0 < 0$$


*Obrázek 55: Geometrická interpretace funkce neuronu*

---

## 10.3 Perceptron
Autorem této nejjednodušší neuronové sítě je Frank Rosenblatt (r. 1957). Za typický perceptron je považována jednoduchá neuronová síť s $n$ vstupy $(x_1, x_2, \dots, x_n)$ a jedním pracovním neuronem (obrázek 54) spojeným se všemi svými vstupy. Každému takovému spojení je přiřazena váhová hodnota $(w_1, w_2, \dots, w_n)$. Signál přenášený vstupními neurony je buď binární (tj. má hodnotu 0 nebo 1), nebo bipolární (tj. má hodnotu -1, 0 nebo 1). Výstupem z perceptronu je pak $y = f(y\_in)$.

Aktivační funkce $f$ má tvar (28):
$$f(y\_in) = \begin{cases} 1 & \text{pokud } y\_in > \theta \\ 0 & \text{pokud } -\theta \le y\_in \le \theta \\ -1 & \text{pokud } y\_in < -\theta \end{cases}$$
kde $\theta$ je libovolný, ale pevný práh aktivační funkce $f$.

Váhové hodnoty jsou adaptovány podle adaptačního pravidla perceptronu tak, aby diference mezi skutečným a požadovaným výstupem byla co nejmenší. Adaptační pravidlo perceptronu je mnohem silnější než Hebbovo adaptační pravidlo.

### Adaptační algoritmus perceptronu (Fausett, 1994)
* **Krok 0.** Inicializace vah $w_i$ ($i = 1$ až $n$) a biasu $b$ malými náhodnými čísly. Přiřazení inicializační hodnoty koeficientu učení $\alpha$ ($0 < \alpha \le 1$).
* **Krok 1.** Dokud není splněna podmínka ukončení výpočtu, opakovat kroky (2 až 6).
* **Krok 2.** Pro každý tréninkový pár $s:t$ (tj. vstupní vektor $s$ a příslušný výstup $t$), provádět kroky (3 až 5).
* **Krok 3.** Aktivuj vstupní neurony: $x_i = s_i$.
* **Krok 4.** Vypočítej skutečnou hodnotu na výstupu:
  $$y\_in = b + \sum_{i=1}^{n} x_i w_i$$
  $$y = \begin{cases} 1 & \text{pokud } y\_in > \theta \\ 0 & \text{pokud } -\theta \le y\_in \le \theta \\ -1 & \text{pokud } y\_in < -\theta \end{cases}$$
* **Krok 5.** Aktualizuj váhové hodnoty a bias pro daný vzor:
  * Jestliže $y \neq t$:
    $$w_i(new) = w_i(old) + \alpha t x_i \quad \text{pro } i = 1 \text{ až } n$$
    $$b(new) = b(old) + \alpha t$$
  * Jinak:
    $$w_i(new) = w_i(old)$$
    $$b(new) = b(old)$$
* **Krok 6.** Podmínka ukončení: jestliže ve 2. kroku již nenastává žádná změna váhových hodnot, stop; jinak, pokračovat.

Aktualizaci podléhají pouze ty váhové hodnoty, které neprodukují požadovaný výstup $y$. To znamená, že čím více tréninkových vzorů má korektní výstupy, tím méně je potřeba času k jejich tréninku. Práh aktivační funkce je pevná nezáporná hodnota $\theta$. Tvar aktivační funkce pracovního neuronu je takový, že umožňuje vznik pásu pevné šířky (určené hodnotou $\theta$) oddělujícího oblast pozitivní odezvy od oblasti negativní odezvy na vstupní signál. Předcházející analýza o zaměnitelnosti prahu a biasu zde nemá uplatnění, protože změna $\theta$ mění šířku oblasti, ne však její umístění. Místo jedné separující přímky tedy máme pás určený dvěma rovnoběžnými přímkami (viz obrázek 56):

1. Přímka separující oblast pozitivní odezvy od oblasti nulové odezvy na vstupní signál; tato hraniční přímka má tvar:
   $$w_1 x_1 + w_2 x_2 + b > \theta$$
2. Přímka separující oblast nulové odezvy od oblasti negativní odezvy na vstupní signál; tato hraniční přímka má tvar:
   $$w_1 x_1 + w_2 x_2 + b < -\theta$$


*Obrázek 56: Hraniční pás pro logickou funkci „AND“ po adaptaci algoritmem perceptronu.*

---

### Úkoly k zamyšlení:
Vytvořte geometrickou interpretaci funkce jednoho neuronu pro Booleovské funkci OR ve 2-rozměrném Euklidovském prostoru. Vstupy neuronu jsou souřadnice bodu v $E^2$.

### Korespondenční úkol:
Vytvořte počítačový program pro realizaci adaptačního algoritmu perceptronu.

---

## Shrnutí obsahu kapitoly
V této kapitole jsme se stručně seznámili se základním matematickým modelem biologického neuronu, tj. formálním neuronem. Dále je zde představen perceptron, který lze považovat za nejjednodušší neuronovou síť s jedním pracovním neuronem. Na jeho adaptačním algoritmu jsme si vysvětlili proces učení s učitelem.

**Pojmy k zapamatování:**
* biologický neuron
* formální neuron
* perceptron
* vnitřní potenciál
* bias
* učení s učitelem