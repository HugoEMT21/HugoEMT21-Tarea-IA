import java.util.LinkedList;

public class Main {

    public static void main(String[] args) {
        String inicio = "123804765";
        String meta = "128437605";
        int limite = 25;

        System.out.println("Inicio:");
        imprimir(inicio);
        System.out.println("Meta:");
        imprimir(meta);

        Busquedas b = new Busquedas(meta);
        String[] nombres = {"Anchura", "Profundidad", "Costo uniforme", "Limitada", "Iterativa", "Bidireccional"};

        System.out.printf("%-16s %-12s %-12s %-10s%n", "Algoritmo", "Movimientos", "Visitados", "Tiempo(ms)");
        for (String nombre : nombres) {
            long t = System.nanoTime();
            Nodo r = switch (nombre) {
                case "Anchura" -> b.anchura(inicio);
                case "Profundidad" -> b.profundidad(inicio);
                case "Costo uniforme" -> b.costoUniforme(inicio);
                case "Limitada" -> b.limitada(inicio, limite);
                case "Iterativa" -> b.iterativa(inicio, limite);
                default -> b.bidireccional(inicio);
            };
            double ms = (System.nanoTime() - t) / 1_000_000.0;
            String movs = (r == null) ? "no encontro" : String.valueOf(r.nivel);
            System.out.printf("%-16s %-12s %-12d %-10.2f%n", nombre, movs, b.visitados, ms);
        }

        System.out.println("\nCamino encontrado por anchura:");
        Nodo r = b.anchura(inicio);
        LinkedList<String> camino = new LinkedList<>();
        while (r != null) {
            camino.addFirst(r.estado);
            r = r.padre;
        }
        for (String estado : camino) {
            imprimir(estado);
        }
    }

    static void imprimir(String estado) {
        for (int i = 0; i < 9; i += 3) {
            System.out.println(estado.substring(i, i + 3).replace('0', ' '));
        }
        System.out.println("---");
    }
}
