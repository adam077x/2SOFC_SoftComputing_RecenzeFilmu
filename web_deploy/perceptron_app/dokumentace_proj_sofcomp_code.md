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

#### Klíčové části kódu

**Spuštění prohlížeče s nastaveným User-Agentem** (ochrana před bot detekcí):
```python
browser = p.chromium.launch(headless=False)
context = browser.new_context(
    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...',
    viewport={'width': 1280, 'height': 720}
)
```
`headless=False` znamená, že se prohlížeč otevře jako viditelné okno — v neviditelném režimu ČSFD agresivněji detekuje automatizaci.

**Náhodná prodleva mezi požadavky** (simulace lidského chování):
```python
time.sleep(random.uniform(1.5, 8.5))
```

**Čekání na průchod bot-ochrany Anubis** (opakované čtení titulku stránky):
```python
for _ in range(15):
    title = page.title()
    if “Making sure you're not a bot” not in title:
        break
    time.sleep(1)
```

**Extrakce textu recenzí pomocí CSS selektorů:**
```python
review_elements = soup.select('article.article-review')
for article in review_elements:
    text_elements = article.select('p, span.comment')
    for el in text_elements:
        text = el.get_text(strip=True)
        if len(text) > 30:   # ignorujeme příliš krátké výkřiky
            reviews.append(text)
            break
```

**Přiřazení štítků a uložení do JSON:**
```python
# Pozitivní recenze (z nejlepších filmů) dostanou štítek 1
dataset.append({“text”: t, “label”: 1})
# Negativní recenze (z nejhorších filmů) dostanou štítek 0
dataset.append({“text”: t, “label”: 0})

with open('data/recenze.json', 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=4)
```

---

### 2.2 Model neuronu (`perceptron.py`)
Zde leží striktní implementace teoretické definice v OOP struktuře třídy `Perceptron`.
- Nepoužívá žádné AI knihovny (jako Keras nebo TensorFlow).
- Metoda `fit()` provádí výše popsaný Adaptační algoritmus Perceptronu.
- Uchovává historii svého tréninku v poli `self.history`, což se později využívá pro vizualizaci průběhu učení v grafech.

#### Klíčové části kódu

**Krok 0 — Inicializace náhodných vah a biasu** (konstruktor třídy):
```python
def __init__(self, num_inputs, alpha=0.1, theta=0.2):
    self.alpha = alpha   # koeficient učení
    self.theta = theta   # práh aktivační funkce
    self.b = random.uniform(-0.1, 0.1)                         # bias
    self.w = [random.uniform(-0.1, 0.1) for _ in range(num_inputs)]  # váhy
```
Počet vah `num_inputs` odpovídá velikosti slovníku (Bag of Words), takže perceptron má dynamicky tolik vstupů, kolik je unikátních slov v trénovacích datech.

**Kroky 3–4 — Výpočet vnitřního potenciálu a aplikace aktivační funkce** (metoda `predict`):
```python
def predict(self, x):
    if hasattr(x, “toarray”):
        x = x.toarray()[0]          # převod sparse matice na dense vektor

    y_in = self.b + sum(x_i * w_i for x_i, w_i in zip(x, self.w))

    if y_in > self.theta:           # y = 1  (pozitivní)
        return 1
    elif -self.theta <= y_in <= self.theta:  # y = 0  (neutrální pásmo)
        return 0
    else:                           # y = -1 (negativní)
        return -1
```

**Kroky 1–6 — Adaptační smyčka** (metoda `fit`):
```python
def fit(self, X, y, max_epochs=100, verbose=True):
    for epoch in range(1, max_epochs + 1):           # Krok 1: iterace přes epochy
        weights_changed = False

        for i in range(X.shape[0]):                  # Krok 2: každý trénovací vzorek
            x_vec = X[i].toarray()[0]
            t = y[i]                                 # očekávaný výstup (učitel)
            pred = self.predict(x_vec)               # Kroky 3-4: výpočet výstupu

            if pred != t:                            # Krok 5: pokud je chyba, aktualizuj
                weights_changed = True
                for j in range(len(self.w)):
                    self.w[j] = self.w[j] + self.alpha * t * x_vec[j]
                self.b = self.b + self.alpha * t

        if not weights_changed:                      # Krok 6: žádná chyba = konec učení
            break
```

