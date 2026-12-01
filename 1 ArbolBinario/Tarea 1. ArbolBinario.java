public class ArbolBinario {

    static class Nodo {
        int valor;
        Nodo izq, der;

        Nodo(int valor) {
            this.valor = valor;
        }
    }

    Nodo raiz;

    void insertar(int valor) {
        raiz = insertar(raiz, valor);
    }

    Nodo insertar(Nodo nodo, int valor) {
        if (nodo == null) {
            return new Nodo(valor);
        }
        if (valor < nodo.valor) {
            nodo.izq = insertar(nodo.izq, valor);
        } else if (valor > nodo.valor) {
            nodo.der = insertar(nodo.der, valor);
        }
        return nodo;
    }

    boolean buscar(int valor) {
        Nodo actual = raiz;
        while (actual != null) {
            if (valor == actual.valor) {
                return true;
            }
            if (valor < actual.valor) {
                actual = actual.izq;
            } else {
                actual = actual.der;
            }
        }
        return false;
    }

    void inorden(Nodo nodo) {
        if (nodo != null) {
            inorden(nodo.izq);
            System.out.print(nodo.valor + " ");
            inorden(nodo.der);
        }
    }

    void preorden(Nodo nodo) {
        if (nodo != null) {
            System.out.print(nodo.valor + " ");
            preorden(nodo.izq);
            preorden(nodo.der);
        }
    }

    void postorden(Nodo nodo) {
        if (nodo != null) {
            postorden(nodo.izq);
            postorden(nodo.der);
            System.out.print(nodo.valor + " ");
        }
    }

    public static void main(String[] args) {
        ArbolBinario arbol = new ArbolBinario();
        int[] datos = {50, 30, 70, 20, 40, 60, 80};

        for (int d : datos) {
            arbol.insertar(d);
        }

        System.out.print("Inorden: ");
        arbol.inorden(arbol.raiz);
        System.out.print("\nPreorden: ");
        arbol.preorden(arbol.raiz);
        System.out.print("\nPostorden: ");
        arbol.postorden(arbol.raiz);
        System.out.println();

        System.out.println("Buscar 40: " + arbol.buscar(40));
        System.out.println("Buscar 90: " + arbol.buscar(90));
    }
}
