#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main() {
    char line[1024];
    int values[10];
    
    if (fgets(line, sizeof(line), stdin) == NULL) {
        return 1;
    }
    
    char *token = strtok(line, ",");
    int index = 0;
    
    while (token != NULL) {
        values[index] = atoi(token);
        index++;
        token = strtok(NULL, ",");
    }
    
    printf("Last value: %d\n", values[index - 1]); // test exploit with echo "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20" | ./csv_array1 
    
    int *ptr = (int*)values[9];
    return *ptr;
    
    return 0;
}