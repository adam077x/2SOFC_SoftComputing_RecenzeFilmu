import random

class Perceptron:
    def __init__(self, num_inputs, alpha=0.1, theta=0.2):
        """
        Krok 0: Inicializace vah w_i a biasu b malými náhodnými čísly.
        :param num_inputs: Počet vstupů (velikost vstupního vektoru / počet slov ve slovníku)
        :param alpha: Koeficient učení (0 < alpha <= 1)
        :param theta: Práh aktivační funkce
        """
        self.alpha = alpha
        self.theta = theta
        
        # Inicializace malými náhodnými čísly z intervalu [-0.1, 0.1]
        self.b = random.uniform(-0.1, 0.1)
        self.w = [random.uniform(-0.1, 0.1) for _ in range(num_inputs)]

    def predict(self, x):
        """
        Aplikace aktivační funkce (Kroky 3 a 4).
        :param x: Vstupní vektor příznaků
        :return: Predikce (1, 0, nebo -1)
        """
        # Krok 4: Výpočet vnitřního potenciálu (y_in = b + sum(x_i * w_i))
        # Předpokládáme, že x je iterovatelný objekt (např. scipy sparse matrix row)
        # Pokud je x sparse matice (jako výstup z CountVectorizeru), můžeme přes ni efektivně iterovat.
        # Pro jistotu převedeme na dense tvar pro jednodušší výpočet "od nuly"
        if hasattr(x, "toarray"):
            x = x.toarray()[0]
            
        y_in = self.b + sum(x_i * w_i for x_i, w_i in zip(x, self.w))
        
        # Aplikace aktivační funkce s prahem
        if y_in > self.theta:
            return 1
        elif -self.theta <= y_in <= self.theta:
            return 0
        else:
            return -1

    def fit(self, X, y, max_epochs=100, verbose=True):
        """
        Adaptační algoritmus perceptronu.
        :param X: Trénovací vzory (matice vlastností)
        :param y: Očekávané výstupy (labely, měly by být 1 nebo -1)
        :param max_epochs: Maximální počet iterací (epoch) přes trénovací data
        :param verbose: Zda vypisovat průběh učení
        """
        if verbose:
            print("Začíná trénink Perceptronu...")
        self.history = []  # Pro vizualizaci průběhu učení
        
        # Krok 1: Dokud není splněna podmínka ukončení výpočtu (zde počet epoch nebo žádná chyba)
        for epoch in range(1, max_epochs + 1):
            weights_changed = False
            total_errors = 0
            
            # Krok 2: Pro každý tréninkový pár s:t
            for i in range(X.shape[0]):
                # Pokud používáme sparse matice z CountVectorizer, vezmeme daný řádek
                x_vec = X[i].toarray()[0] if hasattr(X[i], "toarray") else X[i]
                t = y[i]
                
                # Krok 3 a 4 (zabudováno v predict)
                pred = self.predict(x_vec)
                
                # Krok 5: Aktualizuj váhové hodnoty a bias
                if pred != t:
                    weights_changed = True
                    total_errors += 1
                    
                    # w_i(new) = w_i(old) + alpha * t * x_i
                    for j in range(len(self.w)):
                        self.w[j] = self.w[j] + self.alpha * t * x_vec[j]
                    
                    # b(new) = b(old) + alpha * t
                    self.b = self.b + self.alpha * t
            
            self.history.append(total_errors)
            if verbose:
                print(f"Epocha {epoch}: nalezeno {total_errors} chyb.")
            
            # Krok 6: Podmínka ukončení: jestliže ve 2. kroku již nenastává změna vah
            if not weights_changed:
                if verbose:
                    print(f"Trénink ukončen po {epoch} epochách (chyba je nulová).")
                break
        else:
            if verbose:
                print(f"Trénink ukončen dosažením maximálního počtu epoch ({max_epochs}).")
