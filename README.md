# 📌 Monodromy Visualizer

## 🎯 Descripción

Este proyecto es una aplicación interactiva en **Python + Tkinter +
Matplotlib** que permite visualizar la **monodromía** de las raíces del
polinomio:

\[ x\^5 - x + a = 0 \]

cuando el parámetro complejo (a) recorre una curva cerrada en el plano.

La aplicación permite:

-   Elegir curvas predefinidas (círculo, lemniscata, figura 8, cuadrado,
    etc.).
-   Dibujar una curva personalizada con el mouse.
-   Ver una **animación en tiempo real** del movimiento de las raíces.
-   Generar y guardar un **GIF** del movimiento de las raíces.
-   Visualizar simultáneamente:
    -   El camino del parámetro (a(t)).
    -   Las cinco raíces complejas (x(t)) a lo largo del recorrido.

------------------------------------------------------------------------

## 🖼️ Vista general del programa

La interfaz incluye:

-   Un menú lateral para seleccionar curvas y parámetros.
-   Un lienzo embebido con la animación.
-   Un botón para dibujar curvas a mano.
-   Barra de estado con progreso del renderizado.
-   Exportación de GIF sin congelar la interfaz (render en hilo
    separado).

------------------------------------------------------------------------

## 🧠 Conceptos matemáticos

El programa estudia cómo cambian las raíces de:

\[ x\^5 - x + a = 0 \]

al mover (a) en el plano complejo, analizando su **monodromía**, es
decir, las permutaciones inducidas en las raíces cuando el parámetro
recorre un lazo cerrado alrededor de puntos críticos.

Los puntos críticos se calculan mediante:

\[ a_c = -`\frac{4}{5 \cdot 5^{1/4}}`{=tex}(`\pm 1`{=tex},
`\pm `{=tex}i) \]

y se muestran marcados con una **x roja**.

------------------------------------------------------------------------

## 🧩 Funcionalidades principales

### ✔ Curvas predefinidas

-   Círculo\
-   Lemniscata\
-   Figura 8\
-   Cuadrado\
-   Curva que empieza en 0\
-   Curva que pasa por puntos peligrosos

### ✔ Curvas dibujadas a mano

El usuario puede dibujar libremente una curva en la pantalla.\
El programa: - Re--muestra la curva por longitud de arco\
- La cierra automáticamente\
- La usa como camino para el parámetro (a(t))

### ✔ Emparejamiento continuo de raíces

Para evitar "saltos" en la animación: - Se usa el algoritmo de
asignación húngaro (scipy) - Se emparejan raíces entre frames
sucesivos - Se trata de forma especial el caso donde una raíz es muy
cercana a 0

### ✔ Generación de GIF

-   Renderizado off--screen usando `FigureCanvasAgg`
-   Progreso mostrado en tiempo real mediante `queue`
-   Exportación fluida sin bloquear la interfaz

------------------------------------------------------------------------

## 🛠️ Requisitos

Genera este archivo con:

    pip freeze > requirements.txt

Dependencias principales:

    numpy
    matplotlib
    scipy
    Pillow
    tkinter

------------------------------------------------------------------------

## ▶️ Cómo ejecutar

    python main.py

Si usas un entorno virtual:

    python -m venv venv
    venv\Scripts\activate   # Windows
    source venv/bin/activate  # Linux/Mac
    python main.py

------------------------------------------------------------------------

## 📂 Estructura del proyecto

    ponencia/
    │
    ├── main.py
    ├── requirements.txt
    ├── README.md
    └── venv/  (ignorado por git)

------------------------------------------------------------------------

## 🧬 Créditos

Proyecto creado como herramienta visual para estudiar monodromía en
polinomios quinticos y comportamiento topológico de raíces.
