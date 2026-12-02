//gcc -fno-stack-protector -z execstack -pie -fPIE -o vuln vuln.c

#include <stdio.h>
#include <string.h>

void vulnerable_function() {
    char buffer[64];
    printf("I heard you can run execve(/bin/sh,0,0) from here...: %p\n", (void*)buffer);
    fflush(stdout);
    printf("Couldn't possibly be anything important right?: ");
    fflush(stdout);
    scanf("%s", buffer);
    fflush(stdout);
}

int main() {
    setvbuf(stdout, NULL, _IONBF, 0);
    printf("=== Vulnerable Program v1 ===\n");
    vulnerable_function();
    printf("Program finished normally.\n");
    return 0;
}
