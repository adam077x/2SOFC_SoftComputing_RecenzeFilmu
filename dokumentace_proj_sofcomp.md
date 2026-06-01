# Dokumentace projektu Softcomputing: Perceptron a Analýza Sentimentu

Tato dokumentace detailně popisuje softwarový projekt pro klasifikaci sentimentu textu (filmových recenzí) za použití matematického modelu Perceptronu navrženého naprosto od nuly. 

Projekt byl vypracován na základě teoretických materiálů z předmětu **Softcomputing** a aplikuje teoretické poznatky na reálná data získaná webovým scrapingem z webu ČSFD.

---

## 1. Teoretický základ: Formální neuron a Perceptron

### Formální neuron
Základním matematickým modelem je formální neuron s *n* vstupy $x = (x_1, \dots, x_n)$ ohodnocenými synaptickými váhami $w = (w_1, \dots, w_n)$.
Výpočet stavu neuronu začíná sečtením vstupů a vah (vážená suma). Tím vzniká **vnitřní potenciál** neuronu $y\_in$:

$$y\_in = b + \sum_{i=1}^{n} x_i w_i$$
kde $b$ (bias) představuje tzv. práh podráždění (práh citlivosti).

### Aktivační funkce Perceptronu
Aby neuron vrátil jasnou klasifikaci, aplikuje se na vnitřní potenciál aktivační (přenosová) funkce $f$. Náš model využívá **bipolární třístavovou aktivační funkci** s necitlivým pásem definovaným prahem $\theta$:

- $y = 1$ (Pozitivní sentiment), pokud $y\_in > \theta$
- $y = 0$ (Neutrální/Nejasné), pokud $-\theta \le y\_in \le \theta$
- $y = -1$ (Negativní sentiment), pokud $y\_in < -\theta$

### Adaptační algoritmus
Strojové učení je zde provedeno klasickým učícím pravidlem s učitelem:
1. **Inicializace:** Váhy a bias se náhodně inicializují malými hodnotami (v našem kódu z intervalu `[-0.1, 0.1]`).
2. **Výpočet výstupu:** Pro každý předložený vektor vlastností se spočítá výstup $y$.
3. **Aktualizace:** Pokud se skutečný výstup $y$ neshoduje s očekávaným štítkem (učitelem) $t$, upraví se váhy:
   $$w_i(new) = w_i(old) + \alpha \cdot t \cdot x_i$$
   $$b(new) = b(old) + \alpha \cdot t$$
4. **Zastavovací podmínka:** Cyklus (epocha) se opakuje pro všechna data. Učení končí ve chvíli, kdy v celé epoše nevznikne ani jedna chyba, nebo dojde k vyčerpání maximálního povoleného počtu epoch.

---

## 2. Architektura a implementace projektu

Celý repozitář je modulární a rozdělen do několika specializovaných souborů.

### 2.1 Získávání dat (`scraper.py`)
Základem celého učení jsou data. Klasická knihovna `requests` a `BeautifulSoup` na moderní weby nestačí (ČSFD používá bot ochranu *Anubis BotStopper*). Proto byl skript postaven na **Playwrightu**, který řídí skutečný (skrytý/viditelný) prohlížeč Chromium.
Skript projde žebříčky 50 nejlepších a 50 nejhorších filmů, extrahuje těla recenzí přes HTML selektory (`article.article-review`) a uloží dataset do souboru `data/recenze.json`. Úspěšně obchází Captcha a uměle vyčkává, čímž simuluje lidské chování.

### 2.2 Model neuronu (`perceptron.py`)
Zde leží striktní implementace teoretické definice v OOP struktuře třídy `Perceptron`.
- Nepoužívá žádné AI knihovny (jako Keras nebo TensorFlow).
- Metoda `fit()` provádí výše popsaný Adaptační algoritmus Perceptronu.
- Uchovává historii svého tréninku v poli `self.history`, což se později využívá pro vizualizaci průběhu učení v grafech.

### 2.3 Příprava a trénink (`main.py`)
Mozek a centrála celého klasifikátoru. Skript provádí několik operací:
1. **Načtení a transformace dat:** Bipolární učitel, tedy 1 (pozitivní recenze) a -1 (původně negativní = 0, převedeno kvůli vzorcům perceptronu).
2. **NLP Předzpracování (Bag of Words):** Využívá `CountVectorizer` z knihovny `scikit-learn`. Rozseká texty na slova, spočítá jejich výskyty a převede věty na pole nul a jedniček. 
   - Pro zkvalitnění dat aplikuje **Česká stop-slova** (vyhození balastu jako „a“, „se“, „pod“) a **Regex filtraci** (zahazuje číslice a náhodné kódy typu *2014*, *03*). Velikost slovníku je tak přes 2600 relevantních slov = 2600 vstupů a vah pro jeden perceptron.
3. **Hyperparameter Tuning (Grid Search):** Skript spustí trénink rovnou několikrát s různými hodnotami $\alpha$ a $\theta$, porovná jejich přesnost na testovacích datech (obvykle se daří dosahovat ~80% Accuracy) a nejlepšího "závodníka" exportuje do `data/model.pkl`.

