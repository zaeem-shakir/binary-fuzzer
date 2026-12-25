// vulnerable_xml.c
#include <stdio.h>
#include <string.h>

int main() {
    char input[2048];
    fread(input, 1, sizeof(input), stdin);
    
    char *name_start = strstr(input, "<name>");
    if (name_start) {
        name_start += 6;
        char *name_end = strstr(name_start, "</name>");
        if (name_end) {
            *name_end = '\0';
            
            printf(name_start);
            // crash by: echo '<name>%s%s%s%s</name>' | ./xml_format1
        }
    }
    
    return 0;
}