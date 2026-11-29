#include <stdio.h>

static unsigned update(unsigned value, unsigned byte)
{
    return (value * 7 + byte) % 97;
}

static unsigned checksum(const char *text)
{
    unsigned value = 1;
    while (*text)
        value = update(value, (unsigned char)*text++);
    return value;
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        puts("invalid");
        return 2;
    }
    printf("%u\n", checksum(argv[1]));
    return 0;
}