### 2.4 Interaktivní CLI prediktor (`predict.py`)
Lehký konzolový klient pro testování nabytých znalostí modelu v produkci. Otevře uložený model z `main.py` a umožní uživateli do konzole vepsat cizí větu. Skript ihned odpoví výsledkem klasifikace a rozepíše, která slova zadaná uživatelem rozeznal a s jakou vahou.

### 2.5 Webový Dashboard a Explainable AI (`app.py`, HTML, CSS, JS)
Aby byl vzdělávací přínos maximální, je součástí balíčku mikro-webový server postavený na **Flasku**.
- Ukazuje statistiky (přesnost modelu).
- Nabízí **graf konvergence Perceptronu** (kolik chyb dělal v jednotlivých iteracích).
- Využívá prvky Explainable AI – ukazuje obsah mozků (Top 10 nejpříznivějších a Top 10 nejodpadovějších slov).
- Umožňuje uživatelům **Anonymně klasifikovat testovací texty** přes webové rozhraní.
- Obsahuje tzv. **Anotační deník**: Pokud stroj vyhodnotí text nesprávně nebo podivně (např. kvůli slovní hříčce), uživatel si toto vyhodnocení může uložit s vlastním komentářem na konec stránky. O postarání databáze k těmto deníkovým záznamům se stará API uložení do `data/saved_evaluations.json`.

---

## 3. Analýza chování (Zjištění a Skrytý Bias)

Během testování se Perceptron na menším datasetu (80 trénovacích recenzí) naučil některá velmi překvapivá pravidla, která dokonale ilustrují limity metody **Bag of Words**.

### Jak Perceptron počítá sentiment: Význam vah u slov
Při interaktivní klasifikaci na webu se zobrazuje sekce **Klíčová slova, která rozhodla**. Čísla v závorkách u jednotlivých slov představují jejich **synaptické váhy ($w_i$)**, které se model postupně naučil během tréninku. 
- **Zelená čísla (+)** znamenají, že slovo posouvá vnímání textu směrem k pozitivnímu sentimentu.
- **Červená čísla (-)** znamenají, že slovo signalizuje negativní sentiment.

**Jak vzniká výsledné skóre?**
Výpočet je dokonale transparentní a odpovídá rovnici vnitřního potenciálu ($y\_in$). Aplikace vezme zadaný text, rozdělí jej na slova a vyhledá je ve svém naučeném slovníku. Pokud slovo zná, přiřadí mu příslušnou naučenou váhu. Výsledné **Skóre vnitřního potenciálu** je pouhým součtem vah všech nalezených slov ze zadané věty, ke kterému se navíc přičte hodnota prahu citlivosti (bias $b$). 

Pokud toto celkové součtové skóre překročí rozhodovací práh modelu (hodnotu $\theta$), označí se text jako pozitivní. V opačném případě jako negativní. Díky tomu, že je Perceptron lineární model bez složitých skrytých vrstev, můžeme přesně vyčíslit a graficky rozebrat, jak k jakémukoliv rozhodnutí došel.

### Proč se slovo "vtipné" stalo silně negativním?
Ve vyfiltrovaném datasetu získaném z ČSFD získalo slovo "vtipné" obrovskou *zápornou* váhu. Důvodem je neschopnost metody číst kontext. V reálných datech z ČSFD u nejhorších filmů uživatelé hojně píší sarkasmus: *"Tvůrce si myslel, že to bude vtipné, ale je to tragédie"*. Stroj nečte popírání, on jen vidí masivní korelaci slova *vtipné* s negativním štítkem u špatných filmů. Tomu se odborně říká **Slepota Bag-of-Words** a částečně **Overfitting** na specifickém kontextu malých dat.

### Proč model nepozná tvary slov?
Dalším zajímavým případem byla slova jako `film` (pozitivní váha) a `filmu` (negativní váha). Perceptron nerozeznává pády ani časování (pro model jsou to dvě unikátní textové řetězcové proměnné s unikátním indexem na vstupu). 
- *„Tento film je skvělý“* (1. pád) versus *„Od tohoto filmu jsem očekával víc“* (2. pád).
- K překonání tohoto problému by se v produkčním NLP řetězci musela zařadit **Lemmatizace** (převod na kořen slov "filmu" -> "film").

### Anotační deník pro sledování těchto chyb
Právě proto je projekt vybaven na závěr **Anotačním deníkem** na webu. Učitelům či výzkumníkům umožňuje interaktivně tyto paradoxy dohledat (např. na specifických souvětích plných kontrastů), otestovat model a chybu si s komentářem uložit. Model Perceptronu ukáže *přesně*, za která slova připsal body, čímž vzniká naprosto transparentní (byť chybující) umělá inteligence.

---
*Vygenerováno jako součást Korespondenčního úkolu do předmětu Softcomputing (Základy strojového učení).*
