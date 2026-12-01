import java.util.ArrayList;
import java.util.List;

public class Nodo {
    String estado;
    Nodo padre;
    int nivel;
    int costo;

    Nodo(String estado, Nodo padre) {
        this.estado = estado;
        this.padre = padre;
        if (padre == null) {
            nivel = 0;
            costo = 0;
        } else {
            nivel = padre.nivel + 1;
            costo = padre.costo + 1; // cada movimiento cuesta 1
        }
    }

    // mueve el hueco (0) arriba, abajo, izquierda y derecha
    List<Nodo> sucesores() {
        List<Nodo> hijos = new ArrayList<>();
        int pos = estado.indexOf('0');
        int fila = pos / 3, col = pos % 3;
        int[][] movs = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

        for (int[] m : movs) {
            int f = fila + m[0];
            int c = col + m[1];
            if (f >= 0 && f < 3 && c >= 0 && c < 3) {
                int nueva = f * 3 + c;
                char[] t = estado.toCharArray();
                t[pos] = t[nueva];
                t[nueva] = '0';
                hijos.add(new Nodo(new String(t), this));
            }
        }
        return hijos;
    }
}