---

### 2.3 Příprava a trénink (`main.py`)
Mozek a centrála celého klasifikátoru. Skript provádí několik operací:
1. **Načtení a transformace dat:** Bipolární učitel, tedy 1 (pozitivní recenze) a -1 (původně negativní = 0, převedeno kvůli vzorcům perceptronu).
2. **NLP Předzpracování (Bag of Words):** Využívá `CountVectorizer` z knihovny `scikit-learn`. Rozseká texty na slova, spočítá jejich výskyty a převede věty na pole nul a jedniček. 
   - Pro zkvalitnění dat aplikuje **Česká stop-slova** (vyhození balastu jako „a”, „se”, „pod”) a **Regex filtraci** (zahazuje číslice a náhodné kódy typu *2014*, *03*). Velikost slovníku je tak přes 2600 relevantních slov = 2600 vstupů a vah pro jeden perceptron.
3. **Hyperparameter Tuning (Grid Search):** Skript spustí trénink rovnou několikrát s různými hodnotami $\alpha$ a $\theta$, porovná jejich přesnost na testovacích datech (obvykle se daří dosahovat ~80% Accuracy) a nejlepšího “závodníka” exportuje do `data/model.pkl`.

#### Klíčové části kódu

**Konverze štítků na bipolární hodnoty** (0 → -1, aby odpovídaly výstupům aktivační funkce):
```python
labels.append(1 if item[“label”] == 1 else -1)
```

**Vektorizace textu pomocí Bag of Words** s filtrací stop-slov a číslic:
```python
vectorizer = CountVectorizer(
    lowercase=True,
    stop_words=czech_stop_words,          # vlastní seznam českých stop-slov
    token_pattern=r”(?u)\b[^\W\d_]{2,}\b” # jen slova z písmen, min. 2 znaky
)
X_train = vectorizer.fit_transform(X_train_text)  # naučí slovník + převede text
X_test  = vectorizer.transform(X_test_text)       # převede text dle hotového slovníku
```
Výsledkem je sparse matice, kde každý řádek je jedna recenze a každý sloupec jedno slovo ze slovníku. Hodnota v buňce udává počet výskytů daného slova v dané recenzi.

**Vytvoření perceptronu s počtem vstupů rovným velikosti slovníku:**
```python
num_features = X_train.shape[1]   # např. 2600 unikátních slov
p = Perceptron(num_inputs=num_features, alpha=alpha, theta=theta)
p.fit(X_train, y_train, max_epochs=20, verbose=False)
```

**Grid Search — hledání nejlepší kombinace hyperparametrů:**
```python
for alpha in [0.01, 0.1, 0.5]:
    for theta in [0.0, 0.2, 0.5]:
        p = Perceptron(num_inputs=num_features, alpha=alpha, theta=theta)
        p.fit(X_train, y_train, max_epochs=20, verbose=False)
        # vyhodnocení přesnosti na testovacích datech
        correct = sum(1 for i in range(len(X_test_text))
                      if p.predict(X_test[i].toarray()[0]) == y_test[i])
        acc = (correct / len(X_test_text)) * 100
```

**Serializace nejlepšího modelu pro opakované použití:**
```python
with open('data/model.pkl', 'wb') as f:
    pickle.dump({'perceptron': best_model, 'vectorizer': vectorizer, 'stats': stats}, f)
```
Do souboru se uloží jak natrénovaný perceptron (váhy), tak vectorizer (slovník), aby bylo možné nové texty vektorizovat stejným způsobem jako trénovací data.

---

### 2.4 Interaktivní CLI prediktor (`predict.py`)
Lehký konzolový klient pro testování nabytých znalostí modelu v produkci. Otevře uložený model z `main.py` a umožní uživateli do konzole vepsat cizí větu. Skript ihned odpoví výsledkem klasifikace a rozepíše, která slova zadaná uživatelem rozeznal a s jakou vahou.

