#include <stdio.h>
#include <string.h>

int main() {
    char buffer[64];
    char input[1024];
    
    fgets(input, sizeof(input), stdin);
    strcpy(buffer, input);
    
    printf("Input: %s\n", buffer);
    return 0;
}