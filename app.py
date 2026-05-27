from flask import Flask, render_template, request

app = Flask(__name__)


def calcular_pesos_posicionales(tareas, precedencias):
    """
    Calcula el peso posicional RPW:
    tiempo de la tarea + tiempos de todas sus sucesoras.
    """

    sucesores = {t: [] for t in tareas}

    for anterior, posterior in precedencias:
        sucesores[anterior].append(posterior)

    def obtener_sucesores(tarea, visitados=None):
        if visitados is None:
            visitados = set()

        for s in sucesores[tarea]:
            if s not in visitados:
                visitados.add(s)
                obtener_sucesores(s, visitados)

        return visitados

    pesos = {}

    for tarea in tareas:
        lista_sucesores = obtener_sucesores(tarea)
        peso = tareas[tarea] + sum(tareas[s] for s in lista_sucesores)
        pesos[tarea] = peso

    return pesos


def obtener_predecesores(tareas, precedencias):
    predecesores = {t: [] for t in tareas}

    for anterior, posterior in precedencias:
        predecesores[posterior].append(anterior)

    return predecesores


def algoritmo_rpw(tareas, precedencias, tiempo_ciclo):
    pesos = calcular_pesos_posicionales(tareas, precedencias)
    predecesores = obtener_predecesores(tareas, precedencias)

    tareas_ordenadas = sorted(
        tareas.keys(),
        key=lambda x: pesos[x],
        reverse=True
    )

    asignadas = []
    estaciones = []

    while len(asignadas) < len(tareas):
        estacion = []
        tiempo_usado = 0

        cambio = True

        while cambio:
            cambio = False

            for tarea in tareas_ordenadas:
                if tarea in asignadas or tarea in estacion:
                    continue

                cumple_precedencia = all(
                    p in asignadas or p in estacion
                    for p in predecesores[tarea]
                )

                cabe_en_estacion = tiempo_usado + tareas[tarea] <= tiempo_ciclo

                if cumple_precedencia and cabe_en_estacion:
                    estacion.append(tarea)
                    tiempo_usado += tareas[tarea]
                    cambio = True

        asignadas.extend(estacion)

        estaciones.append({
            "numero": len(estaciones) + 1,
            "tareas": estacion,
            "tiempo_usado": tiempo_usado,
            "tiempo_ocioso": tiempo_ciclo - tiempo_usado
        })

    return estaciones, pesos


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        tiempo_ciclo = int(request.form["tiempo_ciclo"])

        tareas = {}

        for i in range(1, 11):
            nombre = f"T{i}"
            tiempo = int(request.form[f"tiempo_{i}"])
            tareas[nombre] = tiempo

        precedencias_texto = request.form["precedencias"]

        precedencias = []

        if precedencias_texto.strip():
            relaciones = precedencias_texto.split(",")

            for r in relaciones:
                partes = r.strip().split("-")
                if len(partes) == 2:
                    anterior = partes[0].strip().upper()
                    posterior = partes[1].strip().upper()
                    precedencias.append((anterior, posterior))

        estaciones, pesos = algoritmo_rpw(tareas, precedencias, tiempo_ciclo)

        return render_template(
            "resultado.html",
            estaciones=estaciones,
            pesos=pesos,
            tareas=tareas,
            tiempo_ciclo=tiempo_ciclo,
            precedencias=precedencias
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)