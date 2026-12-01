# Tabla comparativa de complejidad

b = factor de ramificación, d = profundidad de la solución, m = profundidad máxima,
l = límite, C* = costo de la solución óptima, ε = costo mínimo de un paso.

| Algoritmo | Tiempo | Espacio | Completo | Óptimo |
|---|---|---|---|---|
| Anchura | O(b^d) | O(b^d) | Sí | Sí (costos iguales) |
| Profundidad | O(b^m) | O(b·m) | No | No |
| Costo uniforme | O(b^(1+C*/ε)) | O(b^(1+C*/ε)) | Sí | Sí |
| Profundidad limitada | O(b^l) | O(b·l) | Solo si l ≥ d | No |
| Profundidad iterativa | O(b^d) | O(b·d) | Sí | Sí (costos iguales) |
| Bidireccional | O(b^(d/2)) | O(b^(d/2)) | Sí | Sí (costos iguales) |

## Resultados

Estado inicial `123804765`, meta `128437605`, límite 25.

| Algoritmo | Movimientos | Nodos visitados | Tiempo (ms) |
|---|---|---|---|
| Anchura | 21 | 80,952 | 89 |
| Profundidad | 63,071 | 112,148 | 75 |
| Costo uniforme | 21 | 79,668 | 85 |
| Limitada | 25 | 967,571 | 152 |
| Iterativa | 21 | 1,078,893 | 133 |
| Bidireccional | 21 | 1,406 | 1 |


