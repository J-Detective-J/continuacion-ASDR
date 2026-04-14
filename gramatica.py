from collections import defaultdict

EPSILON = 'ε'


# Leer
def leer_gramatica(txt):
    gramatica = defaultdict(list)
    with open(txt, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            izquierda, derecha = linea.split("->")
            izquierda = izquierda.strip()
            producciones = derecha.strip().split()
            gramatica[izquierda].append(producciones)
    return gramatica



# Terminales y no terminales

def obtener_simbolos(gramatica):
    no_terminales = set(gramatica.keys())
    terminales = set()

    for reglas in gramatica.values():
        for prod in reglas:
            for simbolo in prod:
                if simbolo not in no_terminales and simbolo != EPSILON:
                    terminales.add(simbolo)

    return no_terminales, terminales



# Primeros

def calcular_first(gramatica, no_terminales):
    first = {nt: set() for nt in no_terminales}

    cambio = True
    while cambio:
        cambio = False
        for nt in gramatica:
            for prod in gramatica[nt]:
                for simbolo in prod:
                    if simbolo == EPSILON:
                        if EPSILON not in first[nt]:
                            first[nt].add(EPSILON)
                            cambio = True
                        break

                    elif simbolo not in no_terminales:
                        if simbolo not in first[nt]:
                            first[nt].add(simbolo)
                            cambio = True
                        break

                    else:
                        antes = len(first[nt])
                        first[nt].update(first[simbolo] - {EPSILON})
                        if EPSILON in first[simbolo]:
                            continue
                        if len(first[nt]) > antes:
                            cambio = True
                        break
                else:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        cambio = True
    return first



# Siguientes

def calcular_follow(gramatica, first, simbolo_inicial):
    follow = {nt: set() for nt in gramatica}
    follow[simbolo_inicial].add('$')

    cambio = True
    while cambio:
        cambio = False
        for nt in gramatica:
            for prod in gramatica[nt]:
                for i, simbolo in enumerate(prod):
                    if simbolo in gramatica:
                        siguiente = set()

                        for s in prod[i+1:]:
                            if s not in gramatica:
                                siguiente.add(s)
                                break
                            siguiente.update(first[s] - {EPSILON})
                            if EPSILON not in first[s]:
                                break
                        else:
                            siguiente.update(follow[nt])

                        antes = len(follow[simbolo])
                        follow[simbolo].update(siguiente)
                        if len(follow[simbolo]) > antes:
                            cambio = True
    return follow



# Produccion

def first_de_produccion(prod, first, no_terminales):
    resultado = set()
    for simbolo in prod:
        if simbolo == EPSILON:
            resultado.add(EPSILON)
            break
        elif simbolo not in no_terminales:
            resultado.add(simbolo)
            break
        else:
            resultado.update(first[simbolo] - {EPSILON})
            if EPSILON in first[simbolo]:
                continue
            break
    else:
        resultado.add(EPSILON)

    return resultado



# Prediccion

def calcular_predict(gramatica, first, follow, no_terminales):
    predict = []

    for nt in gramatica:
        for prod in gramatica[nt]:
            first_prod = first_de_produccion(prod, first, no_terminales)

            if EPSILON in first_prod:
                pred = (first_prod - {EPSILON}) | follow[nt]
            else:
                pred = first_prod

            predict.append((nt, prod, pred))

    return predict

# Recursividad izquierda NO

def RI_NO(gramatica):
    Ngramatica = {}

    for nt in gramatica:
        recursivas = []
        no_recursivas = []

        for prod in gramatica[nt]:
            if prod[0] == nt:
                recursivas.append(prod[1:])
            else:
                no_recursivas.append(prod)

        if recursivas:
            nuevo_nt = nt + "'"
            Ngramatica[nt] = []
            Ngramatica[nuevo_nt] = []

            for prod in no_recursivas:
                Ngramatica[nt].append(prod + [nuevo_nt])

            for prod in recursivas:
                Ngramatica[nuevo_nt].append(prod + [nuevo_nt])

            Ngramatica[nuevo_nt].append([EPSILON])

        else:
            Ngramatica[nt] = gramatica[nt]

    return Ngramatica


# LL(1)

def ll1_SIoNO(gramatica, predict):
    tabla = defaultdict(list)

    for nt, prod, pred in predict:
        for t in pred:
            tabla[(nt, t)].append(prod)

    conflictos = []

    for clave in tabla:
        if len(tabla[clave]) > 1:
            conflictos.append((clave, tabla[clave]))

    if conflictos:
        print("\nLa gramática NO es LL(1)")
        print("Conflictos:")
        for (nt, t), prods in conflictos:
            print(f"{nt}, {t} -> {prods}")
        return False
    else:
        print("\nLa gramática ES LL(1)")
        return True

# Asdr

def asdr(gramatica, predict):
    print("\n Funciones ASDR \n")

    for nt in gramatica:
        print(f"def {nt}():")
        print("    global token")

        reglas_nt = [p for p in predict if p[0] == nt]

        for i, (nt, prod, pred) in enumerate(reglas_nt):
            condicion = " or ".join([f"token == '{t}'" for t in pred if t != '$'])

            if i == 0:
                print(f"    if {condicion}:")
            else:
                print(f"    elif {condicion}:")

            for simbolo in prod:
                if simbolo == EPSILON:
                    print("        pass")
                elif simbolo in gramatica:
                    print(f"        {simbolo}()")
                else:
                    print(f"        match('{simbolo}')")

        print("    else:")
        print("        error()")
        print()


# Crear la tabla

def mostrar_tablas(first, follow, predict):
    print("\nPrimeros")
    for nt in first:
        print(f"{nt:5} -> {first[nt]}")

    print("\nSiguientes")
    for nt in follow:
        print(f"{nt:5} -> {follow[nt]}")

    print("\nPrediccion")
    print(f"{'No Terminales':5} {'  | Produccion':30} {'  | Prediccion'}")
    print("-"*60)
    for nt, prod, pred in predict:
        prod_str = " ".join(prod)
        print(f"{nt:15} {prod_str:30} {pred}")



if __name__ == "__main__":
    archivo = "ejercicio1.txt"

    gramatica = leer_gramatica(archivo)
    gramatica = RI_NO(gramatica)

    no_terminales, terminales = obtener_simbolos(gramatica)
    simbolo_inicial = list(gramatica.keys())[0]

    first = calcular_first(gramatica, no_terminales)
    follow = calcular_follow(gramatica, first, simbolo_inicial)
    predict = calcular_predict(gramatica, first, follow, no_terminales)

    mostrar_tablas(first, follow, predict)

    ll1_SIoNO(gramatica, predict)

    asdr(gramatica, predict)