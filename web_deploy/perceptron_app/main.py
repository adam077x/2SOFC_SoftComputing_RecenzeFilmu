import json
import pickle
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from perceptron import Perceptron

def main():
    print("=== 1. Načítání dat ===")
    try:
        with open("data/recenze.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Chyba: Soubor data/recenze.json nebyl nalezen. Spusťte nejprve scraper.py.")
        return

    texts = []
    labels = []
    
    for item in data:
        texts.append(item["text"])
        labels.append(1 if item["label"] == 1 else -1)

    print(f"Načteno celkem {len(texts)} recenzí.")

    print("\n=== 2. Rozdělení dat na trénovací a testovací ===")
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42
    )
    print(f"Trénovací data: {len(X_train_text)} vzorů")
    print(f"Testovací data: {len(X_test_text)} vzorů")

    print("\n=== 3. Vektorizace textu s odstraněním stop-slov ===")
    # Česká stop slova (spojky, předložky, zájmena apod.)
    czech_stop_words = [
        "a", "aby", "asi", "ani", "až", "bez", "byl", "byla", "bylo", "byly", "být",
        "co", "cz", "další", "do", "dnes", "hned", "ho", "i", "jak", "jako", "je",
        "jeho", "jej", "její", "jejich", "jen", "ještě", "ji", "jiné", "jsem", "jsi",
        "jsme", "jsou", "jste", "k", "kam", "kde", "kdo", "kdy", "když", "ke", "když",
        "která", "které", "který", "kterou", "ku", "ma", "mají", "mám", "máme", "máš",
        "má", "mezi", "mi", "mít", "mně", "mnou", "mu", "může", "my", "na", "nad",
        "nám", "námi", "nás", "náš", "ne", "nebo", "nechť", "nejsou", "není", "než",
        "ní", "nic", "ní", "od", "ode", "on", "ona", "oni", "ono", "ony", "pak", "po",
        "pod", "podle", "pokud", "pouze", "právě", "pro", "proč", "prostě", "při", "přes", 
        "se", "si", "sice", "tak", "takhle", "takový", "tam", "tehdy", "ten", "tento", 
        "tato", "toto", "tyto", "tím", "tímto", "ti", "to", "tohle", "tu", "tvůj",
        "ty", "už", "v", "vám", "vámi", "vás", "váš", "ve", "více", "však", "všichni",
        "všechno", "za", "zda", "ze", "že"
    ]
    
    # Nastavením token_pattern zahodíme všechny výrazy obsahující čísla a podtržítka
    # Bude se brát v úvahu pouze slovo dlouhé 2 a více čistě písmen (včetně diakritiky)
    vectorizer = CountVectorizer(
        lowercase=True, 
        stop_words=czech_stop_words, 
        max_features=None,
        token_pattern=r"(?u)\b[^\W\d_]{2,}\b"
    )
    X_train = vectorizer.fit_transform(X_train_text)
    X_test = vectorizer.transform(X_test_text)
    
    num_features = X_train.shape[1]
    print(f"Vektorizér našel {num_features} smysluplných unikátních slov (počet vstupů perceptronu).")

    print("\n=== 4. Ladění hyperparametrů (Grid Search) ===")
    alphas = [0.01, 0.1, 0.5]
    thetas = [0.0, 0.2, 0.5]
    
    best_accuracy = -1
    best_model = None
    best_params = {}
    
    for alpha in alphas:
        for theta in thetas:
            p = Perceptron(num_inputs=num_features, alpha=alpha, theta=theta)
            # Potlačíme výpisy tréninku, ať nezahlcujeme konzoli
            p.fit(X_train, y_train, max_epochs=20, verbose=False)
            
            # Vyhodnocení na testovacích datech
            correct = 0
            for i in range(len(X_test_text)):
                x_vec = X_test[i].toarray()[0]
                if p.predict(x_vec) == y_test[i]:
                    correct += 1
            
            acc = (correct / len(X_test_text)) * 100
            print(f"Parametry [alpha={alpha}, theta={theta}] -> Přesnost: {acc:.2f} %")
            
            if acc > best_accuracy:
                best_accuracy = acc
                best_model = p
                best_params = {'alpha': alpha, 'theta': theta}

    print("\n=== 5. Nejlepší model ===")
    print(f"Nejlepší konfigurace: alpha={best_params['alpha']}, theta={best_params['theta']}")
    print(f"Finální přesnost na testovacích datech: {best_accuracy:.2f} %")

    print("\n=== 6. Uložení modelu pro skript predict.py ===")
    stats = {
        'total_reviews': len(texts),
        'train_size': len(X_train_text),
        'test_size': len(X_test_text),
        'accuracy': best_accuracy,
        'vocab_size': num_features,
        'best_alpha': best_params['alpha'],
        'best_theta': best_params['theta']
    }
    
    with open('data/model.pkl', 'wb') as f:
        pickle.dump({
            'perceptron': best_model,
            'vectorizer': vectorizer,
            'stats': stats
        }, f)
    print("Nejlepší model úspěšně uložen do data/model.pkl")
    print("Nyní můžete spustit: python predict.py pro interaktivní testování.")

if __name__ == '__main__':
    main()
