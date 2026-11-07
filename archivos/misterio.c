#include <stdio.h>

int misterio(int arr[], int n){
    int resultado = 0;
    for (int i = 0; i < n; i++)
    {
        int suma = 0;
        for (int j = i; j < n; j++)
        {
            suma += arr[j];
            if (suma > resultado)
            {
                resultado = suma;
            }
        }
    }
    return resultado;
}

int main()
{
    int arr[]={-2,1,-3,4,-1,2,1,-5,4};
    int n = sizeof(arr) / sizeof(arr[0]);
    printf("%d\n", misterio(arr, n));
    return 0;
}

