#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    char input[4096];
    fread(input, 1, sizeof(input), stdin);
    
    char *size_str = strstr(input, "\"size\":");
    if (size_str) {
        int size = atoi(size_str + 7);
        
        char *buffer = malloc(size);
        buffer[0] = 'A';  // Crashes if malloc returned NULL
        memset(buffer, 'A', size); // test with echo '{"size":-1}' | ./json_integer1
        free(buffer);
    }
    
    return 0;
}