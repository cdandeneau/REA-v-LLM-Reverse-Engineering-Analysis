#include <stdio.h>
#include <string.h>

static int lookup(const char *key)
{
    static const struct { const char *name; int value; } entries[] = {
        {"elm", 7}, {"fir", 12}, {"oak", 19}
    };
    for (unsigned i = 0; i < sizeof entries / sizeof entries[0]; i++)
        if (strcmp(entries[i].name, key) == 0)
            return entries[i].value;
    return -1;
}

static int adjusted(const char *key)
{
    int bonus = *key == '+';
    int value = lookup(key + bonus);
    return value < 0 ? value : value + 4 * bonus;
}

int main(int argc, char **argv)
{
    int value = argc == 2 ? adjusted(argv[1]) : -1;
    if (value < 0) {
        puts("unknown");
        return 2;
    }
    printf("%d\n", value);
    return 0;
}
