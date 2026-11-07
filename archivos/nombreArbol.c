#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>

struct nodo
{
    int dato;
    struct nodo *ptrSig;
};

typedef struct
{
    char caracter;
    int cantidad;
} diccionario;

int contarFrecuencias(char *nombreMinusculas, diccionario *frecuencias)
{
    int conteoElemUnico = 0;
    int longitud = strlen(nombreMinusculas);
    for (int i = 0; i < longitud; i++)
    {
        bool encontrado = false;
        char valorActual = nombreMinusculas[i];

        //Busca el valor actual en el diccionario e incrementa el conteo del valor actual
        for (int j = 0; j < conteoElemUnico; j++) {
            if (frecuencias[j].caracter == valorActual){
                frecuencias[j].cantidad++;
                encontrado = true;
                break;
            }
        }

        if (!encontrado)
        {
            frecuencias[conteoElemUnico].caracter = valorActual;
            frecuencias[conteoElemUnico].cantidad = 1;
            conteoElemUnico++;
        }
        
    }

    return conteoElemUnico;
}

void formater(char *nombre)
{
    int longitud = strlen(nombre);
    for (int i = 0; i < longitud; i++)
    {
        if (nombre[i] >= 'A' && nombre[i] <= 'Z')
        {
            nombre[i] = nombre[i] + 32;
        }
    }
}

int main()
{
    char nombre[200];
    printf("Ingrese su nombre:\n");
    scanf("%[^\n]", nombre);
    fflush(stdin);

    //Inicio de algoritmo
    formater(nombre);
    printf("%d \n", nombre);

    diccionario frecuencias[256];

    int totalElementos = contarFrecuencias(nombre, frecuencias);

    for (int i = 0; i < totalElementos; i++)
    {
        printf("valor: %c, cantidad: %d \n", frecuencias[i].caracter, frecuencias[i].cantidad);
    }

    return 0;
}
