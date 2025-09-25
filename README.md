# Implementación: Algoritmos de **Primeros (FIRST)**, **Siguientes (FOLLOW)** y **Predicción (PREDICT)**

Proyecto en Python 3 para calcular **FIRST**, **FOLLOW** y **PREDICT** de una gramática libre de contexto, además de (opcionalmente) construir la **tabla LL(1)** si aplica.

Incluye:
- Biblioteca (`src/grammar.py`) para modelar gramáticas.
- Algoritmos (`src/algorithms.py`) para FIRST, FOLLOW y PREDICT.
- CLI (`src/main.py`) para ejecutar desde consola sobre uno o varios archivos de gramática.
- Ejemplos (`examples/`) con al menos un ejercicio inspirado en la *Presentación 6*.
- Tests básicos (`tests/`).

> **Formato de gramática**:  
> - Archivo de texto `.g` con una producción por línea.  
> - Separador `->` entre LHS y RHS.  
> - Alternativas separadas con `|`.  
> - Símbolos separados por espacios.  
> - **No terminales**: por convención, identificadores que empiezan con **mayúscula** (p. ej. `S`, `Expr`, `Term`).  
> - **Terminales**: por convención, **minúsculas** o tokens entre comillas.  
> - **Épsilon**: `ε` o `epsilon` o `EPS`.  
> - **Inicio**: el **primer no terminal** encontrado.
>
> **Ejemplo**
> ```
> S -> A a | b
> A -> c | ε
> ```

---

## Uso rápido

### 1) Instalar dependencias
No requiere librerías externas. Solo **Python 3.9+**.

### 2) Ejecutar con un ejemplo
```bash
python3 -m src.main examples/abc_presentacion6.g
```

### 3) Ejecutar varios archivos
```bash
python3 -m src.main examples/abc_presentacion6.g examples/simple_ll1.g
```

### 4) Ver solo la **tabla LL(1)** (si aplica)
```bash
python3 -m src.main --ll1 examples/simple_ll1.g
```

### 5) Salida JSON
```bash
python3 -m src.main --json examples/abc_presentacion6.g
```

---

## Estructura

```
primeros_siguientes_prediccion_py/
├─ src/
│  ├─ grammar.py        # Representación de gramáticas + parser de formato .g
│  ├─ algorithms.py     # FIRST, FOLLOW, PREDICT y tabla LL(1)
│  └─ main.py           # CLI
├─ examples/
│  ├─ abc_presentacion6.g   # Inspirado en la Presentación 6
│  └─ simple_ll1.g          # Gramática sencilla LL(1)
└─ tests/
   └─ test_algorithms.py
```

---

## Notas didácticas

- **FIRST(α)**: conjunto de terminales que pueden iniciar una derivación desde α; incluye `ε` si α ⇒\* ε.
- **FOLLOW(A)**: conjunto de terminales que pueden seguir a A en alguna derivación del símbolo inicial; incluye `$` para el símbolo inicial.
- **PREDICT(A→α)** = FIRST(α) ∪ (si `ε ∈ FIRST(α)` entonces FOLLOW(A)).
- **LL(1)**: una gramática es LL(1) si para cada no terminal **A** y alternativas **α_i**, **α_j** con *i≠j*:  
  1) `FIRST(α_i) ∩ FIRST(α_j) = ∅`  
  2) si `ε ∈ FIRST(α_i)` entonces `FIRST(α_j) ∩ FOLLOW(A) = ∅` (y viceversa).

---

