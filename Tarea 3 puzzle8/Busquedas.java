import java.util.*;

public class Busquedas {
    String meta;
    int visitados; // nodos que se sacaron de la frontera

    Busquedas(String meta) {
        this.meta = meta;
    }

    Nodo anchura(String inicio) {
        visitados = 0;
        Queue<Nodo> cola = new LinkedList<>();
        Set<String> vistos = new HashSet<>();
        cola.add(new Nodo(inicio, null));
        vistos.add(inicio);

        while (!cola.isEmpty()) {
            Nodo actual = cola.poll();
            visitados++;
            if (actual.estado.equals(meta)) return actual;
            for (Nodo hijo : actual.sucesores()) {
                if (vistos.add(hijo.estado)) cola.add(hijo);
            }
        }
        return null;
    }

    Nodo profundidad(String inicio) {
        visitados = 0;
        Stack<Nodo> pila = new Stack<>();
        Set<String> vistos = new HashSet<>();
        pila.push(new Nodo(inicio, null));
        vistos.add(inicio);

        while (!pila.isEmpty()) {
            Nodo actual = pila.pop();
            visitados++;
            if (actual.estado.equals(meta)) return actual;
            for (Nodo hijo : actual.sucesores()) {
                if (vistos.add(hijo.estado)) pila.push(hijo);
            }
        }
        return null;
    }

    Nodo costoUniforme(String inicio) {
        visitados = 0;
        PriorityQueue<Nodo> cola = new PriorityQueue<>((a, b) -> a.costo - b.costo);
        Map<String, Integer> mejorCosto = new HashMap<>();
        cola.add(new Nodo(inicio, null));
        mejorCosto.put(inicio, 0);

        while (!cola.isEmpty()) {
            Nodo actual = cola.poll();
            if (actual.costo > mejorCosto.get(actual.estado)) continue;
            visitados++;
            if (actual.estado.equals(meta)) return actual;
            for (Nodo hijo : actual.sucesores()) {
                Integer anterior = mejorCosto.get(hijo.estado);
                if (anterior == null || hijo.costo < anterior) {
                    mejorCosto.put(hijo.estado, hijo.costo);
                    cola.add(hijo);
                }
            }
        }
        return null;
    }

    Nodo limitada(String inicio, int limite) {
        visitados = 0;
        Set<String> camino = new HashSet<>();
        camino.add(inicio);
        return limitadaRec(new Nodo(inicio, null), limite, camino);
    }

    private Nodo limitadaRec(Nodo actual, int limite, Set<String> camino) {
        visitados++;
        if (actual.estado.equals(meta)) return actual;
        if (actual.nivel == limite) return null;
        for (Nodo hijo : actual.sucesores()) {
            if (camino.contains(hijo.estado)) continue; // evita ciclos en la rama
            camino.add(hijo.estado);
            Nodo r = limitadaRec(hijo, limite, camino);
            camino.remove(hijo.estado);
            if (r != null) return r;
        }
        return null;
    }

    Nodo iterativa(String inicio, int limiteMax) {
        int total = 0;
        for (int limite = 0; limite <= limiteMax; limite++) {
            Nodo r = limitada(inicio, limite);
            total += visitados;
            if (r != null) {
                visitados = total;
                return r;
            }
        }
        visitados = total;
        return null;
    }

    Nodo bidireccional(String inicio) {
        visitados = 0;
        Map<String, Nodo> desdeInicio = new HashMap<>();
        Map<String, Nodo> desdeMeta = new HashMap<>();
        Queue<Nodo> colaInicio = new LinkedList<>();
        Queue<Nodo> colaMeta = new LinkedList<>();

        Nodo a = new Nodo(inicio, null);
        Nodo b = new Nodo(meta, null);
        desdeInicio.put(inicio, a);
        desdeMeta.put(meta, b);
        colaInicio.add(a);
        colaMeta.add(b);
        if (inicio.equals(meta)) return a;

        while (!colaInicio.isEmpty() && !colaMeta.isEmpty()) {
            String encuentro = expandirNivel(colaInicio, desdeInicio, desdeMeta);
            if (encuentro == null) {
                encuentro = expandirNivel(colaMeta, desdeMeta, desdeInicio);
            }
            if (encuentro != null) {
                return unir(desdeInicio.get(encuentro), desdeMeta.get(encuentro));
            }
        }
        return null;
    }

    // expande un nivel completo y regresa el mejor punto de encuentro
    private String expandirNivel(Queue<Nodo> cola, Map<String, Nodo> propios, Map<String, Nodo> otros) {
        String mejor = null;
        int mejorLargo = Integer.MAX_VALUE;
        int n = cola.size();
        for (int i = 0; i < n; i++) {
            Nodo actual = cola.poll();
            visitados++;
            for (Nodo hijo : actual.sucesores()) {
                if (propios.containsKey(hijo.estado)) continue;
                propios.put(hijo.estado, hijo);
                cola.add(hijo);
                Nodo otro = otros.get(hijo.estado);
                if (otro != null && hijo.nivel + otro.nivel < mejorLargo) {
                    mejorLargo = hijo.nivel + otro.nivel;
                    mejor = hijo.estado;
                }
            }
        }
        return mejor;
    }

    // pega el camino del inicio con el camino que viene de la meta
    private Nodo unir(Nodo mitadInicio, Nodo mitadMeta) {
        Nodo resultado = mitadInicio;
        Nodo n = mitadMeta.padre;
        while (n != null) {
            resultado = new Nodo(n.estado, resultado);
            n = n.padre;
        }
        return resultado;
    }
}