#### Klíčové části kódu

**Načtení uloženého modelu:**
```python
with open('data/model.pkl', 'rb') as f:
    data = pickle.load(f)
    p          = data['perceptron']
    vectorizer = data['vectorizer']
    stats      = data['stats']
```

**Vektorizace uživatelského textu a predikce:**
```python
x_custom = vectorizer.transform([text])   # převod věty na vektor (1 řádek matice)
x_vec    = x_custom.toarray()[0]          # převod na dense pole
pred     = p.predict(x_vec)              # volání aktivační funkce perceptronu
```

**Vysvětlení rozhodnutí — zobrazení příspěvků jednotlivých slov:**
```python
tokens = analyzer(text)
y_in = p.b
for token in tokens:
    if token in vectorizer.vocabulary_:
        idx    = vectorizer.vocabulary_[token]
        weight = p.w[idx]
        y_in  += weight
        found_words.append((token, weight))   # slovo + jeho naučená váha
```
Tímto způsobem je rozhodnutí perceptronu plně transparentní — uživatel vidí, která slova z jeho věty perceptron zná a jakou váhu (pozitivní/negativní) jim přidělil.

---

### 2.5 Webový Dashboard a Explainable AI (`app.py`, HTML, CSS, JS)
Aby byl vzdělávací přínos maximální, je součástí balíčku mikro-webový server postavený na **Flasku**.
- Ukazuje statistiky (přesnost modelu).
- Nabízí **graf konvergence Perceptronu** (kolik chyb dělal v jednotlivých iteracích).
- Využívá prvky Explainable AI – ukazuje obsah mozků (Top 10 nejpříznivějších a Top 10 nejodpadovějších slov).
- Umožňuje uživatelům **Anonymně klasifikovat testovací texty** přes webové rozhraní.
- Obsahuje tzv. **Anotační deník**: Pokud stroj vyhodnotí text nesprávně nebo podivně (např. kvůli slovní hříčce), uživatel si toto vyhodnocení může uložit s vlastním komentářem na konec stránky. O postarání databáze k těmto deníkovým záznamům se stará API uložení do `data/saved_evaluations.json`.

#### Klíčové části kódu

**Načtení modelu a příprava žebříčku nejdůležitějších slov při startu serveru:**
```python
vocab  = vectorizer.vocabulary_          # slovník: slovo → index
words  = [“”] * len(vocab)
for word, index in vocab.items():
    words[index] = word

word_weights = list(zip(words, p.w))
word_weights_sorted = sorted(word_weights, key=lambda x: x[1], reverse=True)
top_positive = [{“word”: w, “weight”: round(wt, 4)} for w, wt in word_weights_sorted[:10]]
top_negative = [{“word”: w, “weight”: round(wt, 4)} for w, wt in word_weights_sorted[-10:]]
```

**REST API endpoint pro predikci** (`POST /api/predict`):
```python
@app.route('/api/predict', methods=['POST'])
def predict():
    text     = request.json.get(“text”, “”).strip()
    x_custom = vectorizer.transform([text])
    x_vec    = x_custom.toarray()[0]
    pred     = p.predict(x_vec)
    # ... sestavení odpovědi se skóre a příspěvky slov
    return jsonify(result)
```

**REST API endpoint pro uložení anotace** (`POST /api/save`):
```python
@app.route('/api/save', methods=['POST'])
def save_evaluation():
    saved_list.insert(0, data)
    with open(SAVED_FILE, 'w', encoding='utf-8') as f:
        json.dump(saved_list, f, ensure_ascii=False, indent=4)
    return jsonify({“success”: True})
```

---

## 3. Analýza chování (Zjištění a Skrytý Bias)

Během testování se Perceptron na menším datasetu (80 trénovacích recenzí) naučil některá velmi překvapivá pravidla, která dokonale ilustrují limity metody **Bag of Words**.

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
